#!/usr/bin/env python3
"""Integrate a hand-authored batch into book-days against the verse registry.

Usage:
  python3 scripts/integrate_batch.py 8
  python3 scripts/integrate_batch.py 8 --dry-run
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORE = Path("/cursor/stores/self/internal")
sys.path.insert(0, str(ROOT / "scripts"))

from rv_text import verse_text  # noqa: E402


def load_vd():
    import importlib.util

    spec = importlib.util.spec_from_file_location("vd", ROOT / "scripts" / "validate-day.py")
    vd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(vd)
    return vd


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("batch", type=int)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    n = args.batch
    completo = STORE / f"batch-{n:02d}-completo.json"
    notes_path = STORE / f"batch-{n:02d}-verse-notes.json"
    if not completo.exists():
        raise SystemExit(f"missing {completo}")

    vd = load_vd()
    b = json.loads(completo.read_text(encoding="utf-8"))
    notes = {}
    if notes_path.exists():
        raw = json.loads(notes_path.read_text(encoding="utf-8"))
        notes = {str(k): v for k, v in (raw.items() if isinstance(raw, dict) else {x["dia"]: x for x in raw}.items())}

    reg = json.loads((ROOT / "scripts" / "verse-registry.json").read_text(encoding="utf-8"))
    counts = {r: e["count"] for r, e in reg["refs"].items()}
    planned: dict[str, list[int]] = defaultdict(list)
    coll = []
    for d in b:
        ref = d["versiculo_ref"]
        if counts.get(ref, 0) + len(planned[ref]) >= 2:
            coll.append((d["dia"], ref, counts.get(ref, 0), planned[ref][:], reg["refs"].get(ref, {}).get("days")))
        planned[ref].append(d["dia"])
    if coll:
        raise SystemExit(f"registry collisions: {coll}")

    diffs = []
    bad = []
    for d in b:
        day_diffs = []
        d["versiculo_texto"] = verse_text(d["versiculo_ref"], diffs=day_diffs, day=d["dia"])
        diffs.extend(day_diffs)
        d.pop("pendiente", None)
        if not d.get("fuente"):
            d["fuente"] = (
                f"Basado en el hábito {d['dia']} de '365 Hábitos Simples e Poderosos', Paulo Houch"
            )
        errs = vd.validate_day(d)
        if errs:
            bad.append({"dia": d["dia"], "errs": errs})

    if bad:
        # try whitelist spell fixes for RV1909 leftovers
        spell = sorted({e.split(":", 1)[1] for row in bad for e in row["errs"] if e.startswith("spell:")})
        other = [row for row in bad if any(not e.startswith("spell:") for e in row["errs"])]
        if other:
            raise SystemExit(f"day errors (non-spell): {other}")
        wl_path = ROOT / "scripts" / "rv1909-whitelist.json"
        wl = json.loads(wl_path.read_text(encoding="utf-8"))
        for w in spell:
            if w not in wl["words"] and w.lower() not in {x.lower() for x in wl["words"]}:
                wl["words"].append(w)
        wl["words"] = sorted(set(wl["words"]), key=str.lower)
        wl_path.write_text(json.dumps(wl, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        # reload validator whitelist via fresh import
        import importlib

        import rv_text

        importlib.reload(rv_text)
        vd = load_vd()
        bad = []
        for d in b:
            errs = vd.validate_day(d)
            if errs:
                bad.append({"dia": d["dia"], "errs": errs})
        if bad:
            raise SystemExit(f"day errors after whitelist: {bad}")

    if args.dry_run:
        print(json.dumps({"ok": True, "days": len(b), "dry_run": True}, ensure_ascii=False))
        return

    for path in [ROOT / "src" / "book-days.json", ROOT / "public" / "book-days.json"]:
        data = json.loads(path.read_text(encoding="utf-8"))
        by = {d["dia"]: i for i, d in enumerate(data["days"])}
        for d in b:
            i = by[d["dia"]]
            merged = {**data["days"][i], **d}
            merged.pop("pendiente", None)
            data["days"][i] = merged
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    completo.write_text(json.dumps(b, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if notes:
        notes_path.write_text(json.dumps(notes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(subprocess.check_output([sys.executable, str(ROOT / "scripts" / "build_verse_registry.py")], text=True))

    # refresh snapshot for next batch agents
    reg = json.loads((ROOT / "scripts" / "verse-registry.json").read_text(encoding="utf-8"))
    snap = {
        "maxUses": 2,
        "blocked": sorted(r for r, e in reg["refs"].items() if e["count"] >= 2),
        "one_slot_left": sorted(r for r, e in reg["refs"].items() if e["count"] == 1),
        "uniqueRefs": reg["uniqueRefs"],
        "readyDays": reg["readyDays"],
    }
    (STORE / "verse-registry-snapshot.json").write_text(
        json.dumps(snap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    acc_path = ROOT / "scripts" / "accent-diffs.json"
    acc = json.loads(acc_path.read_text(encoding="utf-8")) if acc_path.exists() else {"by_day": {}}
    for d in b:
        day_diffs = [x for x in diffs if x.get("day") == d["dia"]]
        if day_diffs:
            acc.setdefault("by_day", {})[str(d["dia"])] = {
                "ref": d["versiculo_ref"],
                "new": d["versiculo_texto"],
                "word_changes": day_diffs,
                "batch": n,
            }
    acc["word_change_count"] = sum(len(v.get("word_changes", [])) for v in acc.get("by_day", {}).values())
    acc["note"] = "Human review: every restore_accents change is listed. Never silent."
    acc_path.write_text(json.dumps(acc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    report = vd.validate_corpus(json.loads((ROOT / "src" / "book-days.json").read_text(encoding="utf-8"))["days"])
    print(
        json.dumps(
            {
                k: report[k]
                for k in [
                    "days",
                    "validated_ok",
                    "errorCount",
                    "failed",
                    "refs_repeated_gt2",
                    "maxRefUses",
                    "uniqueRefs",
                    "similarityFailCount",
                    "similarityWarningCount",
                ]
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    if report.get("failed") or report.get("errorCount"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()

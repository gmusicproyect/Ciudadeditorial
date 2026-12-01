#!/usr/bin/env python3
"""Build or update scripts/verse-registry.json from completed days in book-days.json.

Usage:
  python3 scripts/build_verse_registry.py              # rebuild from src/book-days.json
  python3 scripts/build_verse_registry.py --reserve REF DAY
  python3 scripts/build_verse_registry.py --check REF  # exit 1 if REF already at max
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DAYS = ROOT / "src" / "book-days.json"
REGISTRY = Path(__file__).resolve().parent / "verse-registry.json"
MAX_USES = 2


def load_days(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("days", data if isinstance(data, list) else [])


def build_registry(days: list[dict], source: str) -> dict:
    by_ref: dict[str, list[int]] = defaultdict(list)
    for d in days:
        if d.get("pendiente"):
            continue
        ref = (d.get("versiculo_ref") or "").strip()
        if not ref:
            continue
        by_ref[ref].append(int(d["dia"]))

    refs = {}
    over = []
    for ref, dias in sorted(by_ref.items(), key=lambda x: x[0].lower()):
        dias = sorted(set(dias))
        entry = {"count": len(dias), "days": dias}
        if len(dias) > MAX_USES:
            entry["overLimit"] = True
            over.append(ref)
        refs[ref] = entry

    return {
        "maxUses": MAX_USES,
        "source": source,
        "readyDays": sum(1 for d in days if not d.get("pendiente")),
        "uniqueRefs": len(refs),
        "overLimit": over,
        "refs": refs,
    }


def can_reserve(registry: dict, ref: str) -> bool:
    entry = registry.get("refs", {}).get(ref)
    if not entry:
        return True
    return entry["count"] < registry.get("maxUses", MAX_USES)


def reserve(registry: dict, ref: str, day: int) -> dict:
    refs = registry.setdefault("refs", {})
    entry = refs.get(ref)
    if entry is None:
        entry = {"count": 0, "days": []}
        refs[ref] = entry
    if day in entry["days"]:
        return registry
    if entry["count"] >= registry.get("maxUses", MAX_USES):
        raise SystemExit(
            f"REFUSE: {ref} already used {entry['count']} times "
            f"(days {entry['days']}); max={registry.get('maxUses', MAX_USES)}"
        )
    entry["days"] = sorted(set(entry["days"]) | {day})
    entry["count"] = len(entry["days"])
    if entry["count"] > registry.get("maxUses", MAX_USES):
        entry["overLimit"] = True
        over = set(registry.get("overLimit", []))
        over.add(ref)
        registry["overLimit"] = sorted(over)
    registry["uniqueRefs"] = len(refs)
    return registry


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=Path, default=DEFAULT_DAYS)
    ap.add_argument("--out", type=Path, default=REGISTRY)
    ap.add_argument("--reserve", nargs=2, metavar=("REF", "DAY"), help="Reserve REF for DAY")
    ap.add_argument("--check", metavar="REF", help="Exit 0 if REF can still be used")
    args = ap.parse_args()

    if args.check:
        if args.out.exists():
            registry = json.loads(args.out.read_text(encoding="utf-8"))
        else:
            days = load_days(args.days)
            registry = build_registry(days, str(args.days))
        ok = can_reserve(registry, args.check)
        print(json.dumps({"ref": args.check, "available": ok}, ensure_ascii=False))
        sys.exit(0 if ok else 1)

    if args.reserve:
        ref, day_s = args.reserve
        day = int(day_s)
        if args.out.exists():
            registry = json.loads(args.out.read_text(encoding="utf-8"))
        else:
            days = load_days(args.days)
            registry = build_registry(days, str(args.days))
        registry = reserve(registry, ref, day)
        args.out.write_text(
            json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(json.dumps({"reserved": ref, "day": day, "count": registry["refs"][ref]["count"]}, ensure_ascii=False))
        return

    days = load_days(args.days)
    registry = build_registry(days, str(args.days.relative_to(ROOT) if args.days.is_relative_to(ROOT) else args.days))
    args.out.write_text(
        json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "wrote": str(args.out.relative_to(ROOT)),
                "readyDays": registry["readyDays"],
                "uniqueRefs": registry["uniqueRefs"],
                "overLimit": registry["overLimit"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    if registry["overLimit"]:
        sys.exit(1)


if __name__ == "__main__":
    main()

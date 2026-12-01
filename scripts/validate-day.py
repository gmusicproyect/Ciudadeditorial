#!/usr/bin/env python3
"""Validate learning-day JSON against style rules + RV1909 verse index."""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rv_text import fold, missing_tilde_errors, verse_text

USTED = re.compile(
    r"\b(usted|ustedes|alim[eé]ntese|h[aá]galo|ahorree|pedalee|consuma|esfu[eé]rcese|cu[ií]dese|fortalezca|medite|conozcan|hagan)\b",
    re.I,
)
SCIENCE = re.compile(
    r"(?i)\b(cerebro|neurona|dopamina|cortisol|estudio cient|investigaci[oó]n)\w*"
)


def wc(s: str) -> int:
    return len(s.split())


def validate_day(d: dict) -> list[str]:
    errs = []
    required = [
        "titulo",
        "idea",
        "por_que",
        "reflexion",
        "accion_hoy",
        "disparador",
        "error_comun",
        "repaso",
        "versiculo_ref",
        "versiculo_texto",
        "versiculo_puente",
        "fuente",
        "categoria",
        "fecha",
    ]
    for k in required:
        val = str(d.get(k, "")).strip()
        if not val:
            errs.append(f"empty:{k}")
        if "…" in val or val.endswith("..."):
            errs.append(f"ellipsis:{k}")
    if wc(d.get("titulo", "")) > 7:
        errs.append("titulo>7")
    if wc(d.get("idea", "")) > 20:
        errs.append("idea>20")
    if wc(d.get("por_que", "")) > 50:
        errs.append("por_que>50")
    if wc(d.get("versiculo_puente", "")) > 25:
        errs.append("puente>25")
    if not str(d.get("reflexion", "")).endswith("?"):
        errs.append("reflexion_no_?")
    if not str(d.get("disparador", "")).startswith("Cuando"):
        errs.append("disparador")
    blob = " ".join(str(d[k]) for k in d if k != "versiculo_texto")
    if USTED.search(blob):
        errs.append(f"usted:{USTED.search(blob).group(0)}")
    if SCIENCE.search(d.get("por_que", "")):
        errs.append("ciencia_por_que")
    try:
        expected = verse_text(d["versiculo_ref"])
        if fold(d["versiculo_texto"]) != fold(expected):
            errs.append("verse_mismatch")
        errs.extend(missing_tilde_errors(d["versiculo_texto"]))
    except Exception as exc:  # noqa: BLE001
        errs.append(f"verse_error:{exc}")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", type=Path)
    args = ap.parse_args()
    data = json.loads(args.path.read_text(encoding="utf-8"))
    days = [
        d
        for d in data.get("days", data if isinstance(data, list) else [])
        if not d.get("pendiente")
    ]
    bad = []
    refs = Counter()
    minutes = 0
    for d in days:
        refs[d.get("versiculo_ref")] += 1
        if re.search(r"(?i)10 minutos", d.get("accion_hoy", "")):
            minutes += 1
        errs = validate_day(d)
        if errs:
            bad.append({"dia": d.get("dia"), "errs": errs})
    print(
        json.dumps(
            {
                "days": len(days),
                "validated_ok": len(days) - len(bad),
                "errors": bad[:40],
                "errorCount": len(bad),
                "refs_repeated_gt2": [r for r, c in refs.items() if c > 2],
                "maxRefUses": max(refs.values()) if refs else 0,
                "uniqueRefs": len(refs),
                "acciones10min": minutes,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

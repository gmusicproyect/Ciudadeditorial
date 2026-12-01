#!/usr/bin/env python3
"""Validate learning-day JSON against style rules + RV1909 verse index."""
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

USTED = re.compile(
    r"\b(usted|ustedes|alim[eé]ntese|h[aá]galo|ahorree|fortalezca|pedalee|consuma|esfu[eé]rcese)\b",
    re.I,
)
INDEX_CANDIDATES = [
    Path("/cursor/stores/self/internal/rv1909/verse-index.json"),
    Path(__file__).resolve().parent / "rv1909-index.json",
]


def fold(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.lower()
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def modernize(text: str) -> str:
    return (
        text.replace("á", "a")
        .replace("Á", "A")
        .replace("ó", "o")
        .replace("Ó", "O")
    )


def load_index():
    for path in INDEX_CANDIDATES:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            return {int(k): v for k, v in data["books"].items()}, data["verses"]
    raise SystemExit("RV1909 index not found")


def lookup(verses, book, chapter, start, end):
    parts = []
    for v in range(start, end + 1):
        key = f"{book}:{chapter}:{v}"
        parts.append(modernize(verses[key]))
    text = parts[0]
    for p in parts[1:]:
        if p and p[0].isupper():
            p = p[0].lower() + p[1:]
        text += " " + p
    return text[0].upper() + text[1:] if text else text


def parse_ref(ref: str, books: dict):
    m = re.match(r"^(.+?)\s+(\d+):(\d+)(?:-(\d+))?$", ref.strip())
    if not m:
        raise ValueError(ref)
    name, ch, a, b = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
    b = int(b) if b else a
    key = fold(name)
    num = next((n for n, nm in books.items() if fold(nm) == key), None)
    if num is None:
        raise ValueError(f"unknown book: {name}")
    return num, ch, a, b


def wc(s: str) -> int:
    return len(s.split())


def validate_day(d: dict, books, verses) -> list[str]:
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
        if val.endswith("…") or val.endswith("..."):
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
    blob = " ".join(str(v) for v in d.values())
    if USTED.search(blob):
        errs.append(f"usted:{USTED.search(blob).group(0)}")
    try:
        num, ch, a, b = parse_ref(d["versiculo_ref"], books)
        expected = lookup(verses, num, ch, a, b)
        if fold(d["versiculo_texto"]) != fold(expected):
            errs.append("verse_mismatch")
    except Exception as exc:  # noqa: BLE001
        errs.append(f"verse_error:{exc}")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", type=Path)
    args = ap.parse_args()
    books, verses = load_index()
    data = json.loads(args.path.read_text(encoding="utf-8"))
    days = [d for d in data.get("days", data if isinstance(data, list) else []) if not d.get("pendiente")]
    bad = []
    refs = Counter()
    for d in days:
        refs[d.get("versiculo_ref")] += 1
        errs = validate_day(d, books, verses)
        if errs:
            bad.append((d.get("dia"), errs))
    print(json.dumps({
        "days": len(days),
        "validated_ok": len(days) - len(bad),
        "errors": bad,
        "refs_repeated_gt2": [r for r, c in refs.items() if c > 2],
        "refs_repeated_gt1": [r for r, c in refs.items() if c > 1],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

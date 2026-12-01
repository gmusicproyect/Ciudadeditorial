#!/usr/bin/env python3
"""RV1909 lookup, modern display accents, context helpers."""
from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

INDEX_PATH = Path("/cursor/stores/self/internal/rv1909/verse-index.json")

# Unaccented forms that MUST appear accented in display text.
SAFE_ACCENTS = {
    "disipara": "disipará",
    "caeran": "caerán",
    "caera": "caerá",
    "hagase": "hágase",
    "hagais": "hagáis",
    "estara": "estará",
    "estaran": "estarán",
    "posesion": "posesión",
    "disposicion": "disposición",
    "multiplicara": "multiplicará",
    "disminuiranse": "disminuiránse",
    "ignorais": "ignoráis",
    "demandela": "demándela",
    "sera": "será",
    "seran": "serán",
    "hara": "hará",
    "haran": "harán",
    "dara": "dará",
    "daran": "darán",
    "ira": "irá",
    "iran": "irán",
    "tendra": "tendrá",
    "tendran": "tendrán",
    "podra": "podrá",
    "podran": "podrán",
    "volvera": "volverá",
    "guardara": "guardará",
    "corazon": "corazón",
    "espiritu": "espíritu",
    "animo": "ánimo",
    "solicito": "solícito",
    "pingue": "pingüe",
    "comeis": "coméis",
    "bebeis": "bebéis",
    "haceis": "hacéis",
    "proposito": "propósito",
    "unico": "único",
    "unica": "única",
    "ultimo": "último",
    "rapido": "rápido",
    "facil": "fácil",
    "dificil": "difícil",
    "tambien": "también",
    "despues": "después",
    "ademas": "además",
    "pais": "país",
    "interes": "interés",
    "jardin": "jardín",
    "numero": "número",
    "arbol": "árbol",
    "angel": "ángel",
    "musica": "música",
    "metodo": "método",
    "capitulo": "capítulo",
    "titulo": "título",
    "practica": "práctica",
    "publico": "público",
    "area": "área",
    "heroes": "héroes",
    "heroe": "héroe",
    "ningun": "ningún",
    "algun": "algún",
    "asi": "así",
    "levantate": "levántate",
    "jehova": "jehová",
    "bendicion": "bendición",
    "salvacion": "salvación",
    "nacion": "nación",
}

# Forms that if present without tilde → validation error (subset of common agudas/esdrújulas).
MISSING_TILDE_BAN = sorted(SAFE_ACCENTS.keys())

BOOK_ALIASES = {
    "génesis": 1,
    "genesis": 1,
    "proverbios": 20,
    "eclesiastés": 21,
    "eclesiastes": 21,
    "salmos": 19,
    "santiago": 59,
    "mateo": 40,
    "1 corintios": 46,
    "colosenses": 51,
    "1 timoteo": 54,
    "3 juan": 64,
    "1 juan": 62,
    "2 juan": 63,
    "juan": 43,
    "lucas": 42,
    "marcos": 41,
    "romanos": 45,
    "efesios": 49,
    "filipenses": 50,
    "hebreos": 58,
    "ecclesiastés": 21,
}


def fold(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.lower()
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


@lru_cache(maxsize=1)
def load_index():
    data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    books = {int(k): v for k, v in data["books"].items()}
    return books, data["verses"]


def modernize_display(text: str) -> str:
    """Exact RV words with old á/ó orthography fixed + modern tildes on known forms."""
    t = text.replace("á", "a").replace("Á", "A").replace("ó", "o").replace("Ó", "O")

    def repl(m: re.Match) -> str:
        w = m.group(0)
        low = fold(w)
        if low in SAFE_ACCENTS:
            fixed = SAFE_ACCENTS[low]
            if w.isupper():
                return fixed.upper()
            if w[0].isupper():
                return fixed[0].upper() + fixed[1:]
            return fixed
        return w

    t = re.sub(r"[A-Za-zÁÉÍÓÚÜáéíóúüñÑ]+", repl, t)
    # verb está when followed by en/con/de/a (common RV pattern)
    t = re.sub(r"\besta\b(?=\s+(en|con|de|a|sobre)\b)", "está", t, flags=re.I)
    # más de cantidad: "de mas", "mas estima", "mas que la/el/las/los" when comparative
    t = re.sub(r"\bDE mas\b", "De más", t)
    t = re.sub(r"\bde mas\b", "de más", t)
    t = re.sub(r"\bmas estima\b", "más estima", t, flags=re.I)
    t = re.sub(r"\bmas que la\b", "más que la", t, flags=re.I)
    t = re.sub(r"\bmas que el\b", "más que el", t, flags=re.I)
    t = re.sub(r"\bmas que las\b", "más que las", t, flags=re.I)
    t = re.sub(r"\bmas que los\b", "más que los", t, flags=re.I)
    t = re.sub(r"\bmas que\b", "más que", t, flags=re.I)
    return t


def missing_tilde_errors(text: str) -> list[str]:
    errs = []
    for w in re.findall(r"[A-Za-zÁÉÍÓÚÜáéíóúüñÑ]+", text):
        low = fold(w)
        if low in SAFE_ACCENTS and fold(SAFE_ACCENTS[low]) == low and w != SAFE_ACCENTS[low]:
            # word is the unaccented form
            if fold(w) == low and "´" not in w and not any(c in w for c in "áéíóúÁÉÍÓÚ"):
                # if expected accented form differs from fold-only
                if SAFE_ACCENTS[low] != low and fold(SAFE_ACCENTS[low]) == low:
                    # present without required tilde characters
                    if w.lower() == low or fold(w) == low:
                        # Check: displayed token equals unaccented key
                        if fold(w) == low and not re.search(r"[áéíóúÁÉÍÓÚ]", w):
                            errs.append(f"missing_tilde:{w}")
    return sorted(set(errs))


def parse_ref(ref: str):
    books, _ = load_index()
    m = re.match(r"^(.+?)\s+(\d+):(\d+)(?:-(\d+))?$", ref.strip())
    if not m:
        raise ValueError(ref)
    name, ch, a, b = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
    b = int(b) if b else a
    key = fold(name)
    num = BOOK_ALIASES.get(key)
    if num is None:
        num = next((n for n, nm in books.items() if fold(nm) == key), None)
    if num is None:
        raise ValueError(f"unknown book: {name}")
    return num, ch, a, b


def verse_text(ref: str) -> str:
    _, verses = load_index()
    num, ch, a, b = parse_ref(ref)
    parts = []
    for v in range(a, b + 1):
        parts.append(modernize_display(verses[f"{num}:{ch}:{v}"]))
    text = parts[0]
    for p in parts[1:]:
        if p and p[0].isupper():
            p = p[0].lower() + p[1:]
        text += " " + p
    return text[0].upper() + text[1:] if text else text


def context_window(ref: str) -> str:
    _, verses = load_index()
    num, ch, a, b = parse_ref(ref)
    chunks = []
    for v in range(max(1, a - 1), b + 2):
        key = f"{num}:{ch}:{v}"
        if key in verses:
            chunks.append(verses[key])
    return " ".join(chunks)


def context_supports(ref: str, theme_tags: list[str], ban_tags: list[str] | None = None) -> bool:
    """Require soft thematic overlap in prev+verse+next; reject ban themes."""
    blob = fold(context_window(ref))
    ban_tags = ban_tags or []
    for b in ban_tags:
        if fold(b) in blob:
            return False
    if not theme_tags:
        return True
    hits = sum(1 for t in theme_tags if fold(t) in blob)
    return hits >= 1


def ref_label(book_num: int, ch: int, a: int, b: int | None = None) -> str:
    books, _ = load_index()
    name = books[book_num]
    if b and b != a:
        return f"{name} {ch}:{a}-{b}"
    return f"{name} {ch}:{a}"

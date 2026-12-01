#!/usr/bin/env python3
"""RV1909 lookup, accent restoration for display, context helpers."""
from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

INDEX_PATH = Path("/cursor/stores/self/internal/rv1909/verse-index.json")

EXPLICIT_ACCENTS = {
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
    "sera": "será",
    "seran": "serán",
    "hara": "hará",
    "haran": "harán",
    "haras": "harás",
    "dara": "dará",
    "daran": "darán",
    "ira": "irá",
    "iran": "irán",
    "tendra": "tendrá",
    "podra": "podrá",
    "corazon": "corazón",
    "espiritu": "espíritu",
    "animo": "ánimo",
    "solicito": "solícito",
    "pingue": "pingüe",
    "tambien": "también",
    "despues": "después",
    "ademas": "además",
    "asi": "así",
    "levantate": "levántate",
    "jehova": "jehová",
    "bendicion": "bendición",
    "salvacion": "salvación",
    "nacion": "nación",
    "renovacion": "renovación",
    "vision": "visión",
    "oir": "oír",
    "oira": "oirá",
    "oiran": "oirán",
    "demas": "demás",
    "atras": "atrás",
    "respondio": "respondió",
    "escondese": "escóndese",
    "prosperara": "prosperará",
    "alcanzara": "alcanzará",
    "llevara": "llevará",
    "alegraran": "alegrarán",
    "veran": "verán",
    "aumentara": "aumentará",
    "adquirira": "adquirirá",
    "ensenoreara": "enseñoreará",
    "enseñoreara": "enseñoreará",
    "declarala": "declárala",
    "proposito": "propósito",
    "unico": "único",
    "unica": "única",
    "ultimo": "último",
    "rapido": "rápido",
    "facil": "fácil",
    "dificil": "difícil",
    "pais": "país",
    "interes": "interés",
    "numero": "número",
}

SKIP_ARA = {"para", "cara", "rara", "vara", "sara", "ahora", "camara"}
SKIP_ERA = {
    "era",
    "fuera",
    "quiera",
    "primera",
    "manera",
    "tierra",
    "guerra",
    "espera",
    "entera",
    "vera",
}
SKIP_IRA = {"mira", "gira", "tira", "pira"}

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
    "2 corintios": 47,
    "colosenses": 51,
    "1 timoteo": 54,
    "2 timoteo": 55,
    "3 juan": 64,
    "1 juan": 62,
    "2 juan": 63,
    "juan": 43,
    "lucas": 42,
    "marcos": 41,
    "romanos": 45,
    "efesios": 49,
    "filipenses": 50,
    "gálatas": 48,
    "galatas": 48,
    "hebreos": 58,
    "josué": 6,
    "josue": 6,
    "zacarías": 38,
    "zacarias": 38,
    "habacuc": 35,
    "miqueas": 33,
    "isaías": 23,
    "isaias": 23,
    "lamentaciones": 25,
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


def _capfix(original: str, fixed: str) -> str:
    if original.isupper():
        return fixed.upper()
    if original[:1].isupper():
        return fixed[0].upper() + fixed[1:]
    return fixed


def restore_accents(text: str) -> str:
    """Restore modern accents on RV1909 display text.

    Must keep fold(restore_accents(t)) == fold(t). Never changes stems.
    """
    t = text.replace("á", "a").replace("Á", "A").replace("ó", "o").replace("Ó", "O")

    def word_repl(m: re.Match) -> str:
        w = m.group(0)
        low = fold(w)
        if low in EXPLICIT_ACCENTS:
            return _capfix(w, EXPLICIT_ACCENTS[low])
        if low.endswith("cion"):
            return _capfix(w, w[:-4] + "ción")
        if low.endswith("sion"):
            return _capfix(w, w[:-4] + "sión")
        if low.endswith("aran") and low not in SKIP_ARA:
            return _capfix(w, w[:-4] + "arán")
        if low.endswith("ara") and low not in SKIP_ARA:
            return _capfix(w, w[:-1] + "á")
        if low.endswith("eran") and low not in SKIP_ERA:
            return _capfix(w, w[:-4] + "erán")
        if low.endswith("era") and low not in SKIP_ERA and len(low) > 4:
            return _capfix(w, w[:-1] + "á")
        if low.endswith("iran") and low not in SKIP_IRA:
            return _capfix(w, w[:-4] + "irán")
        if low.endswith("ira") and low not in SKIP_IRA and low != "ira":
            return _capfix(w, w[:-1] + "á")
        return w

    t = re.sub(r"[A-Za-zÁÉÍÓÚÜáéíóúüñÑ]+", word_repl, t)
    t = re.sub(
        r"(?i)\besta\b(?=\s+(en|con|de|a|sobre|delante|confiado|escrito)\b)",
        "está",
        t,
    )
    t = re.sub(r"(?i)\bestas\b", "estás", t)
    t = re.sub(r"(?i)\bcual\b(?=\s+(sea|es|fue|sera|será)\b)", "cuál", t)
    t = re.sub(r"(?i)\bmas que\b", "más que", t)
    t = re.sub(r"(?i)\bde mas\b", "de más", t)
    t = re.sub(r"(?i)\bpor lo demas\b", "por lo demás", t)
    t = re.sub(r"(?i)\blo demas\b", "lo demás", t)
    return t


def modernize_display(text: str) -> str:
    return restore_accents(text)


def missing_tilde_errors(text: str) -> list[str]:
    """Reject bare forms that must carry accents in versiculo_texto."""
    errs: list[str] = []
    for m in re.finditer(r"(?i)\b([A-Za-záéíóúüñ]+)\b", text):
        w = m.group(1)
        low = fold(w)
        has_tilde = bool(re.search(r"[áéíóúüÁÉÍÓÚÜ]", w))
        if low in EXPLICIT_ACCENTS and fold(w) == low:
            expected = EXPLICIT_ACCENTS[low]
            if fold(expected) == low and fold(w) == fold(expected) and w.lower() != expected.lower() and not has_tilde:
                errs.append(f"missing_tilde:{w}")
        if not has_tilde:
            if low.endswith("cion") or low.endswith("sion"):
                errs.append(f"missing_tilde_cion:{w}")
            if low.endswith("aran") and low not in SKIP_ARA:
                errs.append(f"missing_tilde_future:{w}")
            elif low.endswith("ara") and low not in SKIP_ARA:
                errs.append(f"missing_tilde_future:{w}")
            elif low.endswith("eran") and low not in SKIP_ERA:
                errs.append(f"missing_tilde_future:{w}")
            elif low.endswith("iran") and low not in SKIP_IRA:
                errs.append(f"missing_tilde_future:{w}")
            elif low.endswith("ira") and low not in SKIP_IRA and low != "ira":
                errs.append(f"missing_tilde_future:{w}")
    # contextual bares
    if re.search(r"(?i)\besta\b(?=\s+(en|con|de|a|sobre|delante|confiado)\b)", text):
        errs.append("missing_tilde:esta")
    if re.search(r"(?i)\bcual\b(?=\s+(sea|es|fue)\b)", text):
        errs.append("missing_tilde:cual")
    if re.search(r"(?i)\bmas que\b", text) and "más que" not in text:
        errs.append("missing_tilde:mas")
    if re.search(r"(?i)\boir\b", text):
        errs.append("missing_tilde:oir")
    if re.search(r"(?i)\batras\b", text):
        errs.append("missing_tilde:atras")
    if re.search(r"(?i)\b(demas)\b", text) and "demás" not in text:
        errs.append("missing_tilde:demas")
    if re.search(r"(?i)\brespondio\b", text):
        errs.append("missing_tilde:respondio")
    if re.search(r"(?i)\bescondese\b", text):
        errs.append("missing_tilde:escondese")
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
        parts.append(restore_accents(verses[f"{num}:{ch}:{v}"]))
    text = parts[0]
    for p in parts[1:]:
        if p and p[0].isupper():
            p = p[0].lower() + p[1:]
        text += " " + p
    return text[0].upper() + text[1:] if text else text


def raw_verse_text(ref: str) -> str:
    """RV1909 text before accent restoration (for fold comparison)."""
    _, verses = load_index()
    num, ch, a, b = parse_ref(ref)
    parts = []
    for v in range(a, b + 1):
        parts.append(verses[f"{num}:{ch}:{v}"])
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
    blob = fold(context_window(ref))
    ban_tags = ban_tags or []
    for b in ban_tags:
        if fold(b) in blob:
            return False
    if not theme_tags:
        return True
    return sum(1 for t in theme_tags if fold(t) in blob) >= 1


def ref_label(book_num: int, ch: int, a: int, b: int | None = None) -> str:
    books, _ = load_index()
    name = books[book_num]
    if b and b != a:
        return f"{name} {ch}:{a}-{b}"
    return f"{name} {ch}:{a}"

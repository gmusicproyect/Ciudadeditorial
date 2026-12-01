#!/usr/bin/env python3
"""RV1909 lookup, accent restoration for display, context helpers."""
from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX_PATH = Path(__file__).resolve().parent / "rv1909-index.json"
WHITELIST_PATH = Path(__file__).resolve().parent / "rv1909-whitelist.json"
HUNSPELL_DIR = ROOT / "data" / "hunspell"
ACCENT_DIFFS_PATH = Path(__file__).resolve().parent / "accent-diffs.json"

# Explicit fold(word) → accented display form. No heuristic "-ra → -rá".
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
    # NOT "ira" → "irá": ira (wrath) must stay; future "irá" comes from raw or context.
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
    "aspera": "áspera",
    "aira": "aíra",
    "edificaras": "edificarás",
    "apartara": "apartará",
    "convenia": "convenía",
    "reir": "reír",
}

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
    "nehemías": 16,
    "nehemias": 16,
}


def fold(s: str) -> str:
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.lower()
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


@lru_cache(maxsize=1)
def load_index():
    if not INDEX_PATH.exists():
        raise FileNotFoundError(
            f"RV1909 index not found in repo at {INDEX_PATH}. "
            "Expected scripts/rv1909-index.json to be committed."
        )
    data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    books = {int(k): v for k, v in data["books"].items()}
    return books, data["verses"]


def _capform(original: str, fixed: str) -> str:
    if original.isupper():
        return fixed.upper()
    if original[:1].isupper():
        return fixed[0].upper() + fixed[1:]
    return fixed


_LAST_ACCENT_DIFFS: list[dict] = []


def restore_accents(
    text: str,
    *,
    diffs: list[dict] | None = None,
    day: int | None = None,
) -> str:
    """Restore modern accents on RV1909 display text.

    - Never applies heuristic ``-ra → -rá`` (false tildes).
    - Only explicit dictionary maps + safe ``-ción/-sión`` and a few contexts.
    - Modernizes preposition ``á`` → ``a`` without stripping other accents.
    - Always records word changes (never silent): into ``diffs`` if given,
      otherwise into module ``_LAST_ACCENT_DIFFS`` and a stderr notice.
    """
    import sys

    global _LAST_ACCENT_DIFFS
    owned = diffs is None
    if owned:
        diffs = []

    def record(src: str, dst: str, rule: str) -> None:
        if src == dst:
            return
        entry = {"from": src, "to": dst, "rule": rule}
        if day is not None:
            entry["day"] = day
        diffs.append(entry)

    # reset module log when caller did not pass a list
    if owned:
        _LAST_ACCENT_DIFFS = []

    # Preposition á (RV1909) → modern a. Do NOT strip other á/ó.
    def prep_repl(m: re.Match) -> str:
        record(m.group(0), "a", "preposition_á")
        return "a"

    t = re.sub(r"(?i)\bá\b", prep_repl, text)

    def word_repl(m: re.Match) -> str:
        w = m.group(0)
        low = fold(w)
        if low in EXPLICIT_ACCENTS:
            fixed = _capform(w, EXPLICIT_ACCENTS[low])
            if fold(fixed) != low:
                return w  # safety: never change stem
            if fixed != w:
                record(w, fixed, f"explicit:{low}")
            return fixed
        # -ción / -sión only when bare (no tilde yet)
        if low.endswith("cion") and "ó" not in w.lower() and "á" not in w.lower():
            fixed = _capform(w, w[:-4] + "ción")
            record(w, fixed, "cion")
            return fixed
        if low.endswith("sion") and "ó" not in w.lower() and "á" not in w.lower():
            fixed = _capform(w, w[:-4] + "sión")
            record(w, fixed, "sion")
            return fixed
        return w

    t = re.sub(r"[A-Za-zÁÉÍÓÚÜáéíóúüñÑ]+", word_repl, t)

    def ctx_sub(pattern: str, repl: str, rule: str) -> None:
        nonlocal t

        def r(m: re.Match) -> str:
            record(m.group(0), repl if "\\" not in repl else m.expand(repl), rule)
            return repl if "\\" not in repl else m.expand(repl)

        t = re.sub(pattern, r, t)

    # Contextual fixes (word already fold-equal)
    before = t
    t2 = re.sub(
        r"(?i)\besta\b(?=\s+(en|con|de|a|sobre|delante|confiado|escrito)\b)",
        "está",
        t,
    )
    if t2 != t:
        record("esta", "está", "context:esta")
        t = t2
    t2 = re.sub(r"(?i)\bestas\b", "estás", t)
    if t2 != t:
        record("estas", "estás", "context:estas")
        t = t2
    t2 = re.sub(r"(?i)\bcual\b(?=\s+(sea|es|fue|sera|será)\b)", "cuál", t)
    if t2 != t:
        record("cual", "cuál", "context:cual")
        t = t2
    for pat, rep, rule in [
        (r"(?i)\bmas que\b", "más que", "context:mas_que"),
        (r"(?i)\bde mas\b", "de más", "context:de_mas"),
        (r"(?i)\bpor lo demas\b", "por lo demás", "context:por_lo_demas"),
        (r"(?i)\blo demas\b", "lo demás", "context:lo_demas"),
    ]:
        t2 = re.sub(pat, rep, t)
        if t2 != t:
            record(pat, rep, rule)
            t = t2
    _ = before  # keep for readability / future whole-text diff
    if owned and diffs:
        _LAST_ACCENT_DIFFS = list(diffs)
        print(
            f"[restore_accents] {len(diffs)} word change(s) — "
            f"pass diffs=[] to capture for review: {diffs[:5]}{'…' if len(diffs) > 5 else ''}",
            file=sys.stderr,
        )
    return t


def modernize_display(text: str) -> str:
    return restore_accents(text)


def missing_tilde_errors(text: str) -> list[str]:
    """Reject bare forms that must carry accents in versiculo_texto.

    Only explicit map + -ción/-sión + a few contexts. No ``-ra`` heuristic.
    """
    errs: list[str] = []
    for m in re.finditer(r"(?i)\b([A-Za-záéíóúüñ]+)\b", text):
        w = m.group(1)
        low = fold(w)
        has_tilde = bool(re.search(r"[áéíóúüÁÉÍÓÚÜ]", w))
        if low in EXPLICIT_ACCENTS:
            expected = EXPLICIT_ACCENTS[low]
            if fold(expected) == low and w.lower() != expected.lower() and not has_tilde:
                errs.append(f"missing_tilde:{w}")
        if not has_tilde:
            if low.endswith("cion") or low.endswith("sion"):
                errs.append(f"missing_tilde_cion:{w}")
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
    # Reject known false tildes from the old -ra heuristic
    for bad in (
        "hubierá",
        "afuerá",
        "carrerá",
        "considerá",
        "tercerá",
        "asperá",
        "airá",
        "irá",
    ):
        # "irá" as verb is valid; only flag "la irá" pattern via separate check
        if bad == "irá":
            continue
        if re.search(rf"(?i)\b{bad}\b", text):
            errs.append(f"false_tilde:{bad}")
    if re.search(r"(?i)\bla\s+irá\b", text):
        errs.append("false_tilde:irá(noun_ira)")
    if re.search(r"(?i)\bse\s+airá\b", text):
        errs.append("false_tilde:airá(should_be_aíra)")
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


def load_all_caps_allowed() -> set[str]:
    """Exact ALL-CAPS tokens allowed in versiculo_texto (from whitelist file)."""
    if not WHITELIST_PATH.exists():
        return set()
    data = json.loads(WHITELIST_PATH.read_text(encoding="utf-8"))
    return {str(w) for w in data.get("all_caps_allowed", [])}


def normalize_all_caps_words(
    text: str,
    *,
    diffs: list[dict] | None = None,
    day: int | None = None,
) -> str:
    """Turn ALL-CAPS tokens (len≥2) into normal capitalization, unless whitelisted."""
    allowed = load_all_caps_allowed()

    def repl(m: re.Match) -> str:
        w = m.group(0)
        if len(w) < 2 or not w.isupper():
            return w
        if w in allowed:
            return w
        fixed = w[0] + w[1:].lower()
        if diffs is not None and fixed != w:
            entry = {"from": w, "to": fixed, "rule": "normalize_all_caps"}
            if day is not None:
                entry["day"] = day
            diffs.append(entry)
        return fixed

    return re.sub(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", repl, text)


def all_caps_word_errors(text: str) -> list[str]:
    """Fail on 2+ letter ALL-CAPS words unless listed in all_caps_allowed."""
    allowed = load_all_caps_allowed()
    errs: list[str] = []
    for m in re.finditer(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+", text):
        w = m.group(0)
        if len(w) >= 2 and w.isupper() and w not in allowed:
            errs.append(f"all_caps:{w}")
    return errs


# Standalone archaic RV1909 forms → modern spelling (word boundaries only).
ARCHAIC_STANDALONE = {
    "fué": "fue",
    "fuí": "fui",
    "dió": "dio",
    "vió": "vio",
    "é": "e",
    "ó": "o",
    "á": "a",
    "ú": "u",
}
ARCHAIC_STANDALONE_RE = re.compile(
    r"\b(" + "|".join(re.escape(k) for k in sorted(ARCHAIC_STANDALONE, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)


def modernize_archaic_standalone(
    text: str,
    *,
    diffs: list[dict] | None = None,
    day: int | None = None,
) -> str:
    """Modernize standalone fué/fuí/dió/vió and lone é/ó/á/ú."""

    def repl(m: re.Match) -> str:
        src = m.group(0)
        key = src.lower()
        # Preserve lowercase map keys; handle Fué → Fue via _capform
        dst_base = ARCHAIC_STANDALONE[key]
        dst = _capform(src, dst_base)
        if diffs is not None and dst != src:
            entry = {"from": src, "to": dst, "rule": "modernize_archaic_standalone"}
            if day is not None:
                entry["day"] = day
            diffs.append(entry)
        return dst

    return ARCHAIC_STANDALONE_RE.sub(repl, text)


def archaic_standalone_errors(text: str) -> list[str]:
    """Fail if banned standalone archaic forms remain in versiculo_texto."""
    return [f"archaic_standalone:{m.group(0)}" for m in ARCHAIC_STANDALONE_RE.finditer(text)]


def verse_text(ref: str, *, diffs: list[dict] | None = None, day: int | None = None) -> str:
    _, verses = load_index()
    num, ch, a, b = parse_ref(ref)
    parts = []
    for v in range(a, b + 1):
        parts.append(restore_accents(verses[f"{num}:{ch}:{v}"], diffs=diffs, day=day))
    text = parts[0]
    for p in parts[1:]:
        if p and p[0].isupper():
            p = p[0].lower() + p[1:]
        text += " " + p
    if text:
        text = text[0].upper() + text[1:]
    text = normalize_all_caps_words(text, diffs=diffs, day=day)
    return modernize_archaic_standalone(text, diffs=diffs, day=day)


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


# --- Spellcheck (hunspell via vendored spylls) ---------------------------------

@lru_cache(maxsize=1)
def load_whitelist() -> set[str]:
    if not WHITELIST_PATH.exists():
        return set()
    data = json.loads(WHITELIST_PATH.read_text(encoding="utf-8"))
    words = data.get("words", data if isinstance(data, list) else [])
    return {fold(w) for w in words}


@lru_cache(maxsize=1)
def load_dictionary():
    """Load Spanish hunspell dictionary from repo data/hunspell/."""
    import sys

    vendor = str(Path(__file__).resolve().parent / "_vendor")
    if vendor not in sys.path:
        sys.path.insert(0, vendor)
    from spylls.hunspell import Dictionary

    base = HUNSPELL_DIR / "es_ES"
    if not (HUNSPELL_DIR / "es_ES.dic").exists():
        raise FileNotFoundError(
            f"Spanish hunspell dictionary missing under {HUNSPELL_DIR}. "
            "Expected es_ES.dic and es_ES.aff in the repo."
        )
    return Dictionary.from_files(str(base))


def spellcheck_verse_text(text: str) -> list[str]:
    """Return unknown words in versiculo_texto (fail unless whitelisted)."""
    dic = load_dictionary()
    wl = load_whitelist()
    bad: list[str] = []
    for m in re.finditer(r"[A-Za-zÁÉÍÓÚÜáéíóúüñÑ]+", text):
        w = m.group(0)
        if len(w) == 1:
            continue
        if fold(w) in wl:
            continue
        if dic.lookup(w) or dic.lookup(w.lower()) or dic.lookup(w.capitalize()):
            continue
        bad.append(w)
    return bad

#!/usr/bin/env python3
"""Strict validator for 365 learning days."""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rv_text import (
    all_caps_word_errors,
    archaic_standalone_errors,
    fold,
    missing_tilde_errors,
    raw_verse_text,
    spellcheck_verse_text,
    verse_text,
)

USTED_WORDS = re.compile(
    r"\b("
    r"usted|ustedes|alim[eé]ntese|h[aá]galo|ahorree|pedalee|consuma|"
    r"esfu[eé]rcese|cu[ií]dese|fortalezca|medite|conozcan|hagan|"
    r"comprenda|ejercite|anualice|respete|cultive|enfrente|t[oó]mese|"
    r"aproveche|organice|prepare|evite|mantenga|recuerde|dedique|"
    r"practique|alimentese|valorice|discipline"
    r")\b",
    re.I,
)
# Imperative usted heuristic: capitalized verb ending in -e/-a that looks like usted form of -ar/-er
USTED_TITLE = re.compile(
    r"\b(Comprenda|Ejercite|Anualice|Respete|Cultive|Enfrente|T[oó]mese|"
    r"Alim[eé]ntese|Ahorre|Cuide|Fortalezca|Pedalee|Consuma|Esfu[eé]rcese|"
    r"Medite|Organice|Prepare|Evite|Mantenga|Recuerde|Dedique|Practique|"
    r"Aproveche|Valorice|Discipline|Modele|Finalize|Administre|Defina|"
    r"Busque|Pague|Evolua|Cumprimente|Quebre)\b"
)
SCIENCE = re.compile(
    r"(?i)\b(cerebro|neurona|dopamina|cortisol|estudio cient|investigaci[oó]n)\w*"
)
TITLE_QUOTES = re.compile(r"[«»\"“”].+[«»\"“”]")
BRIDGE_BAD = re.compile(r"(?i)^este texto acompa[nñ]a")
LOWER_AFTER_PERIOD = re.compile(r"\.\s+[a-záéíóúñ]")
MISSING_COMMON = re.compile(
    r"(?i)\b(esta|razon|razón|alla|allá|gocense|gócense|levantate|jehova)\b"
)
# "mas" when it should be "más" in comparative contexts checked separately

# --- Voseo detection (Latin American TÚ only; fail hard) ---
# Explicit 2nd-person voseo + present endings -ás/-és/-ís (whitelist excludes
# non-verbs, futures, and valid tú forms). Acute vos imperatives (-á/-é/-í)
# and bare enclitics without tilde (Alejate, Parate, …) also fail.
VOSEO_EXPLICIT = re.compile(
    r"(?i)\b(vos|pod[eé]s|quer[eé]s|ten[eé]s|sabés|sos)\b"
)
VOSEO_PRESENT = re.compile(
    r"(?i)\b([A-Za-záéíóúüñÁÉÍÓÚÜÑ]+(?:ás|és|ís))\b"
)
VOSEO_ACUTE = re.compile(
    r"(?i)\b([A-Za-záéíóúüñÁÉÍÓÚÜÑ]{2,}[áéí])\b"
)
VOSEO_FUTURE_OR_COND = re.compile(
    r"(?i)(ará|erá|irá|aría|ería|iría)$"
)
VOSEO_ENCLITIC_BARE = re.compile(
    r"(?i)\b("
    r"alejate|parate|lavate|ba[nñ]ate|levantate|sacate|ponete|"
    r"decile|decime|decilo|hacelo|hacela|terminala|"
    r"fijate|sentate|tomalo|presentate|acordate|olvidate|callate|"
    r"mirate|preguntale|preguntate|cumplilo|cumplila|llenala|llenalo|"
    r"ponele|mandale|dejalo|sacalo|miralo|pedile|anotalos|anotalo|"
    r"anotala|cortalo|preparala|comela|comelo|reemplazala|reemplazalo|bajalo|"
    r"pesate|servite|esperalo|buscalo|mostrale|avisale|llamalo|"
    r"guardalo|probalo|ponelo|traealo|cogelo|agarralo|contale"
    r")\b"
)
# Imperative voseante + enclitic: \b\w+(?:á|é|í)?(?:lo|la|le|los|las|les)\b
# (also -te/-me bare enclitics). Flagged when the stem (minus clitic) is a
# known voseante imperative root, unless the full form is a correct tú enclitic.
VOSEO_ENCLITIC = re.compile(
    r"(?i)\b([A-Za-záéíóúüñÁÉÍÓÚÜÑ]+?)((?:á|é|í)?(?:lo|la|le|los|las|les|te|me))\b"
)
# Stems that are vos imperatives (accented) or the unaccented root used in
# bare vos-style enclitics (preparala, anotalos, cortalo, …).
VOSEO_ENCLITIC_STEMS = {
    "hacé",
    "hace",
    "pedí",
    "pedi",
    "decí",
    "deci",
    "comé",
    "come",
    "prepará",
    "prepara",
    "anotá",
    "anota",
    "cortá",
    "corta",
    "bajá",
    "baja",
    "reemplazá",
    "reemplaza",
    "preguntá",
    "pregunta",
    "pesá",
    "pesa",
    "serví",
    "servi",
    "esperá",
    "espera",
    "llená",
    "llena",
    "cumplí",
    "cumpli",
    "mandá",
    "manda",
    "dejá",
    "deja",
    # note: toma/tomá omitted — "tomate" (noun) would false-positive; "tomalo" is in BARE
    "mirá",
    "mira",
    "sacá",
    "saca",
    "poné",
    "pone",
    "mostrá",
    "mostra",
    "avisá",
    "avisa",
    "llamá",
    "llama",
    "guardá",
    "guarda",
    "probá",
    "proba",
    "buscá",
    "busca",
    "contá",
    "conta",
    "escribí",
    "escribi",
    "terminá",
    "termina",
    "alejá",
    "aleja",
    "pará",
    "para",
    "levantá",
    "levanta",
    "acordá",
    "acorda",
    "olvidá",
    "olvida",
    "fijá",
    "fija",
    "sentá",
    "senta",
    "presentá",
    "presenta",
    "lavá",
    "lava",
    "bañá",
    "baña",
}
# Valid words that end like voseo but are not 2nd-person voseo in this corpus.
VOSEO_WHITELIST = {
    # adverbs / nouns / interrogatives
    "más",
    "demás",
    "detrás",
    "atrás",
    "después",
    "además",
    "jamás",
    "interés",
    "desinterés",
    "estrés",
    "inglés",
    "revés",
    "través",
    "café",
    "sofá",
    "categoría",
    "día",
    "días",
    "menú",
    "país",
    "raíz",
    "qué",
    "quién",
    "quiénes",
    "cuándo",
    "cómo",
    "dónde",
    "porqué",
    "jehová",
    "té",
    "tentempié",
    # ser/estar/saber/dar monosyllables and short forms (tú or 1st)
    "sé",
    "dé",
    "dí",
    "oí",
    "fuí",
    "está",
    "estás",
    "estés",
    "esté",
    "acá",
    "allá",
    "aquí",
    "ahí",
    "así",
    "sí",
    "mí",
    "tí",
    # futures / 1st person (not voseo)
    "harás",
    "serás",
    "estarás",
    "podrás",
    "tendrás",
    "darás",
    "verás",
    "sabrás",
    "querrás",
    "vivirás",
    "comerás",
    "beberás",
    "irás",
    "acostarás",
    "saciarás",
    "dirás",
    "saldrás",
    "vendrás",
    "pondrás",
    "hallarás",
    "aplicarás",
    "bendecirás",
    "seré",
    "haré",
    "usaré",
    "ajustaré",
    "iré",
    "dejaré",
    "comeré",
    "saldrá",
    "anoté",
    "dejé",
    "usé",
    "cuidé",
    "cerré",
    "acumulé",
    "superé",
    "moví",
    # 1st person pretérito that collides with vos imperative spelling
    "elegí",
    # correct tú imperatives / enclitics with tilde (must NOT flag)
    "levántate",
    "alékjate",
    "alvéjate",
    "lávate",
    "báñate",
    "párate",
    "fíjate",
    "siéntate",
    "termínala",
    "escríbele",
    "acuérdate",
    "olvídate",
    "cállate",
    "vístete",
    "muévete",
    "mándale",
    "cuéntale",
    "dedícale",
    "tómalo",
    "pregúntale",
    "pregúntate",
    "cúmplelo",
    "cúmplela",
    "llénala",
    "llénalo",
    "ofrécele",
    "preséntate",
    "actúa",
    "desafía",
    "varía",
    "continúa",
    "mantén",
    "sostén",
    "sonríe",
    "dilo",
    "dile",
    "dime",
    "hazlo",
    "hazla",
    "pídele",
    "anótalos",
    "anótalo",
    "anótala",
    "córtalo",
    "prepárala",
    "cómela",
    "cómelo",
    "reemplázala",
    "reemplázalo",
    "bájalo",
    "pésate",
    "sírvete",
}


def find_voseo(text: str) -> list[str]:
    """Return voseo tokens that violate Latin American TÚ standard."""
    hits: list[str] = []
    if not text:
        return hits
    for m in VOSEO_EXPLICIT.finditer(text):
        hits.append(m.group(0))
    for m in VOSEO_PRESENT.finditer(text):
        w = m.group(1)
        if w.lower() in VOSEO_WHITELIST:
            continue
        hits.append(w)
    for m in VOSEO_ACUTE.finditer(text):
        w = m.group(1)
        low = w.lower()
        if low in VOSEO_WHITELIST:
            continue
        if VOSEO_FUTURE_OR_COND.search(low):
            continue
        hits.append(w)
    for m in VOSEO_ENCLITIC_BARE.finditer(text):
        w = m.group(0)
        if w.lower() in VOSEO_WHITELIST:
            continue
        hits.append(w)
    # Voseante imperative stem + enclitic (with or without acute before clitic)
    for m in VOSEO_ENCLITIC.finditer(text):
        word = m.group(0)
        low = word.lower()
        if low in VOSEO_WHITELIST:
            continue
        stem = m.group(1).lower()
        if stem in VOSEO_ENCLITIC_STEMS:
            hits.append(word)
    # stable unique order
    seen: set[str] = set()
    out: list[str] = []
    for h in hits:
        key = h.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(h)
    return out


def wc(s: str) -> int:
    return len(s.split())


def tokens(s: str) -> set[str]:
    return set(re.findall(r"[a-záéíóúñ]{3,}", fold(s)))


def similarity(a: str, b: str) -> float:
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def validate_day(d: dict, title_plain: str | None = None) -> list[str]:
    errs: list[str] = []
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
        # title quoted in any field
        if "«" in val or "»" in val:
            errs.append(f"quoted_title_chars:{k}")
        # quoted substring that equals title
    title = d.get("titulo", "")
    for k, val in d.items():
        if k in ("versiculo_texto", "versiculo_ref", "fuente"):
            continue
        s = str(val)
        if title and (f"«{title}»" in s or f'"{title}"' in s or f"“{title}”" in s):
            errs.append(f"title_quoted_in:{k}")

    if wc(title) > 7:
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
    # Repaso must be a single clean question — no "?." typos
    repaso = str(d.get("repaso", ""))
    if "?." in repaso or repaso.rstrip().endswith("?."):
        errs.append("repaso_?.")
    if repaso and not repaso.rstrip().endswith("?"):
        errs.append("repaso_no_?")

    blob = " ".join(str(d[k]) for k in d if k != "versiculo_texto")
    if USTED_WORDS.search(blob):
        errs.append(f"usted:{USTED_WORDS.search(blob).group(0)}")
    if USTED_TITLE.search(d.get("titulo", "")):
        errs.append(f"usted_title:{USTED_TITLE.search(d['titulo']).group(0)}")

    # Learning copy must be Latin American TÚ — no voseo (skip verse text).
    for k, val in d.items():
        if k in ("versiculo_texto", "versiculo_ref", "fuente", "fecha", "categoria"):
            continue
        for tok in find_voseo(str(val)):
            errs.append(f"voseo:{k}:{tok}")

    por = d.get("por_que", "")
    if SCIENCE.search(por):
        errs.append("ciencia_por_que")
    idea = d.get("idea", "")
    if idea and fold(idea.rstrip(".")) in fold(por):
        errs.append("por_que_contains_idea")
    if title and fold(title) in fold(por):
        errs.append("por_que_contains_title")
    if LOWER_AFTER_PERIOD.search(por):
        errs.append("por_que_lower_after_period")

    if BRIDGE_BAD.search(d.get("versiculo_puente", "").strip()):
        errs.append("bridge_template")

    # verse: fold-equal to RV1909 raw, plus required modern accents in display
    try:
        raw = raw_verse_text(d["versiculo_ref"])
        if fold(d["versiculo_texto"]) != fold(raw):
            errs.append("verse_mismatch")
        errs.extend(missing_tilde_errors(d["versiculo_texto"]))
        errs.extend(all_caps_word_errors(d["versiculo_texto"]))
        errs.extend(archaic_standalone_errors(d["versiculo_texto"]))
        # Real dictionary spellcheck (hunspell es via vendored spylls)
        for bad_word in spellcheck_verse_text(d["versiculo_texto"]):
            errs.append(f"spell:{bad_word}")
    except Exception as exc:  # noqa: BLE001
        errs.append(f"verse_error:{exc}")

    # banned passage types by ref heuristics
    ref = d.get("versiculo_ref", "")
    if re.search(r"(?i)^salmos\s+\d+:1$", ref):
        # psalm headers often verse 1 - soft flag if text looks like title
        if re.search(r"(?i)(salmo de|para el m[uú]sico|al jefe)", d.get("versiculo_texto", "")):
            errs.append("psalm_header")
    return errs


MAX_REF_USES = 2


def validate_corpus(days: list[dict]) -> dict:
    bad = []
    refs = Counter()
    ref_days: dict[str, list[int]] = {}
    minutes = 0
    for d in days:
        if d.get("pendiente"):
            continue
        ref = d.get("versiculo_ref")
        refs[ref] += 1
        ref_days.setdefault(ref, []).append(d.get("dia"))
        if re.search(r"(?i)10 minutos", d.get("accion_hoy", "")):
            minutes += 1
        errs = validate_day(d)
        if errs:
            bad.append({"dia": d.get("dia"), "errs": errs})

    # Global hard rule: no reference may appear more than MAX_REF_USES times
    # across the whole book-days corpus (not only within a batch).
    refs_over = []
    for ref, count in sorted(refs.items(), key=lambda x: (-x[1], x[0] or "")):
        if count > MAX_REF_USES:
            refs_over.append(
                {
                    "ref": ref,
                    "count": count,
                    "days": sorted(ref_days.get(ref, [])),
                }
            )
            for dia in ref_days.get(ref, []):
                bad.append(
                    {
                        "dia": dia,
                        "errs": [f"ref_used_gt{MAX_REF_USES}:{ref}({count}x)"],
                    }
                )

    # Pairwise similarity for disparador/error/accion:
    #   ≥ 0.9 → hard fail; 0.7–<0.9 → warn only; <0.7 → ignore
    sim_fails: list[dict] = []
    sim_warns: list[dict] = []
    ready = [d for d in days if not d.get("pendiente")]
    for field in ("disparador", "error_comun", "accion_hoy"):
        for i in range(len(ready)):
            for j in range(i + 1, len(ready)):
                s = similarity(ready[i].get(field, ""), ready[j].get(field, ""))
                if s < 0.7:
                    continue
                row = {
                    "field": field,
                    "a": ready[i]["dia"],
                    "b": ready[j]["dia"],
                    "sim": round(s, 3),
                }
                if s >= 0.9:
                    sim_fails.append(row)
                    bad.append(
                        {
                            "dia": ready[i]["dia"],
                            "errs": [
                                f"similarity>={0.9}:{field}:dia{ready[j]['dia']}({round(s, 3)})"
                            ],
                        }
                    )
                    bad.append(
                        {
                            "dia": ready[j]["dia"],
                            "errs": [
                                f"similarity>={0.9}:{field}:dia{ready[i]['dia']}({round(s, 3)})"
                            ],
                        }
                    )
                else:
                    sim_warns.append(row)
                if len(sim_fails) + len(sim_warns) > 80:
                    break
            if len(sim_fails) + len(sim_warns) > 80:
                break

    n = len(ready) or 1
    # Deduplicate day error rows (same dia may get day errs + ref errs)
    seen = set()
    uniq_bad = []
    for row in bad:
        key = (row.get("dia"), tuple(row.get("errs", [])))
        if key in seen:
            continue
        seen.add(key)
        uniq_bad.append(row)

    return {
        "days": len(ready),
        "validated_ok": len(ready) - len({r.get("dia") for r in uniq_bad}),
        "errorCount": len(uniq_bad),
        "errors": uniq_bad[:80],
        "refs_repeated_gt2": [r["ref"] for r in refs_over],
        "refs_over_limit": refs_over,
        "maxRefUses": max(refs.values()) if refs else 0,
        "uniqueRefs": len(refs),
        "acciones10min": minutes,
        "ratio10min": round(minutes / n, 3),
        "similarityFails": sim_fails[:40],
        "similarityFailCount": len(sim_fails),
        "similarityWarnings": sim_warns[:40],
        "similarityWarningCount": len(sim_warns),
        # Back-compat alias: flags = warnings only (fails are in errors)
        "similarityFlags": sim_warns[:40],
        "similarityFlagCount": len(sim_warns),
        "failed": bool(uniq_bad) or bool(refs_over) or bool(sim_fails),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", type=Path)
    args = ap.parse_args()
    data = json.loads(args.path.read_text(encoding="utf-8"))
    days = data.get("days", data if isinstance(data, list) else [])
    report = validate_corpus(days)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    # Hard fail: day errors, ref over-use, or similarity ≥ 0.9
    if report.get("failed") or report.get("refs_repeated_gt2") or report.get("similarityFailCount"):
        sys.exit(1)


if __name__ == "__main__":
    main()

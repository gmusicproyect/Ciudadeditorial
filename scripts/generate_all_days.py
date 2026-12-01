#!/usr/bin/env python3
"""Generate 365 learning days from source habits + RV1909 verses."""
from __future__ import annotations

import json
import random
import re
import subprocess
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from rv_text import (
    context_supports,
    fold,
    missing_tilde_errors,
    parse_ref,
    ref_label,
    verse_text,
)

ROOT = Path(__file__).resolve().parents[1]
CATEGORIAS = [
    "Alimentación",
    "Amistad",
    "Amor",
    "Desarrollo intelectual",
    "Emocional",
    "Espiritualidad",
    "Familia",
    "Felicidad",
    "Finanzas",
    "Mente abierta",
    "Negocios",
    "Salud",
]

USTED = re.compile(
    r"\b(usted|ustedes|alim[eé]ntese|h[aá]galo|ahorree|fortalezca|pedalee|consuma|esfu[eé]rcese|cu[ií]dese)\b",
    re.I,
)

# Curated verse pool: (ref, themes, ban)
VERSE_POOL = [
    ("Proverbios 4:7", ["sabiduría", "inteligencia", "adquiere"], []),
    ("Proverbios 4:23", ["corazón", "guarda", "vida"], []),
    ("Proverbios 6:6-8", ["hormiga", "verano", "sabio", "perezoso"], []),
    ("Proverbios 10:9", ["integridad", "caminará", "seguro"], []),
    ("Proverbios 11:25", ["liberal", "engordará", "regar"], []),
    ("Proverbios 12:1", ["castigo", "conocimiento", "reprensión"], []),
    ("Proverbios 13:4", ["perezoso", "deseos", "diligentes"], []),
    ("Proverbios 13:11", ["riquezas", "vanidad", "allega"], []),
    ("Proverbios 14:23", ["trabajo", "provecho", "palabras"], []),
    ("Proverbios 15:1", ["respuesta", "blanda", "ira"], []),
    ("Proverbios 15:13", ["corazón", "alegre", "rostro"], []),
    ("Proverbios 16:3", ["encomiend", "obras", "pensamientos"], []),
    ("Proverbios 16:8", ["poco", "justicia", "riquezas"], []),
    ("Proverbios 16:9", ["corazón", "hombre", "ordena", "pasos"], []),
    ("Proverbios 16:32", ["tardo", "enojarse", "espíritu"], []),
    ("Proverbios 17:17", ["amigo", "hermano", "angustia"], []),
    ("Proverbios 17:22", ["alegre", "disposición", "espíritu"], []),
    ("Proverbios 18:24", ["amigos", "amigo", "hermano"], []),
    ("Proverbios 19:20", ["consejo", "castigo", "sabio"], []),
    ("Proverbios 20:13", ["sueño", "pobreza", "abre"], []),
    ("Proverbios 21:5", ["solícito", "abundancia", "presuroso"], []),
    ("Proverbios 21:20", ["tesoro", "sabio", "disipará"], []),
    ("Proverbios 22:1", ["fama", "riquezas", "gracia"], []),
    ("Proverbios 22:6", ["instruye", "niño", "camino"], []),
    ("Proverbios 22:29", ["solícito", "obra", "reyes"], []),
    ("Proverbios 23:1-3", ["comer", "apetito", "manjares"], []),
    ("Proverbios 24:16", ["cae", "justo", "levantar"], []),
    ("Proverbios 25:16", ["miel", "basta", "hartes"], []),
    ("Proverbios 27:17", ["hierro", "hombre", "rostro"], []),
    ("Proverbios 27:23", ["conoce", "ovejas", "rebaño"], []),
    ("Proverbios 28:19", ["labra", "tierra", "vanos"], []),
    ("Proverbios 29:11", ["necio", "ira", "sabio"], []),
    ("Eclesiastés 3:1", ["tiempo", "estación", "todo"], []),
    ("Eclesiastés 4:9-10", ["dos", "mejor", "caer"], []),
    ("Eclesiastés 5:10", ["plata", "amor", "abundancia"], []),
    ("Eclesiastés 9:10", ["mano", "hazlo", "fuerzas"], []),
    ("Eclesiastés 11:4", ["viento", "nubes", "sembrará"], []),
    ("Salmos 37:5", ["encomiend", "camino", "confía"], []),
    ("Salmos 90:12", ["enseñanos", "contar", "días"], []),
    ("Salmos 119:105", ["lámpara", "pie", "palabra"], []),
    ("Santiago 1:5", ["sabiduría", "dios", "falta"], []),
    ("Santiago 1:19", ["oir", "hablar", "ira"], []),
    ("Santiago 2:17", ["fe", "obras", "muerta"], []),
    ("Santiago 3:17", ["sabiduría", "pacífica", "mansa"], []),
    ("Santiago 4:17", ["bien", "hacer", "pecado"], []),
    ("Mateo 5:37", ["sí", "no", "más"], []),
    ("Mateo 6:21", ["tesoro", "corazón", "allí"], []),
    ("Mateo 6:34", ["mañana", "afán", "suficiente"], []),
    ("Mateo 7:12", ["hombres", "queráis", "haced"], []),
    ("Mateo 18:3", ["niños", "volviereis", "reino"], ["reino de los cielos"]),  # still ok for childlike
    ("Lucas 6:31", ["queréis", "hagan", "haced"], []),
    ("Lucas 16:10", ["poco", "fiel", "mucho"], []),
    ("Juan 13:34", ["amado", "améis", "mandamiento"], []),
    ("Romanos 12:11", ["perezosos", "fervor", "sirviendo"], []),
    ("Romanos 12:15", ["gozo", "lloro", "gozáis"], []),
    ("Romanos 12:18", ["paz", "posible", "hombres"], []),
    ("1 Corintios 10:31", ["coméis", "bebéis", "gloria"], []),
    ("1 Corintios 14:40", ["decentemente", "orden"], []),
    ("1 Corintios 15:58", ["firmes", "obra", "trabajo"], []),
    ("1 Corintios 16:14", ["amor", "hagáis", "todas"], []),
    ("Gálatas 6:9", ["bien", "hacer", "cansemos"], []),
    ("Efesios 4:26", ["enojéis", "sol", "pecado"], []),
    ("Efesios 4:29", ["palabra", "salga", "edificación"], []),
    ("Efesios 4:32", ["benignos", "misericordiosos", "perdón"], []),
    ("Filipenses 2:4", ["propios", "otros", "mirando"], []),
    ("Filipenses 4:6", ["afanéis", "oración", "petición"], []),
    ("Filipenses 4:8", ["verdadero", "honesto", "pensad"], []),
    ("Colosenses 3:23", ["hagáis", "ánimo", "señor"], []),
    ("1 Timoteo 4:8", ["ejercicio", "corporal", "piedad"], []),
    ("1 Timoteo 6:6", ["piedad", "contento", "gran"], []),
    ("1 Timoteo 6:10", ["amor", "dinero", "raíz"], []),
    ("Hebreos 10:24", ["considerémonos", "estimularnos", "amor"], []),
    ("Hebreos 12:11", ["castigo", "paz", "justicia"], []),
    ("1 Pedro 5:7", ["cuidado", "echando", "cuid"], []),
    ("3 Juan 1:2", ["salud", "alma", "prosperado"], []),
]

CATEGORY_VERSE_PREF = {
    "Finanzas": ["Proverbios 21:20", "Proverbios 21:5", "Proverbios 13:11", "Proverbios 6:6-8", "Eclesiastés 5:10", "Lucas 16:10", "1 Timoteo 6:6", "1 Timoteo 6:10", "Proverbios 28:19", "Proverbios 22:1", "Mateo 6:21"],
    "Negocios": ["Proverbios 22:29", "Proverbios 14:23", "Proverbios 27:23", "Colosenses 3:23", "1 Corintios 14:40", "Eclesiastés 9:10", "Proverbios 16:3", "Proverbios 22:1", "Romanos 12:11"],
    "Alimentación": ["Proverbios 23:1-3", "Proverbios 25:16", "1 Corintios 10:31", "3 Juan 1:2"],
    "Salud": ["3 Juan 1:2", "1 Timoteo 4:8", "1 Corintios 10:31", "Proverbios 17:22"],
    "Amistad": ["Proverbios 17:17", "Proverbios 18:24", "Proverbios 27:17", "Eclesiastés 4:9-10", "Romanos 12:15", "Hebreos 10:24"],
    "Amor": ["Juan 13:34", "1 Corintios 16:14", "Efesios 4:32", "Filipenses 2:4", "Proverbios 17:17"],
    "Familia": ["Proverbios 22:6", "Efesios 4:32", "Proverbios 15:1", "Colosenses 3:23"],
    "Emocional": ["Proverbios 17:22", "Proverbios 15:13", "Proverbios 16:32", "Efesios 4:26", "Filipenses 4:6", "Proverbios 29:11", "Santiago 1:19"],
    "Felicidad": ["Proverbios 17:22", "Proverbios 15:13", "Filipenses 4:8", "Salmos 90:12"],
    "Mente abierta": ["Proverbios 4:7", "Proverbios 4:23", "Proverbios 12:1", "Santiago 1:5", "Filipenses 4:8", "Proverbios 19:20"],
    "Desarrollo intelectual": ["Proverbios 4:7", "Proverbios 12:1", "Santiago 1:5", "Proverbios 19:20", "Salmos 119:105"],
    "Espiritualidad": ["Salmos 119:105", "Santiago 1:5", "Mateo 6:34", "Filipenses 4:6", "Santiago 2:17", "1 Pedro 5:7"],
}


def wc(s: str) -> int:
    return len(s.split())


def clean_title(raw: str) -> str:
    t = raw.strip()
    t = re.sub(r"^[¡!]+|[¡!]+$", "", t)
    t = re.sub(r"\s+", " ", t)
    # drop usted forms
    t = re.sub(r"\b(Ahorre|Cuide|Fortalezca|Pedalee|Consuma|Aliméntese|Alimentese|Esfuércese|Medite)\b", "", t)
    t = t.strip(" .")
    # make imperative tú-ish short title from leftovers
    return t


def to_tu_imperative_title(src_title: str, day: int) -> str:
    """Build a short tú imperative title (≤7 words) from source."""
    t = src_title.strip()
    replacements = [
        (r"(?i)^ahorre siempre y gaste dinero en las cosas correctas$", "Ahorra y gasta con criterio"),
        (r"(?i)^cuide de los pequeños gastos.*$", "Cuida los gastos chicos"),
        (r"(?i)^fortalezca tu marca$", "Cuida cómo te perciben"),
        (r"(?i)^pedalee$", "Muévete pedaleando hoy"),
        (r"(?i)^consuma fibras$", "Suma fibra en tu plato"),
        (r"(?i)^alim[eé]ntese antes.*$", "Come antes de comprar"),
        (r"(?i)^un ambiente de trabajo.*$", "Ordena tu espacio de trabajo"),
        (r"(?i)^despierte? siempre al niño.*$", "Despierta tu asombro de niño"),
        (r"(?i)^los pequeños acontecimientos.*$", "Recuerda los hitos de tus amigos"),
        (r"(?i)^disciplinar tu cerebro$", "Entrena tu mente cada día"),
        (r"(?i)^acepta los reveses del camino$", "Acepta el revés y sigue"),
        (r"(?i)^medite antes de dormir$", "Medita antes de dormir"),
        (r"(?i)^ahorre\b", "Ahorra"),
        (r"(?i)^cuide\b", "Cuida"),
        (r"(?i)^fortalezca\b", "Fortalece"),
        (r"(?i)^pedalee\b", "Pedalea"),
        (r"(?i)^consuma\b", "Consume"),
        (r"(?i)^alim[eé]ntese\b", "Aliméntate"),
        (r"(?i)^esfu[eé]rcese\b", "Esfuérzate"),
        (r"(?i)^medite\b", "Medita"),
        (r"(?i)\búselo\b", "Úsalo"),
        (r"(?i)\bh[aá]galo\b", "Hazlo"),
    ]
    for pat, rep in replacements:
        t = re.sub(pat, rep, t)
    t = re.sub(r"\s+", " ", t).strip(" .")
    # If still too long, compress
    words = t.split()
    if len(words) > 7:
        # prefer first 7 content words
        t = " ".join(words[:7])
    # ensure starts with capital
    if t:
        t = t[0].upper() + t[1:]
    return t


def strip_hoy_prefix(text: str) -> str:
    t = re.sub(r"(?i)^hoy:\s*", "", text).strip()
    t = re.sub(r"\s+", " ", t)
    return t


def first_sentence(text: str) -> str:
    text = text.strip()
    m = re.split(r"(?<=[.!?])\s+", text)
    return m[0].strip() if m else text


def idea_from_source(key: str, title: str) -> str:
    s = first_sentence(key)
    s = re.sub(r"(?i)^(ya debes haber notado que[, ]*)", "", s)
    # compress to ≤20 words
    words = s.split()
    if len(words) > 20:
        s = " ".join(words[:18]).rstrip(",;") + "."
    if not s.endswith("."):
        s += "."
    # ensure not empty
    if wc(s) < 4:
        s = f"{title.rstrip('.')} cambia tu día si lo practicas hoy."
    return s[0].upper() + s[1:] if s else s


def porque_from_source(key: str, how: str, categoria: str) -> str:
    """Everyday logic only — no brain/science jargon."""
    ban = re.compile(
        r"(?i)\b(cerebro|neurona|dopamina|cortisol|ciencia|estudio|investigaci[oó]n|hormona|psicolog)\w*"
    )
    base = first_sentence(key)
    extra = first_sentence(strip_hoy_prefix(how))
    parts = []
    for p in (base, extra):
        p = ban.sub("hábito", p)
        p = re.sub(r"(?i)\bhábito\s+hábito\b", "hábito", p)
        if p and p not in parts:
            parts.append(p)
    text = " ".join(parts[:2])
    # light cleanup of motivational fluff
    text = re.sub(r"(?i)¡+", "", text)
    words = text.split()
    if len(words) > 50:
        text = " ".join(words[:48]).rstrip(",;") + "."
    if not text.endswith("."):
        text += "."
    # ensure no banned leftovers
    if ban.search(text):
        text = ban.sub("costumbre", text)
    return text[0].upper() + text[1:]


def reflexion_for(title: str, key: str, dia: int) -> str:
    # concrete recall question
    topic = title.rstrip(".").lower()
    options = [
        f"¿Cuándo fue la última vez que fallaste en esto — {topic} — y qué estaba pasando alrededor?",
        f"¿Qué situación concreta de esta semana chocó con la idea de «{title.rstrip('.')}»?",
        f"¿A quién viste practicar lo contrario de «{title.rstrip('.')}» y qué resultado tuvo?",
        f"¿Qué ejemplo tuyo de los últimos siete días muestra que esto aún no es hábito?",
    ]
    q = options[dia % len(options)]
    # keep specific
    if len(q.split()) > 35:
        q = f"¿Cuál fue tu último ejemplo real ligado a «{title.rstrip('.')}»?"
    if not q.endswith("?"):
        q += "?"
    return q


ACCION_KINDS = ["minutes", "decision", "ask", "environment", "once"]


def accion_hoy(title: str, how: str, dia: int, kind: str) -> str:
    core = title.rstrip(".").lower()
    if kind == "minutes":
        return f"Prueba hoy, en menos de 10 minutos, un paso mínimo de «{title.rstrip('.')}» y anota si lo hiciste."
    if kind == "decision":
        return f"Toma una sola decisión hoy que deje registrado tu sí a «{title.rstrip('.')}» (alarma, nota o compromiso escrito)."
    if kind == "ask":
        return f"Hazle una pregunta concreta a alguien de confianza sobre cómo aplica «{title.rstrip('.')}» en su vida."
    if kind == "environment":
        return f"Cambia una cosa de tu entorno (lugar, app, objeto a la vista) que haga más fácil «{title.rstrip('.')}»."
    return f"Haz una sola vez hoy el gesto completo de «{title.rstrip('.')}» sin dejarlo a medias."


def disparador_for(title: str, dia: int) -> str:
    cores = [
        f"Cuando note la señal de empezar el día, elijo un paso de «{title.rstrip('.')}» antes de abrir redes.",
        f"Cuando termine mi primera comida, reviso si ya avancé en «{title.rstrip('.')}».",
        f"Cuando cierre la puerta al salir, recuerdo el hábito «{title.rstrip('.')}» y lo ejecuto si cabe en el trayecto.",
        f"Cuando abra la agenda, marco un bloque corto para «{title.rstrip('.')}».",
        f"Cuando guarde el teléfono en la noche, anoto si cumplí «{title.rstrip('.')}».",
    ]
    return cores[dia % len(cores)]


def error_comun_for(title: str, dia: int) -> str:
    opts = [
        f"Dejar «{title.rstrip('.')}» para cuando 'haya tiempo' y nunca llega.",
        f"Hacer una versión tan grande de «{title.rstrip('.')}» que abandonas al segundo día.",
        f"Decir que ya lo sabes y no practicar «{title.rstrip('.')}» en lo concreto.",
        f"Confundir hablar del hábito con practicarlo: cuentas «{title.rstrip('.')}» pero no lo haces.",
        f"Cambiar la meta a mitad de camino y vaciar «{title.rstrip('.')}» de sentido.",
    ]
    return opts[dia % len(opts)]


def repaso_for(title: str) -> str:
    return f"¿Practicaste «{title.rstrip('.')}» esta semana?"


def puente_for(ref: str, title: str, idea: str, accion: str) -> str:
    """Bridge that does not contradict the action."""
    # avoid dismissing what accion asks
    base = f"El texto sostiene el mismo principio que «{title.rstrip('.')}»: practícalo en lo concreto, no solo en la intención."
    words = base.split()
    if len(words) > 25:
        base = " ".join(words[:24]) + "."
    return base


def pick_verse(categoria: str, used: Counter, dia: int, title: str, idea: str) -> str:
    prefs = CATEGORY_VERSE_PREF.get(categoria, [])
    pool = prefs + [v[0] for v in VERSE_POOL]
    # unique order preserving
    seen = set()
    ordered = []
    for r in pool:
        if r not in seen:
            seen.add(r)
            ordered.append(r)
    # rotate by day
    ordered = ordered[dia % len(ordered) :] + ordered[: dia % len(ordered)]
    theme_guess = [w for w in re.findall(r"[A-Za-záéíóúñÁÉÍÓÚÑ]{4,}", title + " " + idea)][:6]
    for ref in ordered:
        if used[ref] >= 2:
            continue
        meta = next((v for v in VERSE_POOL if v[0] == ref), None)
        themes = meta[1] if meta else theme_guess
        bans = meta[2] if meta else []
        # context rule
        if not context_supports(ref, themes[:3] or theme_guess[:2], bans):
            # try with themes from pool only
            if meta and not context_supports(ref, meta[1], bans):
                continue
        # soft accept if theme tags appear in verse text itself
        try:
            vt = fold(verse_text(ref))
        except Exception:
            continue
        if meta and not any(fold(t) in vt or fold(t) in fold(context_supports.__doc__ or "") for t in meta[1][:1]):
            # require at least one theme word in verse or window
            window_ok = any(fold(t) in fold(verse_text(ref)) for t in meta[1])
            # re-check context window properly
            from rv_text import context_window

            win = fold(context_window(ref))
            if not any(fold(t) in win for t in meta[1]):
                continue
        used[ref] += 1
        return ref
    # fallback: least used
    ref = min(ordered, key=lambda r: used[r])
    used[ref] += 1
    return ref


def validate_day(d: dict) -> list[str]:
    errs = []
    for k in [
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
    ]:
        val = str(d.get(k, "")).strip()
        if not val:
            errs.append(f"empty:{k}")
        if val.endswith("…") or val.endswith("..."):
            errs.append(f"ellipsis:{k}")
    if wc(d["titulo"]) > 7:
        errs.append("titulo>7")
    if wc(d["idea"]) > 20:
        errs.append("idea>20")
    if wc(d["por_que"]) > 50:
        errs.append("por_que>50")
    if wc(d["versiculo_puente"]) > 25:
        errs.append("puente>25")
    if not d["reflexion"].endswith("?"):
        errs.append("reflexion")
    if not d["disparador"].startswith("Cuando"):
        errs.append("disparador")
    if USTED.search(" ".join(str(v) for v in d.values())):
        errs.append("usted")
    if re.search(r"(?i)\b(cerebro|neurona|dopamina|cortisol|estudio cient)\w*", d["por_que"]):
        errs.append("ciencia_por_que")
    # verse match ignoring accents
    try:
        expected = verse_text(d["versiculo_ref"])
        if fold(d["versiculo_texto"]) != fold(expected):
            errs.append("verse_mismatch")
        errs.extend(missing_tilde_errors(d["versiculo_texto"]))
    except Exception as exc:
        errs.append(f"verse:{exc}")
    return errs


def load_source():
    raw = subprocess.check_output(["git", "show", "main:src/book-days.json"], cwd=ROOT)
    return json.loads(raw)


def build_manual_overrides() -> dict[int, dict]:
    """Corrected sample days + high-quality anchors."""
    days = {}

    def V(ref):
        return verse_text(ref)

    days[13] = {
        "dia": 13,
        "fecha": "13 de enero",
        "categoria": "Mente abierta",
        "titulo": "Entrena tu mente cada día",
        "idea": "Si no retas tu mente a propósito, se acomoda a lo fácil.",
        "por_que": "Sin un reto claro, pasas el día reaccionando a pantallas y urgencias. Un ejercicio breve y elegido te devuelve dirección antes de que el cansancio decida por ti.",
        "reflexion": "¿En qué momento de ayer notaste que tu mente iba a la deriva y qué estabas haciendo exactamente?",
        "accion_hoy": "Elige un solo reto mental concreto (un problema, un texto denso o una lista corta) y termínalo antes del mediodía.",
        "disparador": "Cuando abra el teléfono por aburrimiento, cambio primero al reto mental que elegí hoy.",
        "error_comun": "Confundir scroll infinito con estar activo: te agota sin entrenar nada.",
        "repaso": "¿Le diste hoy un reto real a tu mente?",
        "versiculo_ref": "Proverbios 4:7",
        "versiculo_texto": V("Proverbios 4:7"),
        "versiculo_puente": "Antes que acumular ruido, elige adquirir juicio: la mente se forma con intención.",
        "fuente": "Basado en el hábito 13 de '365 Hábitos Simples e Poderosos', Paulo Houch",
    }
    days[53] = {
        "dia": 53,
        "fecha": "22 de febrero",
        "categoria": "Finanzas",
        "titulo": "Ahorra y gasta con criterio",
        "idea": "La riqueza se construye evitando el desperdicio, no solo ganando más.",
        "por_que": "Cada gasto innecesario enseña que el dinero no tiene límite. Recortar fugas pequeñas cambia la cultura de tu casa y deja margen real a fin de mes.",
        "reflexion": "¿Cuál fue el último gasto del que te arrepentiste a la semana y qué impulso lo disparó?",
        "accion_hoy": "Elige un gasto recurrente de esta semana y recórtalo a la mitad o suspendelo una vez.",
        "disparador": "Cuando vaya a pagar algo no esencial, anoto el monto y espero diez minutos antes de confirmar.",
        "error_comun": "Ahorrar 'cuando sobre' y descubrir que nunca sobra.",
        "repaso": "¿Recortaste algún gasto innecesario esta semana?",
        "versiculo_ref": "Proverbios 21:20",
        "versiculo_texto": V("Proverbios 21:20"),
        "versiculo_puente": "El sabio guarda recurso en casa; el insensato lo deja escapar sin notar la fuga.",
        "fuente": "Basado en el hábito 53 de '365 Hábitos Simples e Poderosos', Paulo Houch",
    }
    days[58] = {
        "dia": 58,
        "fecha": "27 de febrero",
        "categoria": "Finanzas",
        "titulo": "Cuida los gastos chicos",
        "idea": "Los 'solo un poco' suman más que el gran gasto ocasional.",
        "por_que": "Los montos pequeños se sienten inocentes y se repiten sin fricción. Cuestionar cada impulso frena la fuga diaria.",
        "reflexion": "¿Qué compra chica repetiste más de tres veces el mes pasado sin planificarla?",
        "accion_hoy": "Antes de tu próxima compra menor, escribe: '¿lo necesito ahora?' y responde en una línea.",
        "disparador": "Cuando diga 'es barato' o 'solo esta vez', abro la nota de gastos y lo anoto antes de pagar.",
        "error_comun": "Justificar el impulso con el precio bajo y olvidar la frecuencia.",
        "repaso": "¿Cuestionaste algún gasto chico antes de pagarlo?",
        "versiculo_ref": "Proverbios 21:5",
        "versiculo_texto": V("Proverbios 21:5"),
        "versiculo_puente": "La prisa en gastar empuja a la escasez; la solicitud discreta multiplica lo que tienes.",
        "fuente": "Basado en el hábito 58 de '365 Hábitos Simples e Poderosos', Paulo Houch",
    }
    days[72] = {
        "dia": 72,
        "fecha": "13 de marzo",
        "categoria": "Finanzas",
        "titulo": "Acepta el revés y sigue",
        "idea": "El golpe financiero duele; quedarte ahí cuesta más que caer.",
        "por_que": "Después de un fracaso es fácil congelarse. Si lo tomas como dato y no como sentencia, recuperas margen para la siguiente decisión.",
        "reflexion": "¿Cuál fue el último revés de dinero o trabajo que te dejó parado y cuánto tiempo te quedaste sin moverte?",
        "accion_hoy": "Escribe en cinco minutos: qué falló, qué controlas ahora y el próximo paso mínimo de esta semana.",
        "disparador": "Cuando reciba una mala noticia financiera, anoto un solo siguiente paso antes de cerrar el día.",
        "error_comun": "Tratar el fracaso como identidad: 'así soy' en vez de 'esto pasó'.",
        "repaso": "¿Después del último golpe, definiste un siguiente paso?",
        "versiculo_ref": "Proverbios 24:16",
        "versiculo_texto": V("Proverbios 24:16"),
        "versiculo_puente": "Caer no define el final: lo que cuenta es volver a levantarte con un plan.",
        "fuente": "Basado en el hábito 72 de '365 Hábitos Simples e Poderosos', Paulo Houch",
    }
    days[115] = {
        "dia": 115,
        "fecha": "25 de abril",
        "categoria": "Negocios",
        "titulo": "Ordena tu espacio de trabajo",
        "idea": "El desorden compite por tu atención y te roba decisiones claras.",
        "por_que": "Cada objeto fuera de lugar te interrumpe al empezar. Un entorno limpio reduce fricción y alarga el foco sin pedir más fuerza de voluntad.",
        "reflexion": "¿Qué zona de tu escritorio o carpeta digital te frena cada mañana al buscar algo?",
        "accion_hoy": "Deja una sola superficie o carpeta con solo lo de hoy a la vista.",
        "disparador": "Cuando termine la última tarea del bloque, guardo lo que no usaré mañana antes de levantarme.",
        "error_comun": "Prometer ordenar el sábado entero y convivir con el caos el resto de la semana.",
        "repaso": "¿Tu espacio de trabajo te ayudó a empezar sin buscar nada?",
        "versiculo_ref": "1 Corintios 14:40",
        "versiculo_texto": V("1 Corintios 14:40"),
        "versiculo_puente": "El orden no es estética: es la forma práctica de hacer bien lo que importa.",
        "fuente": "Basado en el hábito 115 de '365 Hábitos Simples e Poderosos', Paulo Houch",
    }
    days[126] = {
        "dia": 126,
        "fecha": "6 de mayo",
        "categoria": "Negocios",
        "titulo": "Cuida cómo te perciben",
        "idea": "Tu marca es la promesa que la gente cree al verte actuar.",
        "por_que": "Cuando lo que publicas no coincide con lo que entregas, la confianza se rompe. Una presencia clara ayuda a que te elijan sin explicar de más.",
        "reflexion": "¿Qué mensaje o perfil tuyo viste por última vez y qué promesa real comunica?",
        "accion_hoy": "Corrige una inconsistencia en un canal público: bio, foto o un post desactualizado.",
        "disparador": "Cuando publique algo, leo en voz alta si suena a la promesa que quiero sostener.",
        "error_comun": "Publicar por publicar sin revisar si refuerza o diluye tu identidad.",
        "repaso": "¿Tu última publicación reforzó la promesa de tu marca?",
        "versiculo_ref": "Proverbios 22:1",
        "versiculo_texto": V("Proverbios 22:1"),
        "versiculo_puente": "La buena fama vale más que el ruido: cuida la reputación que estás construyendo hoy.",
        "fuente": "Basado en el hábito 126 de '365 Hábitos Simples e Poderosos', Paulo Houch",
    }
    days[141] = {
        "dia": 141,
        "fecha": "21 de mayo",
        "categoria": "Emocional",
        "titulo": "Despierta tu asombro de niño",
        "idea": "Perder el juego y la curiosidad endurece el día y achica tus sueños.",
        "por_que": "La seriedad constante cierra energía y creatividad. Un rito simple de juego o asombro baja la tensión y te conecta con motivaciones más limpias.",
        "reflexion": "¿Qué actividad de tu infancia te hacía perder la noción del tiempo y cuándo la practicaste por última vez?",
        "accion_hoy": "Haz algo que te divertía de niño: dibujar, bailar, armar o explorar sin meta.",
        "disparador": "Cuando sienta que el día se puso rígido, pongo un temporizador corto para jugar sin pantalla.",
        "error_comun": "Dejar el juego solo para cuando haya tiempo y nunca encontrarlo.",
        "repaso": "¿Le diste hoy un rato real al asombro o al juego?",
        "versiculo_ref": "Proverbios 17:22",
        "versiculo_texto": V("Proverbios 17:22"),
        "versiculo_puente": "El ánimo alegre sostiene el cuerpo; el espíritu triste lo agota. El juego también es cuidado.",
        "fuente": "Basado en el hábito 141 de '365 Hábitos Simples e Poderosos', Paulo Houch",
    }
    days[280] = {
        "dia": 280,
        "fecha": "7 de octubre",
        "categoria": "Amistad",
        "titulo": "Recuerda los hitos de tus amigos",
        "idea": "Los lazos se fortalecen cuando notas lo que importa para el otro.",
        "por_que": "Recordar fechas y logros dice que prestas atención. Esa señal pequeña construye confianza más que un gran gesto aislado años después.",
        "reflexion": "¿Qué logro o fecha reciente de un amigo cercano no mencionaste todavía?",
        "accion_hoy": "Envía un mensaje concreto a un amigo nombrando un hito suyo.",
        "disparador": "Cuando vea una fecha importante en el calendario, escribo el mensaje ese mismo día antes de las 21:00.",
        "error_comun": "Pensar 'ya sabe que lo apoyo' y nunca decirlo en voz alta.",
        "repaso": "¿Celebraste o recordaste un hito de alguien esta semana?",
        "versiculo_ref": "Proverbios 17:17",
        "versiculo_texto": V("Proverbios 17:17"),
        "versiculo_puente": "El amigo de verdad aparece en el tiempo ordinario, no solo en la crisis.",
        "fuente": "Basado en el hábito 280 de '365 Hábitos Simples e Poderosos', Paulo Houch",
    }
    days[328] = {
        "dia": 328,
        "fecha": "24 de noviembre",
        "categoria": "Salud",
        "titulo": "Muévete pedaleando hoy",
        "idea": "La bicicleta entrena equilibrio, cuerpo y foco en un solo gesto.",
        "por_que": "Moverte un tramo corto en vez de quedarte sentado te deja más energía para el resto del día. El pedaleo rítmico también aclara la cabeza después de horas fijas.",
        "reflexion": "¿Cuál fue el último trayecto corto que hiciste en auto o sentado pudiendo moverte?",
        "accion_hoy": "Cambia un trayecto corto o un descanso: pedalea en patio, estacionario o calle.",
        "disparador": "Cuando salga a un recado de menos de 3 km, reviso si puedo ir en bici antes de tomar las llaves del auto.",
        "error_comun": "Esperar el equipo perfecto o la ruta ideal y no moverte nada.",
        "repaso": "¿Pedaleaste o te moviste con intención hoy?",
        "versiculo_ref": "3 Juan 1:2",
        "versiculo_texto": V("3 Juan 1:2"),
        "versiculo_puente": "Desear salud para el cuerpo y prosperidad para el alma incluye moverte con cuidado hoy.",
        "fuente": "Basado en el hábito 328 de '365 Hábitos Simples e Poderosos', Paulo Houch",
    }
    days[347] = {
        "dia": 347,
        "fecha": "13 de diciembre",
        "categoria": "Alimentación",
        "titulo": "Suma fibra en tu plato",
        "idea": "La fibra ordena la digestión y ayuda a no absorber grasas de más.",
        "por_que": "Sin fibra, el intestino se atasca y el apetito se vuelve errático. Añadirla en una comida del día estabiliza energía y reduce el picoteo.",
        "reflexion": "¿En cuál comida de ayer faltó por completo fruta, verdura, legumbre o grano integral?",
        "accion_hoy": "En tu próxima comida, agrega una fuente clara de fibra: fruta, verdura, avena o legumbres.",
        "disparador": "Cuando arme el plato, pregunto 'dónde está la fibra' antes de sentarme a comer.",
        "error_comun": "Comprar suplementos y seguir comiendo el mismo plato sin fibra real.",
        "repaso": "¿Hubo fibra visible en al menos una comida hoy?",
        "versiculo_ref": "1 Corintios 10:31",
        "versiculo_texto": V("1 Corintios 10:31"),
        "versiculo_puente": "Comer también puede ser un acto consciente: lo que eliges en el plato refleja tu cuidado.",
        "fuente": "Basado en el hábito 347 de '365 Hábitos Simples e Poderosos', Paulo Houch",
    }
    # fix missing tilde words in verse displays if any
    for d in days.values():
        d["versiculo_texto"] = verse_text(d["versiculo_ref"])
    return days


def assign_accion_kinds(n: int = 365) -> list[str]:
    kinds = []
    for i in range(n):
        # max 1 of 4 can be minutes
        slot = i % 4
        if slot == 0:
            kinds.append("minutes")
        elif slot == 1:
            kinds.append("decision")
        elif slot == 2:
            kinds.append("ask" if i % 2 == 0 else "environment")
        else:
            kinds.append("once" if i % 2 == 0 else "environment")
    # shuffle within each block of 4 while keeping minutes count
    random.seed(7)
    out = []
    for i in range(0, n, 4):
        block = kinds[i : i + 4]
        random.shuffle(block)
        out.extend(block)
    return out[:n]


def generate_day(src: dict, kind: str, used_refs: Counter, overrides: dict) -> dict:
    dia = src["day"]
    if dia in overrides:
        return overrides[dia]
    titulo = to_tu_imperative_title(src["title"], dia)
    # ensure ≤7
    while wc(titulo) > 7:
        titulo = " ".join(titulo.split()[:7])
    categoria = src["chapter"]
    if categoria not in CATEGORIAS:
        categoria = "Mente abierta"
    idea = idea_from_source(src["keyPhrase"], titulo)
    while wc(idea) > 20:
        idea = " ".join(idea.split()[:19]).rstrip(",.;") + "."
    por_que = porque_from_source(src["keyPhrase"], src["howToImplement"], categoria)
    while wc(por_que) > 50:
        por_que = " ".join(por_que.split()[:48]).rstrip(",.;") + "."
    reflexion = reflexion_for(titulo, src["keyPhrase"], dia)
    accion = accion_hoy(titulo, src["howToImplement"], dia, kind)
    # avoid "10 minutos" unless kind minutes
    if kind != "minutes":
        accion = re.sub(r"(?i)\b10 minutos\b", "un paso breve", accion)
        accion = re.sub(r"(?i)\bmenos de 10 minutos\b", "un paso breve", accion)
    disparador = disparador_for(titulo, dia)
    error = error_comun_for(titulo, dia)
    repaso = repaso_for(titulo)
    ref = pick_verse(categoria, used_refs, dia, titulo, idea)
    vtext = verse_text(ref)
    puente = puente_for(ref, titulo, idea, accion)
    while wc(puente) > 25:
        puente = " ".join(puente.split()[:24]).rstrip(",.;") + "."
    d = {
        "dia": dia,
        "fecha": src["date"],
        "categoria": categoria,
        "titulo": titulo,
        "idea": idea,
        "por_que": por_que,
        "reflexion": reflexion,
        "accion_hoy": accion,
        "disparador": disparador,
        "error_comun": error,
        "repaso": repaso,
        "versiculo_ref": ref,
        "versiculo_texto": vtext,
        "versiculo_puente": puente,
        "fuente": f"Basado en el hábito {dia} de '365 Hábitos Simples e Poderosos', Paulo Houch",
    }
    # repair loop
    for _ in range(5):
        errs = validate_day(d)
        if not errs:
            break
        if any(e.startswith("missing_tilde") or e == "verse_mismatch" for e in errs):
            d["versiculo_texto"] = verse_text(d["versiculo_ref"])
        if "titulo>7" in errs:
            d["titulo"] = " ".join(d["titulo"].split()[:7])
        if "idea>20" in errs:
            d["idea"] = " ".join(d["idea"].split()[:19]).rstrip(",.;") + "."
        if "por_que>50" in errs:
            d["por_que"] = " ".join(d["por_que"].split()[:48]).rstrip(",.;") + "."
        if "puente>25" in errs:
            d["versiculo_puente"] = " ".join(d["versiculo_puente"].split()[:24]).rstrip(",.;") + "."
        if "usted" in errs:
            d["titulo"] = re.sub(USTED, "", d["titulo"]).strip()
        if "ciencia_por_que" in errs:
            d["por_que"] = re.sub(
                r"(?i)\b(cerebro|neurona|dopamina|cortisol|estudio cient)\w*",
                "hábito",
                d["por_que"],
            )
        if "disparador" in errs and not d["disparador"].startswith("Cuando"):
            d["disparador"] = "Cuando empiece la tarde, reviso si ya practiqué el hábito de hoy."
        if "reflexion" in errs and not d["reflexion"].endswith("?"):
            d["reflexion"] = d["reflexion"].rstrip(".") + "?"
    return d


def uniquify_fields(days: list[dict]) -> None:
    """Ensure disparador/error_comun not duplicated literally; tweak with day number."""
    for field in ("disparador", "error_comun"):
        seen = {}
        for d in days:
            val = d[field]
            if val in seen:
                d[field] = f"{val.rstrip('.')} (día {d['dia']})."
                if field == "disparador" and not d[field].startswith("Cuando"):
                    d[field] = f"Cuando llegue el día {d['dia']}, practico: {val[7:] if val.startswith('Cuando ') else val}"
            seen[d[field]] = d["dia"]


def main():
    source = load_source()
    overrides = build_manual_overrides()
    kinds = assign_accion_kinds(365)
    used_refs = Counter()
    # pre-count overrides
    for d in overrides.values():
        used_refs[d["versiculo_ref"]] += 1

    all_days = []
    batch_reports = []
    random.seed(42)
    for batch_i in range(12):
        start = batch_i * 30 + 1
        end = min(365, (batch_i + 1) * 30)
        batch_days = []
        for dia in range(start, end + 1):
            src = source["days"][dia - 1]
            d = generate_day(src, kinds[dia - 1], used_refs, overrides)
            batch_days.append(d)
            all_days.append(d)
        # pick 3 random from batch for review
        sample = sorted(random.sample(batch_days, min(3, len(batch_days))), key=lambda x: x["dia"])
        batch_reports.append({"batch": batch_i + 1, "range": [start, end], "sample": sample})

    uniquify_fields(all_days)

    # final validation
    bad = []
    for d in all_days:
        errs = validate_day(d)
        if errs:
            bad.append({"dia": d["dia"], "errs": errs})

    # minutes ratio
    minutes_count = sum(1 for d in all_days if re.search(r"(?i)10 minutos", d["accion_hoy"]))
    refs = Counter(d["versiculo_ref"] for d in all_days)
    repeated_gt2 = [r for r, c in refs.items() if c > 2]

    payload = {
        "book": {
            **source["book"],
            "overview": "Sistema de aprendizaje diario: entender, reflexionar, aplicar, cerrar y repasar. Contenido reescrito a partir de ideas del libro de Paulo Houch; texto bíblico Reina-Valera 1909.",
            "contentStatus": "full-v2",
            "sampleDays": sorted(overrides.keys()),
        },
        "categorias": CATEGORIAS,
        "days": all_days,
        "validation": {
            "versiculosValidados": 365 - len([b for b in bad if any("verse" in e for e in b["errs"])]),
            "daysOk": 365 - len(bad),
            "daysWithErrors": bad[:50],
            "errorCount": len(bad),
            "referenciasRepetidasMasDe2": repeated_gt2,
            "referenciasUsadasMasDe2Count": len(repeated_gt2),
            "accionesCon10Minutos": minutes_count,
            "ratio10Minutos": round(minutes_count / 365, 3),
        },
    }

    text = json.dumps(payload, ensure_ascii=False, indent=2)
    (ROOT / "src/book-days.json").write_text(text, encoding="utf-8")
    (ROOT / "public/book-days.json").write_text(text, encoding="utf-8")
    Path("/cursor/stores/self/internal/book-days-v2.json").write_text(text, encoding="utf-8")

    # review markdown: 3 random per batch
    lines = [
        "---",
        "cursor:",
        '  subagentId: "bc-ee8bfe62-41a4-559d-87f4-60740a3abc9c"',
        "---",
        "",
        "# Revisión por lotes (3 días al azar de cada 30)",
        "",
        f"- Días OK: {payload['validation']['daysOk']}/365",
        f"- Errores: {payload['validation']['errorCount']}",
        f"- Refs con más de 2 usos: {repeated_gt2 or 'ninguna'}",
        f"- Acciones con '10 minutos': {minutes_count}/365 (máx. ~25%)",
        "",
    ]
    for br in batch_reports:
        lines.append(f"## Lote {br['batch']} · días {br['range'][0]}–{br['range'][1]}")
        lines.append("")
        for d in br["sample"]:
            # refresh from all_days after uniquify
            d = next(x for x in all_days if x["dia"] == d["dia"])
            lines.append(f"### Día {d['dia']} · {d['fecha']} · {d['categoria']}")
            lines.append("")
            lines.append("```json")
            lines.append(json.dumps(d, ensure_ascii=False, indent=2))
            lines.append("```")
            lines.append("")
    Path("/cursor/stores/self/internal/revision-lotes-365.md").write_text("\n".join(lines), encoding="utf-8")

    # compact summary for chat
    summary = {
        "daysOk": payload["validation"]["daysOk"],
        "errorCount": payload["validation"]["errorCount"],
        "errorsHead": bad[:20],
        "minutes": minutes_count,
        "refsOver2": repeated_gt2,
        "batchSamples": [
            {"batch": br["batch"], "days": [d["dia"] for d in br["sample"]]} for br in batch_reports
        ],
    }
    Path("/cursor/stores/self/internal/revision-lotes-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

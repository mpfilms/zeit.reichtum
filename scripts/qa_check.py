#!/usr/bin/env python3
"""Deterministische Qualitätsprüfung für @zeit.reichtum-Posts (Hilfsskript für Agent 10).

  qa_check.py output/T05-R1.md [--final] [--checklist] [--log] [--history PFAD] [--slug NAME] [--names PFAD]
  qa_check.py output/woche-2026-KW47.md --week [--log]   Wochen-Prompts (18 Fotos) prüfen

--final      verlangt zusätzlich den Abschnitt "Agent 10" (fertige Checkliste)
--checklist  gibt die Checkliste (✅/⚠️/❌) als Markdown aus
--log        schreibt bei bestandener Prüfung Motiv, Audio und Variablen in die Historie
Exit-Code 1, sobald mindestens ein FAIL vorliegt. WARN = von Menschen/Agent 10 zu beurteilen.
"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Kennzeichnung vorne (muss sofort sichtbar sein), Folge-Satz als Abschluss am Ende (Pamina, 2026-11-19)
HEADER = "Werbung 🤍"
FOOTER = "Folge mir, wenn du dir als Mama etwas Eigenes aufbauen möchtest."


def load_footers():
    """Erlaubte Folge-Sätze aus data/wording.md (Pamina, 2026-11-24: Folge-Satz variieren)."""
    p = ROOT / "data" / "wording.md"
    out = []
    if p.exists():
        for l in p.read_text(encoding="utf-8").splitlines():
            if l.startswith("- Folge mir"):
                out.append(l[2:].strip())
    return out or [FOOTER]


FOOTERS = load_footers()
IMG_FORMULA = (
    "Slightly underexposed by 10-15%, subtle dark cinematic color grading, muted and dimmed natural "
    "lighting, soft natural vignette, optimized for white text overlay. The earthy tones remain warm "
    "but slightly deepened for a premium look."
)
VID_FORMULA = (
    "Subtle 15% dark color grading, slightly dimmed lighting for clear text overlay, cinematic low-key "
    "warmth, maintaining high contrast for white text. Static camera, seamless loop."
)
PARAMS = "--ar 9:16 --style raw --v 6.1"
# Die wiederkehrende Frau („die Frau“): immer dieselbe, immer von hinten. Wörtlich in Foto-/Video-Prompts.
# Seit 2026-12-05 nach Paminas Referenzfotos (warme hellere Strähnen, Mittelscheitel, ohne Brille); ältere Fassungen
# (FIGURE_OLD) gilt nur noch für bereits erstellte Posts und erzeugt eine Warnung.
FIGURE = (
    "the same woman, seen only from behind: fair skin, shoulder-length straight medium-brown hair with warm "
    "light-brown highlights and a center part, slim build of average height, no glasses; her face is never visible, "
    "no profile, she is turned away from the camera"
)
# Ältere Fassungen (nur Warnung): bis 04.12.2026 ohne Strähnen, 05.12.2026 kurz mit runder Brille
FIGURE_OLD = (
    "the same woman, seen only from behind: fair skin, shoulder-length straight medium-brown hair, "
    "slim build of average height; her face is never visible, "
    "no profile, she is turned away from the camera",
    "the same woman, seen only from behind: fair skin, shoulder-length straight medium-brown hair with warm "
    "light-brown highlights and a center part, slim build of average height, thin round glasses with light "
    "rose-tortoiseshell frames (only the temple arms visible from behind); her face is never visible, "
    "no profile, she is turned away from the camera",
)
FIGURE_ALT = FIGURE_OLD[0]


def strip_figures(low):
    for f in (FIGURE,) + FIGURE_OLD:
        low = low.replace(f.lower(), "")
    return low
NO_TEXT = "no text, no logos"
ORDER = ["1", "2&3", "4", "5", "6", "7", "8", "9", "10", "11"]
VAR_NAMES = ["Licht/Tageszeit", "Requisit", "Stoff-Farbe", "Kamera/Bewegung"]
VAR_KEYS = ["licht", "requisit", "stoff", "kamera"]
ABBREV = ["z. B.", "z.B.", "d. h.", "u. a.", "ggf.", "bzw.", "ca.", "usw.", "etc.", "vs."]


# ---------- Helfer ----------
def strip_comments(t):
    return re.sub(r"<!--.*?-->", "", t, flags=re.S)


NAMES_FILE = ROOT / "data" / "private" / "forbidden-names.txt"  # privat, nicht im Repo


def name_in(name, low):
    """Name als ganzes Wort (sonst trifft „ABS“ auch „Absender“)."""
    return re.search(r"(?<!\w)" + re.escape(name.lower()) + r"(?!\w)", low) is not None


def lines_of(path):
    if not path.exists():
        return []
    return [l.strip() for l in path.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.lstrip().startswith("#")]


def split_sections(text):
    ms = list(re.finditer(r"(?m)^## Agent ([0-9][0-9 &]*?) ·[^\n]*$", text))
    secs, order = {}, []
    for i, m in enumerate(ms):
        key = m.group(1).replace(" ", "")
        end = ms[i + 1].start() if i + 1 < len(ms) else len(text)
        secs[key] = re.sub(r"(?m)^---\s*$", "", text[m.end():end])
        order.append(key)
    return secs, order


def field(body, name):
    m = re.search(r"\*\*" + re.escape(name) + r":\*\*[ \t]*(.+)", body or "")
    return m.group(1).strip() if m else None


def sentences(t):
    t = re.sub(r"\s+", " ", t.strip())
    for a in ABBREV:
        t = t.replace(a, a.replace(".", "").replace(" ", ""))
    t = re.sub(r"[„“”\"*_]", "", t)
    return [p for p in re.split(r"(?<=[.!?…])\s+", t) if re.search(r"\w", p)]


def norm(s):
    return re.sub(r"\W+", " ", s.lower()).strip()


class Report:
    def __init__(self):
        self.groups = []

    def group(self, label):
        g = {"label": label, "items": []}
        self.groups.append(g)
        return g

    @staticmethod
    def fail(g, msg):
        g["items"].append(("FAIL", msg))

    @staticmethod
    def warn(g, msg):
        g["items"].append(("WARN", msg))

    def status(self, g):
        lv = {i[0] for i in g["items"]}
        return "❌" if "FAIL" in lv else "⚠️" if "WARN" in lv else "✅"

    @property
    def n_fail(self):
        return sum(1 for g in self.groups for i in g["items"] if i[0] == "FAIL")

    @property
    def n_warn(self):
        return sum(1 for g in self.groups for i in g["items"] if i[0] == "WARN")


def read_history(path):
    out = []
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return out


def parse_vars(sec6):
    found = dict(re.findall(
        r"(?m)^\s*\d\.\s*\*\*(Licht/Tageszeit|Requisit|Stoff-Farbe|Kamera/Bewegung):\*\*[ \t]*(.+?)[ \t]*$",
        sec6 or ""))
    return found


FIRE_RE = re.compile(r"\b(fire|firelight|fireplace|flames?|embers?|burning|burns|crackling|candles?|candlelight|tealights?)\b", re.I)
FIRE_SOURCE_RE = re.compile(r"\b(candles?|tealights?|lantern|fireplace|wood[- ]burning stove|stove)\b", re.I)
FIRE_GUARD = "nothing else is burning"


def check_fire(R, g, p, label="", strict=True):
    """Feuer/Flammen nur aus einer sichtbaren, benannten Quelle (Kerze im Halter, Kamin mit Glastür).
    Grund (19.11.2026, T04-R1): „firelight flickers on the wall“ ohne sichtbaren Kamin → das Video zeigte Flammen hinter dem Sofa."""
    low = p.lower().replace(IMG_FORMULA.lower(), "").replace(VID_FORMULA.lower(), "")
    if not FIRE_RE.search(low):
        return
    # Schon erzeugte Pool-Medien (Prompt wörtlich übernommen): nur Warnung, das Video/Foto ist gesichtet
    if not strict:
        base = R
        R = type("W", (), {"fail": lambda self, g_, m: base.warn(g_, m + " (Pool-Medium: Bild/Video ansehen)")})()
    if re.search(r"\bfirelight\b|\bglow of (the )?fire\b|\bfire glow\b", low):
        R.fail(g, f"{label}'firelight'/Feuerschein ohne Quelle ist verboten: Lichtquelle sichtbar benennen (z. B. candle in a holder)")
    if not FIRE_SOURCE_RE.search(low):
        R.fail(g, f"{label}Feuer/Flamme erwähnt, aber keine sichtbare Quelle (candle, tealight, lantern, fireplace) benannt")
    if "fireplace" in low or "stove" in low:
        if not re.search(r"glass door|behind glass|enclosed", low):
            R.fail(g, f"{label}Kamin nur geschlossen mit Glastür ('behind a glass door'), klar sichtbar im Bild")
    if FIRE_GUARD not in low:
        R.fail(g, f"{label}Bei Kerzen/Feuer fehlt der Schutzsatz '...{FIRE_GUARD}...' (z. B. 'The flame stays only inside the candle, nothing else is burning.')")


HANG_RE = re.compile(r"\b(hangs?|hanging|hung|suspended|dangl\w*|swings?)\b", re.I)
HANG_ANCHOR_RE = re.compile(r"\b(beams?|crossbeam|(a-|swing )frame|frames?|ceiling|hooks?|rods?|rails?|racks?|"
                            r"branch\w*|tree|nails?|pegs?|hangers?|bars?|clothesline|line|clips?|stand|over|draped|"
                            r"mounted)\b", re.I)


def check_hanging(R, g, p, label=""):
    """Lernregel 20.11.2026: Was hängt, braucht eine sichtbare Aufhängung (KW48-F13: Schaukel ohne Gerüst)."""
    for sent in re.split(r"(?<=[.!?])\s+", p):
        if HANG_RE.search(sent) and not HANG_ANCHOR_RE.search(sent):
            R.warn(g, f"{label}Hängt etwas ohne sichtbare Aufhängung? „{sent.strip()[:80]}“ – Gerüst, Haken, Stange oder Decke nennen")


def check_image_prompt(R, g, p, label="", strict=False, fire_strict=True):
    p = p.strip()
    check_figure_and_text(R, g, p, label, strict)
    check_fire(R, g, p, label, fire_strict)
    check_hanging(R, g, p, label)
    if p.count(IMG_FORMULA) != 1:
        R.fail(g, f"{label}Bild-Formel nicht (genau einmal) wörtlich im Midjourney-Prompt")
    else:
        tail = p.split(IMG_FORMULA, 1)[1].strip()
        if tail != PARAMS:
            R.fail(g, f"{label}Nach der Bild-Formel müssen direkt die Parameter '{PARAMS}' folgen (gefunden: {tail!r})")
    bad = people_words(p)
    if bad:
        R.fail(g, f"{label}Midjourney-Prompt erwähnt Menschen/Körperteile: {bad}")
    if "negative space" not in p.lower():
        R.fail(g, f"{label}Midjourney-Prompt verlangt keinen 'negative space' für den Text")


def check_video_prompt(R, g, b, label="", strict=False, fire_strict=True):
    check_figure_and_text(R, g, b, label, strict)
    check_fire(R, g, b, label, fire_strict)
    check_hanging(R, g, b, label)
    if not b.strip().endswith(VID_FORMULA):
        R.fail(g, f"{label}Motion-Prompt endet nicht wörtlich mit der Video-Formel")
    if re.search(r"camera (move|pan|zoom|dolly|tilt)", b.lower()):
        R.fail(g, f"{label}Motion-Prompt bewegt die Kamera (Kamera muss statisch bleiben)")


def people_words(p):
    """Verbotene Menschen-Wörter. Mit der wörtlichen FIGURE-Beschreibung sind „woman“, „her hands“ erlaubt,
    Gesichter, ganze Kinder und weitere Personen nie. Seit 07.12.2026 erlaubt: Kinderhände, -beine, -füsse
    (z. B. „a child's small hands“), dann muss „no faces“ im Prompt stehen."""
    low = p.lower()
    figure = any(f.lower() in low for f in (FIGURE,) + FIGURE_OLD)
    pre = strip_figures(low)
    pre = re.sub(r"\b(no|without|zero)\s+(other\s+)?(people|persons?|humans?|figures?|hands?|faces?|body\s+parts?)\b",
                 "", pre)
    pre = re.sub(r"\bface[\s-](up|down)\b", "", pre)  # „lies face up“ = aufgeschlagen, kein Gesicht
    # Seit 07.12.2026 (Pamina): Kinderhände, -beine und -füsse dürfen ins Bild, nie ein Kindergesicht.
    kid = (r"(?:a |the |two |small |little |young |tiny )*(?:child|children|kid|kids|toddler)(?:'s|s'|’s)?\s+"
           r"(?:small |little |tiny |bare )*(?:hands?|fingers?|legs?|feet|foot|arms?|socks?)\b"
           r"|(?:small |little |tiny )*(?:hands?|fingers?|legs?|feet|foot)\s+of\s+(?:a |two )?(?:small |little |young )*(?:child|children|kid|toddler)\b")
    kid_parts = re.search(kid, pre)
    pre = re.sub(kid, "", pre)
    # Hände/Arme der Frau ohne ganze Figur (nur Hände mit Ärmel, „an adult's hands“) sind erlaubt
    adult_parts = re.search(r"\badult(?:'s|’s)?\s+(?:hands?|arms?|fingers?)\b", pre)
    pre = re.sub(r"\b(?:an |the |two )?adult(?:'s|’s)?\s+(?:hands?|arms?|fingers?)\b", "", pre)
    pre = re.sub(r"\b(?:never|not|no)\s+(?:the |a )?whole child\b", "", pre)
    # Kinder-Gegenstände (keine Körperteile): „small child's mittens“, „children's sweaters“
    pre = re.sub(r"\b(?:child|children|kid|kids)(?:'s|s'|’s)?\s+(?:small |little |wool |knitted )*(?:mittens?|gloves?|boots?|shoes?|socks?|shirts?|sweaters?|jackets?|toys?|bags?|scarf|scarves|hats?|books?|cups?|bed|beds|bedroom|room)\b", "", pre)
    kid_no_face = re.search(r"no (?:visible )?(?:child'?s? )?faces?|faces? (?:is |are )?never visible|no child'?s? face", low)
    pre = pre.replace(IMG_FORMULA.lower(), "").replace(VID_FORMULA.lower(), "")
    words = r"people|person|woman|women|man|men|child|children|girl|boy|baby|mother|mom|face|faces|hands?|profile"
    bad = set(re.findall(rf"\b({words})\b", pre))
    if figure:
        bad -= {"woman", "hand", "hands"}
    if kid_parts or adult_parts:  # „only hands and sleeves are visible“ ist dann ein Schutzsatz
        bad -= {"hand", "hands"}
    if kid_parts and not kid_no_face:
        bad.add("Kinderhände/-füsse ohne „no faces“")
    return sorted(bad)


def check_figure_and_text(R, g, p, label, strict):
    low = p.lower()
    has_new, has_old = FIGURE.lower() in low, any(f.lower() in low for f in FIGURE_OLD)
    if re.search(r"\bwoman\b", strip_figures(low)) and not (has_new or has_old):
        R.fail(g, f"{label}Frau im Prompt ohne die wörtliche Beschreibung (immer dieselbe Frau, von hinten, Kleidung frei)")
    elif has_old and not has_new:
        R.warn(g, f"{label}alte Frau-Beschreibung – seit 05.12.2026 gilt die neue (Strähnen, Mittelscheitel, ohne Brille)")
    if NO_TEXT not in low:
        (R.fail if strict else R.warn)(g, f"{label}'{NO_TEXT}' fehlt im Prompt")


# Video-IDs im Pool: alte Wochen-Videos, Monats-Videos, eigene Videos
VIDEO_ID = r"(-T\d\d-R[12]|^\d{4}-\d\d-V\d\d|^eigen-v\d+)$"

# ---------- Wochen-Datei (Medien-Pool) ----------
WEEK_HEAD = re.compile(r"(?m)^### +(\S+) · (Foto|Video) · Tag (\d+)(?: · (.*))?$")


def parse_week(text):
    """→ (kw, items); item = dict(id, art, tag, slots, vars, ort, motiv, datei, prompt)."""
    text = strip_comments(text)
    m = re.search(r"(?m)^# Wochen-Medien (\d{4}-KW\d\d)", text)
    kw = m.group(1) if m else None
    heads = list(WEEK_HEAD.finditer(text))
    items = []
    for i, h in enumerate(heads):
        body = text[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        body = body.split("\n## ", 1)[0]
        codes = re.findall(r"```[^\n]*\n(.*?)```", body, re.S)
        items.append({
            "id": h.group(1), "art": h.group(2).lower(), "tag": int(h.group(3)),
            "slots": [s.strip() for s in (h.group(4) or "").split("+") if s.strip()],
            "vars": parse_vars(body), "ort": field(body, "Ort/Szene"), "motiv": field(body, "Motiv"),
            "datei": (field(body, "Dateiname") or "").strip().strip("`"),
            "prompt": codes[0].strip() if len(codes) == 1 else None, "n_codes": len(codes),
        })
    return kw, items


def run_week_checks(text, args):
    R = Report()
    kw, items = parse_week(text)
    g = R.group("Wochen-Datei vollständig (KW, alle Fotos und Videos der Zuteilung)")
    if not kw:
        R.fail(g, "Titelzeile '# Wochen-Medien 2026-KWxx …' fehlt")
    alloc = ROOT / "medien" / (kw or "-") / "woche.json"
    if alloc.exists():
        w = json.loads(alloc.read_text(encoding="utf-8"))
        want = [f["id"] for f in w["fotos"]] + [v["id"] for v in w["videos"]]
        have = [it["id"] for it in items]
        for i in want:
            if i not in have:
                R.fail(g, f"{i} fehlt")
        for i in have:
            if i not in want:
                R.fail(g, f"{i} gehört nicht zur Zuteilung von {kw}")
    else:
        R.warn(g, f"Keine Zuteilung medien/{kw}/woche.json gefunden (media.py init)")
    if len({it["id"] for it in items}) != len(items):
        R.fail(g, "Doppelte IDs")

    g = R.group("Je Foto/Video: Variablen, Ort, Dateiname und genau ein Prompt mit wörtlicher Formel")
    for it in items:
        lab = f"{it['id']}: "
        miss = [n for n in VAR_NAMES if n not in it["vars"]]
        if miss:
            R.fail(g, f"{lab}Variablen fehlen: {miss}")
        if not it["ort"]:
            R.fail(g, f"{lab}'- **Ort/Szene:**' fehlt")
        if it["n_codes"] != 1:
            R.fail(g, f"{lab}genau ein Prompt-Codeblock erwartet (gefunden: {it['n_codes']})")
            continue
        if it["art"] == "foto":
            if not re.fullmatch(re.escape(it["id"]) + r"_[a-z0-9-]+", it["datei"]):
                R.fail(g, f"{lab}Dateiname muss '{it['id']}_ort-licht-farbe' sein (gefunden: {it['datei']!r})")
            check_image_prompt(R, g, it["prompt"], lab, strict=True)
            if not re.search(r"1080\s*[x×]\s*1920|high resolution", it["prompt"], re.I):
                R.warn(g, f"{lab}keine Auflösung im Foto-Prompt (z. B. 'high resolution, 1080x1920 or larger')")
        else:
            slot = it["id"].rsplit("-", 2)
            if it["datei"] != f"{slot[-2]}-{slot[-1]}":
                R.fail(g, f"{lab}Dateiname muss der Slot sein ({slot[-2]}-{slot[-1]}), gefunden: {it['datei']!r}")
            if "--ar" in it["prompt"]:
                R.fail(g, f"{lab}Video-Prompt enthält Midjourney-Parameter")
            check_video_prompt(R, g, it["prompt"], lab, strict=True)
            if people_words(it["prompt"]):
                R.fail(g, f"{lab}Video-Prompt erwähnt Menschen/Körperteile: {people_words(it['prompt'])}")
            if len(it["prompt"].split()) < len(VID_FORMULA.split()) + 25:
                R.warn(g, f"{lab}Video-Prompt beschreibt die Szene kaum (Text-to-Video braucht Ort, Licht, Requisit, Bewegung)")

    g = R.group("Abwechslung: Karussell-Fotos klar verschieden, keine Wiederholung in der Woche und zur Historie")
    fotos = [it for it in items if it["art"] == "foto"]
    by_day = {}
    for it in fotos:
        by_day.setdefault(it["tag"], []).append(it)
    import itertools
    for day, group in by_day.items():  # alle Fotos eines Tags (2 Stories, an Karussell-Tagen + 2 Karussell) verschieden
        for a, b in itertools.combinations(group, 2):
            for what, x, y in (("Ort/Szene", a["ort"], b["ort"]),
                               ("Stoff-Farbe", a["vars"].get("Stoff-Farbe"), b["vars"].get("Stoff-Farbe")),
                               ("Requisit", a["vars"].get("Requisit"), b["vars"].get("Requisit"))):
                if x and y and norm(x) == norm(y):
                    R.fail(g, f"Tag {day}: {a['id']} und {b['id']} haben dieselbe {what} ({x!r})")
    seen = {}
    for it in items:
        for key, name in zip(VAR_KEYS[:3], VAR_NAMES[:3]):
            v = it["vars"].get(name)
            if v:
                k = (name, norm(v))
                if k in seen:
                    R.fail(g, f"{name} doppelt in der Woche: {seen[k]} und {it['id']} ({v!r})")
                seen.setdefault(k, it["id"])
    orte = {}
    for it in fotos:
        if it["ort"]:
            orte.setdefault(norm(it["ort"]), []).append(it["id"])
    for o, ids in orte.items():
        if len(ids) > 1:
            R.warn(g, f"Gleicher Ort bei {', '.join(ids)} – lieber verschiedene Orte")
    ids = {it["id"] for it in items}
    for rec in read_history(Path(args.history)):
        if rec.get("slug") in ids:
            continue
        for it in items:
            for key, name in zip(VAR_KEYS[:3], VAR_NAMES[:3]):
                v = it["vars"].get(name)
                if v and rec.get(key) and norm(rec[key]) == norm(v):
                    R.fail(g, f"{it['id']}: {name} wiederholt {rec.get('slug')} ({v!r})")
    return R, kw, items


# ---------- Monats-Videos (output/videos-<YYYY-MM>.md) ----------
# Lernregel 2026-11-21: Gemini haengt im selben Chat sonst das neue Video an das alte an.
VID_STANDALONE = (
    "Create one new, standalone 8-second video clip from scratch. This is not a continuation "
    "or extension of any earlier video in this chat; do not reuse any earlier clip, scene, room or background."
)
DOOR_RE = re.compile(r"\b(door|doorway|hallway|corridor)s?\b", re.I)
MONTH_HEAD = re.compile(r"(?m)^### +(\S+) · Video · Fokus ([A-DS])\s*$")


def parse_month(text):
    text = strip_comments(text)
    m = re.search(r"(?m)^# Monats-Videos (\d{4}-\d\d)", text)
    tm = re.search(r"(?m)^# Monats-Videos \d{4}-\d\d · Teil (\d+)", text)
    parse_month.teil = int(tm.group(1)) if tm else 1
    heads = list(MONTH_HEAD.finditer(text))
    items = []
    for i, h in enumerate(heads):
        body = text[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        body = body.split("\n## ", 1)[0]
        codes = re.findall(r"```[^\n]*\n(.*?)```", body, re.S)
        items.append({
            "id": h.group(1), "art": "video", "fokus": h.group(2), "vars": parse_vars(body),
            "ort": field(body, "Ort/Szene"), "motiv": field(body, "Motiv"),
            "hintergrund": field(body, "Hintergrund"),
            "datei": (field(body, "Dateiname") or "").strip().strip("`"),
            "prompt": codes[0].strip() if len(codes) == 1 else None, "n_codes": len(codes),
        })
    return (m.group(1) if m else None), items


def run_month_checks(text, args):
    R = Report()
    mon, items = parse_month(text)
    g = R.group("Monats-Datei vollständig (Monat, alle Video-IDs der Zuteilung bzw. des Teils)")
    if not mon:
        R.fail(g, "Titelzeile '# Monats-Videos 2026-12' fehlt")
    alloc = ROOT / "medien" / "videos" / (mon or "-") / "monat.json"
    if alloc.exists():
        teil = getattr(parse_month, "teil", 1)  # „# Monats-Videos 2026-12 · Teil 2“ prüft nur die Nachlieferung
        want = {v["id"]: v["fokus"] for v in json.loads(alloc.read_text(encoding="utf-8"))["videos"]
                if v.get("teil", 1) == teil}
        have = {it["id"]: it["fokus"] for it in items}
        for i, fk in want.items():
            if i not in have:
                R.fail(g, f"{i} fehlt")
            elif have[i] != fk:
                R.warn(g, f"{i}: Fokus {have[i]}, Zuteilung sagt {fk}")
        for i in have:
            if i not in want:
                R.fail(g, f"{i} gehört nicht zur Zuteilung von {mon}")
    else:
        R.warn(g, f"Keine Zuteilung medien/videos/{mon}/monat.json gefunden (media.py monat-init)")
    if len({it["id"] for it in items}) != len(items):
        R.fail(g, "Doppelte IDs")

    g = R.group("Je Video: Variablen, Ort, Dateiname = ID, genau ein Text-to-Video-Prompt mit wörtlicher Formel")
    for it in items:
        lab = f"{it['id']}: "
        miss = [n for n in VAR_NAMES if n not in it["vars"]]
        if miss:
            R.fail(g, f"{lab}Variablen fehlen: {miss}")
        if not it["ort"]:
            R.fail(g, f"{lab}'- **Ort/Szene:**' fehlt")
        if not it["hintergrund"]:
            R.fail(g, f"{lab}'- **Hintergrund:**' fehlt (jedes Video braucht einen eigenen Hintergrund)")
        if it["datei"] != it["id"]:
            R.fail(g, f"{lab}Dateiname muss die ID sein ({it['id']}), gefunden: {it['datei']!r}")
        if it["n_codes"] != 1:
            R.fail(g, f"{lab}genau ein Prompt-Codeblock erwartet (gefunden: {it['n_codes']})")
            continue
        if "--ar" in it["prompt"]:
            R.fail(g, f"{lab}Video-Prompt enthält Midjourney-Parameter")
        check_video_prompt(R, g, it["prompt"], lab, strict=True)
        if not it["prompt"].startswith(VID_STANDALONE):
            R.fail(g, f"{lab}Prompt muss wörtlich mit dem Einzelvideo-Satz beginnen ({VID_STANDALONE[:40]}…)")
        if "In the background:" not in it["prompt"]:
            R.fail(g, f"{lab}Satz 'In the background: …' fehlt im Prompt")
        if not re.search(r"1080\s*[x×]\s*1920", it["prompt"]):
            R.fail(g, f"{lab}Auflösung fehlt – Video-Prompt muss '1080x1920' (Full HD, 9:16) nennen")
        if people_words(it["prompt"]):
            R.fail(g, f"{lab}Video-Prompt erwähnt Menschen/Körperteile: {people_words(it['prompt'])}")
        if len(it["prompt"].split()) < len(VID_FORMULA.split()) + 25:
            R.warn(g, f"{lab}Video-Prompt beschreibt die Szene kaum (Ort, Licht, Requisit, Bewegung, Geräusche)")

    g = R.group("Abwechslung: Orte höchstens 2× im Monat, Variablen möglichst nicht doppelt")
    orte = {}
    for it in items:
        if it["ort"]:
            orte.setdefault(norm(it["ort"]), []).append(it["id"])
    for o, ids in orte.items():
        if len(ids) > 2:
            R.fail(g, f"Ort {o!r} {len(ids)}× ({', '.join(ids)}) – höchstens 2× pro Monat")
    hg = {}
    for it in items:
        if it.get("hintergrund"):
            hg.setdefault(norm(it["hintergrund"]), []).append(it["id"])
    for h, ids in hg.items():
        if len(ids) > 1:
            R.fail(g, f"Hintergrund doppelt ({', '.join(ids)}): {h!r}")
    doors = [it["id"] for it in items if it["prompt"] and DOOR_RE.search(re.sub(
        r"\bno\s+(?:\w+\s+)?doors?(?:\s+in view)?\b|\bno door\b", "", it["prompt"].replace(VID_STANDALONE, ""), flags=re.I))]
    if len(doors) > 1:
        R.fail(g, f"Tür/Flur in {len(doors)} Videos ({', '.join(doors)}) – höchstens 1× pro Monat")
    seen = {}
    for it in items:
        for name in VAR_NAMES[:3]:
            v = it["vars"].get(name)
            if v:
                k = (name, norm(v))
                if k in seen:
                    R.warn(g, f"{name} doppelt: {seen[k]} und {it['id']} ({v!r})")
                seen.setdefault(k, it["id"])
    return R, mon, items


def log_week(path, items):
    ids = {it["id"] for it in items}
    old = [r for r in read_history(path) if r.get("slug") not in ids]
    today = datetime.date.today().isoformat()
    for it in items:
        rec = {"date": today, "slug": it["id"], "art": it["art"], "motiv": it["motiv"], "ort": it["ort"]}
        rec.update({k: it["vars"].get(n) for k, n in zip(VAR_KEYS, VAR_NAMES)})
        old.append(rec)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in old), encoding="utf-8")


# ---------- Prüfungen ----------
DANGLING_END = {"ein", "eine", "einen", "einem", "einer", "des", "und", "oder", "aber", "dass", "weil", "wenn",
                "dein", "deine", "deinen", "deinem", "deiner", "mein", "meine", "meinen", "meinem", "meiner",
                "unser", "unsere", "euer", "eure"}
POSS_ADV = re.compile(r"\b((?:dein|mein|unser|euer|eur)(?:e|en|em|er|es)?)\s+"
                      r"(heute|gestern|morgen|jetzt|schon|noch|immer|dann|damals)\b", re.I)


def language_lint(text):
    """Deterministische Grobprüfung deutscher Texte. Meldet nur eindeutige Fehler."""
    out = []
    plain = re.sub(r"(?m)^\s*(#+|>)\s*", "", text)
    plain = re.sub(r"(==|\*\*|__|\*|`)", "", plain)
    plain = re.sub(r"https?://\S+|@\w[\w.]*|\w+\.\w{2,4}/\S*", " ", plain)
    flat = re.sub(r"\s+", " ", plain)
    for m in list(re.finditer(r"\b([A-Za-zÄÖÜäöüß]{2,})\s+\1\b", flat, re.I))[:5]:
        if m.group(1).lower() not in ("sehr", "bye", "ha", "haha"):
            out.append(f"Doppeltes Wort: „{m.group(0)}“")
    for m in list(POSS_ADV.finditer(flat))[:5]:
        out.append(f"Besitzwort ohne Nomen: „{m.group(0)}“ – Nomen ergänzen (z. B. „deine Zeit heute“)")
    for m in list(re.finditer(r"\S*[a-zäöüß]{3,}[.!?][A-ZÄÖÜ][a-zäöüß]\S*", flat))[:5]:
        out.append(f"Leerzeichen nach Satzzeichen fehlt: „{m.group(0)}“")
    for m in list(re.finditer(r"\S*[A-Za-zÄÖÜäöüß],[A-Za-zÄÖÜäöüß]\S*", flat))[:5]:
        out.append(f"Leerzeichen nach Komma fehlt: „{m.group(0)}“")
    for m in list(re.finditer(r"\w [,.;:!?](?!\.)(?=\s|$)", flat))[:5]:
        out.append(f"Leerzeichen vor Satzzeichen: „{m.group(0)}“")
    for line in plain.splitlines():
        line = line.strip().strip("„“\"”_ ")
        if not line:
            continue
        for sent in re.split(r"(?<=[.!?:])\s+", line):
            words = re.findall(r"[A-Za-zÄÖÜäöüß]+", sent)
            if len(words) >= 2 and words[-1].lower() in DANGLING_END and sent.rstrip().endswith(("?", "!", ".")):
                last = words[-1]
                if last[0].isupper() or re.search(r"„" + last + r"[“\"]\W*$", sent.strip()):
                    continue  # „ohne Aber“ (Nomen) oder ein zitiertes Wort wie „aber“ ist kein Abbruch
                if words[-2].lower() in ("nicht", "ist", "sind", "auch") and last.lower().endswith(("einer", "eine", "eins")):
                    continue  # „Das ist ihr Weg, nicht meiner.“: alleinstehendes Besitzwort
                out.append(f"Satz bricht ab (endet auf „{words[-1]}“): „{sent.strip()}“")
    return out



UHRZEIT_RE = re.compile(r"\b(?:[01]?\d|2[0-3]):[0-5]\d\b(?:\s*Uhr)?|\b(?:[01]?\d|2[0-3])\s+Uhr\b")


def uhrzeiten(t):
    """Uhrzeiten im Post-Text (21:30, 21:30 Uhr, 21 Uhr); Kommentare vorher entfernen."""
    return list(dict.fromkeys(re.sub(r"\s*Uhr$", "", m.group(0)) for m in UHRZEIT_RE.finditer(t)))


def nachbar_posts(slug):
    """Post-Dateien der zwei Tage vor diesem Slot (D-Slots DMMDD-…, T-Slots Txx-…)."""
    import datetime as dt
    out = ROOT / "output"
    tage = []
    m = re.match(r"D(\d{2})(\d{2})-", slug)
    if m:
        try:
            d = dt.date(2024, int(m[1]), int(m[2]))  # Schaltjahr, nur Monat/Tag zählen
        except ValueError:
            return []
        tage = [f"D{(d - dt.timedelta(days=i)).strftime('%m%d')}" for i in (1, 2)]
    m = re.match(r"T(\d{2})-", slug)
    if m:
        tage = [f"T{int(m[1]) - i:02d}" for i in (1, 2) if int(m[1]) - i > 0]
    return sorted(p for t in tage for p in out.glob(f"{t}-*.md"))


def run_checks(text, args, slug):
    R = Report()
    secs, order = split_sections(text)
    clean = {k: strip_comments(v) for k, v in secs.items()}
    s1 = clean.get("1", "")
    fmt_raw = (field(s1, "Format") or "").lower()
    fmt = "story" if fmt_raw.startswith("story") else fmt_raw
    typ = (field(s1, "Typ") or "").strip()
    ausr = (field(s1, "Ausrichtung") or "").strip().lower()
    sunday = (field(s1, "Sunday Mode") or "").lower().startswith("ja")
    pitch = ausr == "pitch"
    # Highlight-Sequenz, die Pamina von Hand hochlädt (Slot -SH, seit 06.12.2026; auch -SP mit mehr als 3 Slides):
    # fester Text aus output/highlight-basis-2026-12.md, 2-6 Slides, Einstieg darf länger sein
    highlight = fmt == "story" and (slug.endswith("-SH") or (slug.endswith("-SP") and len(re.findall(r"\*\*Slide \d", text)) > 3))

    # 1 Aufbau
    g = R.group("Aufbau, Reihenfolge und Festlegungen (Format, Typ, Ausrichtung) korrekt")
    if fmt not in ("reel", "karussell", "story"):
        R.fail(g, f"Agent 1: 'Format' muss Reel, Karussell oder Story-Sequenz sein (gefunden: {fmt_raw!r})")
    if typ not in ("Leuchtturm", "Spiegel"):
        R.fail(g, f"Agent 1: 'Typ' muss Leuchtturm oder Spiegel sein (gefunden: {typ!r})")
    if ausr not in ("pitch", "nurture"):
        R.fail(g, f"Agent 1: 'Ausrichtung' muss Pitch oder Nurture sein (gefunden: {ausr!r})")
    required = ["1", "2&3", "4", "5", "6", "7", "8", "9"] + (["10"] if args.final else [])  # Agent 11 seit 20.11.2026 optional (Meta-Automation)
    for k in required:
        if k not in secs:
            R.fail(g, f"Abschnitt 'Agent {k}' fehlt")
    if not pitch and "11" in secs:
        R.fail(g, "Nurture-Post enthält Agent 11 (Manychat) – bei Nurture darf es keinen Flow geben")
    idx = [ORDER.index(k) for k in order if k in ORDER]
    if idx != sorted(idx) or len(set(order)) != len(order):
        R.fail(g, f"Reihenfolge/Duplikate falsch: {order} (erwartet 1, 2 & 3, 4 … 10, 11)")
    for k in order:
        if k not in ORDER:
            R.fail(g, f"Unbekannter Abschnitt 'Agent {k}'")
    for k in ("2&3", "4", "5", "6", "7", "8", "9", "11"):
        if k in secs and len(clean[k].strip()) < 20:
            R.fail(g, f"Abschnitt 'Agent {k}' ist praktisch leer")
    left = re.findall(r"<(?!!--)[A-Za-zÄÖÜäöü][^>\n]{2,}>", "\n".join(v for k, v in clean.items() if k != "10"))
    if left:
        R.fail(g, f"Unausgefüllte Platzhalter im Text: {left[:3]}")
    if re.search(r"RÜCKFRAGE:", "\n".join(v for k, v in clean.items() if k != "10")):
        R.fail(g, "Offene RÜCKFRAGE im Post – erst Pamina fragen")

    content = "\n".join(v for k, v in clean.items() if k != "10")
    low = content.lower()

    # 2 Blacklist
    g = R.group("Keine Blacklist-Wörter")
    for w in lines_of(ROOT / "data" / "blacklist.txt"):
        if w.lower() in low:
            ctx = low[max(0, low.index(w.lower()) - 25): low.index(w.lower()) + len(w) + 25].replace("\n", " ")
            R.fail(g, f"Blacklist-Wort '{w}' gefunden: …{ctx}…")
    if "magic words" in low:
        R.warn(g, "Der interne Begriff 'Magic Words' steht im Post-Text (gehört nicht in den Content)")

    # Alltagssprache statt Fachwort
    g = R.group("Alltagssprache: kein „stoisch/Stoiker/Stoizismus“ im Content")
    for m in list(re.finditer(r"\b\w*stoi(?:sch|ker|zismus)\w*", content, re.I))[:5]:
        R.fail(g, f"Fachwort {m.group(0)!r} – verständlich umschreiben (z. B. „gelassen“, „alte Weisheit“, „was Marc Aurel sich fragte“)")

    # Schweizer Schreibweise
    g = R.group("Schweizer Schreibweise: „ss“ statt „ß“")
    for m in list(re.finditer(r"\S*ß\S*", content))[:5]:
        R.fail(g, f"„ß“ gefunden: {m.group(0)!r} → {m.group(0).replace('ß', 'ss')!r}")

    # Uhrzeiten sparsam (Pamina, 16.12.2026): höchstens etwa jeder 5. Post, höchstens 1 pro Post,
    # nie an zwei Tagen hintereinander. Als WARN, damit ältere Posts nicht kippen.
    g = R.group("Uhrzeiten sparsam (höchstens 1 pro Post, nicht an aufeinanderfolgenden Tagen)")
    zeiten = uhrzeiten(clean.get("2&3", ""))
    if len(zeiten) > 1:
        R.warn(g, f"{len(zeiten)} Uhrzeiten im Text ({', '.join(zeiten[:4])}) – höchstens eine, lieber Gegenstand, Satz oder Moment")
    if zeiten:
        vorher = [p.stem for p in nachbar_posts(slug) if uhrzeiten(strip_comments(split_sections(p.read_text(encoding="utf-8"))[0].get("2&3", "")))]
        if vorher:
            R.warn(g, f"Uhrzeit {zeiten[0]!r}, aber am Vortag bzw. vor zwei Tagen hatte schon {', '.join(vorher)} eine – Einstieg ohne Uhrzeit wählen")

    # Sprach-Lint (ersetzt keine Wort-für-Wort-Prüfung durch Agent 10, fängt aber grobe Fehler sicher ab)
    g = R.group("Sprache: keine groben Satz-, Wort- oder Satzzeichenfehler im sichtbaren Text")
    visible = "\n".join(clean.get(k, "") for k in ("2&3", "7", "11"))
    for msg in language_lint(visible):
        R.fail(g, msg)

    # 3 Namen
    g = R.group("Kein Name des Erstellers, kein Kursname")
    names = lines_of(Path(args.names))
    if not names:
        R.warn(g, "data/private/forbidden-names.txt fehlt oder ist leer – Ersteller-/Kursname kann nicht geprüft werden")
    for n in names:
        if name_in(n, low):
            R.fail(g, f"Verbotener Name '{n}' im Post")
    if re.search(r"oft werde ich gefragt|viele fragen mich|immer wieder werde ich gefragt", visible.lower()):
        R.fail(g, "„Oft werde ich gefragt“ o. ä. – noch fragt niemand; ehrlichen Einstieg aus data/wording.md nehmen")

    # Caption
    s7 = clean.get("7", "")
    cm = re.search(r"\*\*Caption:\*\*\s*(.*)", s7, re.S)
    caption = cm.group(1).strip() if cm else ""
    cap_lines = [l.strip() for l in caption.splitlines() if l.strip()]

    g = R.group("Kennzeichnung „Werbung 🤍“ als erste Zeile, Folge-Satz als letzte Zeile")
    if not cm:
        R.fail(g, "Agent 7: Marker '**Caption:**' fehlt")
    elif not cap_lines or cap_lines[0] != HEADER:
        R.fail(g, f"Erste Caption-Zeile ist nicht exakt die Kennzeichnung {HEADER!r}: {cap_lines[:1]}")
    if cm and fmt != "story":
        if not cap_lines or cap_lines[-1] not in FOOTERS:
            R.fail(g, f"Letzte Caption-Zeile ist keiner der Folge-Sätze aus data/wording.md: {cap_lines[-1:]}")
        else:  # ab hier wird der Inhalt ohne den Schluss geprüft (CTA/Frage stehen davor)
            used = cap_lines[-1]
            cap_lines = cap_lines[:-1]
            caption = caption.rstrip()[: -len(used)].rstrip()
    if any(f in caption for f in FOOTERS):
        R.fail(g, "Folge-Satz steht mitten in der Caption (gehört nur ans Ende)")

    g = R.group("Kein Hashtag-Block, höchstens 2 Hashtags direkt im Satz")
    tags = re.findall(r"#\w+", caption)
    if len(tags) > 2:
        R.fail(g, f"{len(tags)} Hashtags (max. 2): {tags}")
    for l in cap_lines:
        toks = l.split()
        if toks and all(t.startswith("#") for t in toks):
            R.fail(g, f"Hashtag-Block/-Zeile: {l!r}")
    if cap_lines and re.search(r"#\w+\s*$", cap_lines[-1]):
        R.fail(g, "Caption endet mit einem Hashtag (Hashtags gehören mitten in den Satz)")

    # Hook & Struktur
    s23 = clean.get("2&3", "")
    g = R.group("Hook max. 2 Sätze, Struktur passt zum Format")
    hm = re.search(r"\*\*(?:Einblendung|Slide) 1[^*\n]*\*\*[ \t]*\n?(.+?)(?=\n\s*\n|\n\*\*|\Z)", s23, re.S)
    if not hm:
        R.fail(g, "Hook (Einblendung 1 / Slide 1) nicht gefunden")
    else:
        hook = hm.group(1)
        first = hook.lstrip().split("\n", 1)[0]
        if first.startswith("# "):  # Slide-Layout seit 12.12.2026: Überschrift = Hook, darunter je Satz eine Zeile
            hook = first[2:]
        n = len(sentences(hook))
        if n > 2 and highlight:
            R.warn(g, f"Highlight-Sequenz: Einstieg hat {n} Sätze (fester Text aus der Highlight-Basis)")
        elif n > 2:
            R.fail(g, f"Hook hat {n} Sätze (max. 2)")
    n_ein = len(re.findall(r"\*\*Einblendung \d", s23))
    n_sl = len(re.findall(r"\*\*Slide \d", s23))
    if fmt == "reel":
        if not 2 <= n_ein <= 3:
            R.fail(g, f"Reel braucht 2-3 Einblendungen (gefunden: {n_ein})")
        lm = list(re.finditer(r"\*\*Einblendung \d[^\n]*\n(.+?)(?=\n\s*\n|\Z)", s23, re.S))
        # Letzte Einblendung: Verweis auf die Caption ODER (Neustart 2026-12-02) eine leichte Reaktions-Einladung
        last = lm[-1].group(1).lower() if lm else ""
        if lm and "caption" not in last and not re.search(r"kommentar|schreib|schick|speicher|teil|\?", last):
            R.fail(g, "Letzte Einblendung verweist weder auf die Caption noch lädt sie zu einer Reaktion ein")
    elif fmt == "karussell":
        if not 4 <= n_sl <= 8:
            R.fail(g, f"Karussell braucht 4-8 Slides (gefunden: {n_sl})")
    elif fmt == "story":
        if highlight and not 2 <= n_sl <= 6:
            R.fail(g, f"Highlight-Sequenz braucht 2-6 Slides (gefunden: {n_sl})")
        elif not highlight and n_sl != 3:
            R.fail(g, f"Story-Sequenz braucht genau 3 Slides (gefunden: {n_sl})")

    # Lesbarkeit der Slides (Pamina, 12.12.2026): ein Gedanke pro Absatz, höchstens 4 Absätze,
    # Pflicht-/Nebensätze klein als **Hinweis:** (bzw. **Quelle:**). Als WARN, damit ältere Posts nicht kippen.
    if fmt in ("story", "karussell"):
        g = R.group("Lesbarkeit: ein Gedanke pro Absatz, höchstens 4 Absätze, Hinweise klein")
        for sm in re.finditer(r"(?ms)^\*\*Slide (\d+)[^\n]*\*\*[ \t]*\n?(.*?)(?=^\*\*[^*\n]+:\*\*\s*$|^\*\*Slide |^\*\*Link-Slide|^\*\*Sticker|^<!--|\Z)", s23):
            nr, body = sm.group(1), sm.group(2)
            zeilen = [l.strip() for l in body.splitlines() if l.strip() and not l.strip().startswith(("<!--", "(", "**Quelle:**", "**Hinweis:**", "**Zitat:**"))]
            for z in zeilen:
                if len(sentences(z.lstrip("#> "))) > 1:
                    R.warn(g, f"Slide {nr}: mehrere Sätze in einem Absatz – je Satz eine eigene Zeile: {z[:50]!r}")
                if re.search(r"einzelfall|kein (?:ergebnis)?versprechen", z, re.I):
                    R.warn(g, f"Slide {nr}: Hinweis „{z[:40]}“ als eigene Zeile **Hinweis:** setzen (wird klein dargestellt)")
            if len(zeilen) > 4:
                R.warn(g, f"Slide {nr}: {len(zeilen)} Absätze (höchstens ca. 4, sonst auf zwei Slides verteilen)")

    g = R.group("Zitat mit Quelle zugeordnet und als sinngemäss markiert" if typ == "Leuchtturm"
                else "Spiegel-Hook ohne Zitat, mit Trigger")
    if typ == "Leuchtturm":
        if not (field(s23, "Quelle") or field(s23, "Zitat")):
            R.fail(g, "Leuchtturm ohne Quellenangabe (**Quelle:** / **Zitat:**)")
        if "sinngemäss" not in s23.lower():
            R.fail(g, "Übersetzung nicht als 'sinngemäss' markiert")
    elif typ == "Spiegel":
        if field(s23, "Quelle"):
            R.warn(g, "Spiegel enthält eine Quellenzeile – im Spiegel keine bekannten Zitate")
        if not field(s23, "Trigger"):
            R.warn(g, "Spiegel ohne '**Trigger:**'-Zeile (Paradoxon/Validierung/Umdeutung)")

    # Pitch / Nurture
    kw = re.findall(r'[„"“]([A-ZÄÖÜ]{3,})[“"”]', caption)
    # Wortlaut darf variieren (Pamina, 2026-11-24): „Antworte mit …“, „Antworte auf diese Story mit …“, „Schreib mir … als Antwort“
    story_kw = re.findall(r"(?:[Aa]ntworte|[Ss]chreib mir)\b[^\n„\"“]{0,40}?(?:mit\s+)?[„\"“]([A-ZÄÖÜ]{3,})[“\"”]", s23)
    if pitch:
        g = R.group("Pitch korrekt: genau ein Keyword, CTA vorhanden, Manychat-Flow vorhanden")
        if fmt == "story":
            if len(story_kw) != 1:
                R.fail(g, f"Story-Pitch: Slide 3 braucht genau einen 'Antworte mit …'-CTA (gefunden: {story_kw})")
            elif story_kw[0] != "START":
                R.fail(g, f"Story-Pitch: Keyword ist '{story_kw[0]}' – Story-Antworten laufen über „START“ (Manychat, 2026-11-19)")
        else:
            if len(kw) != 1:
                R.fail(g, f"Pitch braucht genau ein Keyword in Anführungszeichen (gefunden: {kw})")
            elif kw[0] != "START":
                R.warn(g, f"Keyword ist '{kw[0]}' statt Standard 'START' (nur auf Wunsch)")
            if not re.search(r"kommentier|in die kommentare", caption.lower()):  # Wortlaut variiert (2026-11-24)
                R.fail(g, "CTA 'Kommentiere „START“ …' (oder „… in die Kommentare“) fehlt")
        pass  # DM-Flow: feste Meta-Automation (data/meta-automation.md), Agent 11 optional
    else:
        g = R.group("Nurture korrekt: kein Pitch/Keyword/Manychat, Community-Frage am Ende")
        if kw or story_kw:
            R.fail(g, f"Nurture enthält ein Keyword: {kw or story_kw}")
        if "kommentiere" in caption.lower():
            R.fail(g, "Nurture enthält einen Kommentiere-CTA")
        if re.search(r"info-video|workshop|erklärvideo|affiliate|automatisierte(s|n)? system", caption, re.I):
            R.fail(g, "Nurture-Caption enthält Pitch-Sprache (Info-Video/Workshop/Erklärvideo/System/Affiliate)")
        if fmt != "story" and not re.search(r"\?[^\w]*$", caption.rstrip()):
            R.fail(g, "Nurture-Caption endet nicht mit einer Community-Frage (…?)")

    # Caption-Variante
    g = R.group("Caption-Variante und Länge stimmen")
    variant = (field(s7, "Variante") or "").strip().lower().lstrip("(")[:7]
    body = [l for l in cap_lines[1:]] if cap_lines else []
    body_text = " ".join(body)
    if fmt == "story":
        if variant and not variant.startswith("story"):
            R.warn(g, f"Story-Sequenz mit Variante '{variant}'")
    elif not variant:
        R.fail(g, "Agent 7: '- **Variante:**' fehlt (a | b | nurture)")
    elif pitch and variant[0] not in "ab":
        R.fail(g, f"Pitch braucht Variante a oder b (gefunden: {variant!r})")
    elif not pitch and not variant.startswith("nurture"):
        R.fail(g, f"Nurture braucht Variante 'nurture' (gefunden: {variant!r})")
    if fmt != "story" and cap_lines:
        ns = len(sentences(body_text))
        if sunday and ns > 2:
            R.fail(g, f"Sunday Mode: Caption darf nur 1-2 sehr kurze Sätze haben (gefunden: {ns})")
        elif pitch and variant.startswith("a") and not sunday:
            if ns != 4:
                R.fail(g, f"Variante a = 4-Sätze-Caption, gefunden: {ns} Sätze")
            elif not re.search(r"kommentier|in die kommentare", sentences(body_text)[3].lower()):
                R.fail(g, "Variante a: der CTA muss der 4. Satz sein")
        elif pitch and variant.startswith("b") and not sunday:
            nb = sum(1 for l in body if l.startswith("✨"))
            if nb != 4:
                R.fail(g, f"Variante b = Vorteilsliste mit genau 4 ✨-Zeilen (gefunden: {nb})")

    # Reel-Typ B: Video trägt die Geschichte, Caption ergänzt nur (keine Wiederholung)
    reel_typ = (field(s1, "Reel-Typ") or "").strip().upper()[:1]
    if fmt == "reel" and reel_typ == "B" and cap_lines:
        g = R.group("Reel-Typ B: Textbox 20-35 Wörter, Caption kurz und ohne Wiederholung der Textbox")
        m = re.search(r"\*\*Einblendung 2[^*]*\*\*\s*(.*?)(?=\*\*Einblendung|\Z)", s23, re.S)
        box = re.sub(r"[*_=]", "", m.group(1)) if m else ""
        nbox = len(re.findall(r"\w+", box))
        if not box:
            R.warn(g, "Textbox (Einblendung 2) nicht gefunden")
        elif nbox > 35:
            R.fail(g, f"Textbox hat {nbox} Wörter (höchstens 35)")
        elif nbox < 20:
            R.warn(g, f"Textbox hat nur {nbox} Wörter (Ziel 20-35)")
        def grams(t, n=4):
            w = re.findall(r"\w+", t.lower())
            return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}
        hook_txt = re.search(r"\*\*Einblendung 1[^*]*\*\*\s*(.*?)(?=\*\*Quelle|\*\*Einblendung|\Z)", s23, re.S)
        allowed = grams(hook_txt.group(1)) if hook_txt else set()   # Zitat darf in der Caption stehen
        dup = sorted((grams(box) & grams(body_text)) - allowed)
        if dup:
            R.fail(g, f"Caption wiederholt die Textbox ({len(dup)} gleiche Wortfolgen, z. B. „{dup[0]}“) – nur Neues ergänzen")
        if not pitch and not sunday and len(sentences(body_text)) > 5:
            R.warn(g, f"Nurture-Caption bei Typ B hat {len(sentences(body_text))} Sätze – Ziel: höchstens ca. 4")

    # Formeln
    s6 = clean.get("6", "")
    blocks = re.findall(r"```[^\n]*\n(.*?)```", s6, re.S)
    mj = [b for b in blocks if "--ar" in b]
    motion = [b for b in blocks if "--ar" not in b]
    pool = [x.strip() for x in re.split(r"[,;]", field(s6, "Pool") or "") if x.strip()]
    g = R.group("Abdunkelungs-Formeln wörtlich, Bild-Formel vor den Parametern, Video-Formel am Ende")
    no_prompt = bool(pool) and "kein prompt hinterlegt" in s6.lower()  # Zusatzfotos/-videos ohne Prompt
    if not mj and not (pool and (fmt in ("reel", "story") or no_prompt)):
        R.fail(g, "Midjourney-Prompt (Codeblock mit --ar) fehlt")
    for p in mj:
        check_image_prompt(R, g, p, fire_strict=not pool)
    own_video = any(re.match(r"^eigen-v\d+$", i) for i in pool) or (
        bool(pool) and "kein prompt hinterlegt" in s6.lower())  # Pool-Video ohne passenden Prompt (z. B. V19-V30)
    if fmt == "reel" and not motion and not own_video:
        R.fail(g, "Motion-Prompt (Luma/Runway) fehlt")
    for b in motion[:1] if not pool else motion:
        check_video_prompt(R, g, b, fire_strict=not pool)

    if pool:
        # Medien aus dem Wochen-Pool: Prompts sind schon in der Wochen-Datei geprüft und geloggt
        g = R.group("Wochen-Pool: Medien-IDs angegeben, Karussell mit zwei verschiedenen Fotos")
        vars_ = {}
        if fmt == "karussell" and (len(set(pool)) < 2 or (len(mj) < 2 and not no_prompt)):
            R.fail(g, f"Karussell braucht zwei verschiedene Pool-Fotos mit je eigenem Prompt (Pool: {pool}, Prompts: {len(mj)})")
        if fmt == "story" and not [i for i in pool if not re.search(VIDEO_ID, i)]:
            R.fail(g, f"Story braucht mindestens ein Foto aus dem Pool (gefunden: {pool})")
        if fmt == "reel" and not any(re.search(VIDEO_ID, i) for i in pool):
            R.fail(g, f"Reel braucht die Video-ID aus dem Pool (z. B. 2026-12-V03 oder eigen-v001), gefunden: {pool}")
    else:
        # Variablen
        g = R.group("Agent-6-Variablen vorab auf Deutsch, vollständig und neu gegenüber der Historie")
        vars_ = parse_vars(s6)
        missing = [n for n in VAR_NAMES if n not in vars_]
        if missing:
            R.fail(g, f"Variablen fehlen: {missing}")
        first_code = s6.find("```")
        var_pos = s6.find("**Licht/Tageszeit:**")
        if var_pos == -1 or (first_code != -1 and var_pos > first_code):
            R.fail(g, "Die Variablen müssen VOR dem englischen Prompt stehen")
        if not re.search(r"(?m)^\|.*\|\s*$", s6) or s6.count("\n|") < 3:
            R.fail(g, "Vergleichstabelle zu den bisherigen Prompts fehlt")
        for n in VAR_NAMES:
            if re.search(r"\b(the|with|and|of)\b", vars_.get(n, "").lower()):
                R.warn(g, f"'{n}' wirkt englisch – Variablen stehen auf Deutsch")
        for rec in read_history(Path(args.history)):
            if rec.get("slug") == slug:
                continue
            for key, name in zip(VAR_KEYS, VAR_NAMES):
                if name in vars_ and rec.get(key) and norm(rec[key]) == norm(vars_[name]):
                    R.fail(g, f"{name} wiederholt einen früheren Post ({rec.get('slug')}): {vars_[name]!r}")

    # CapCut
    s9 = clean.get("9", "")
    g = R.group("CapCut-Vorgaben vollständig (Schrift, Farbe, Fade, Sicherheitsrand, keine Abdunkelung)")
    for token in ["Playfair Display Bold", "#F5EFE6", "Montserrat Italic", "0,5 s", "60 %"]:
        if token not in s9:
            R.fail(g, f"Agent 9: '{token}' fehlt")
    if "keine zusätzliche abdunkelung" not in s9.lower():
        R.fail(g, "Agent 9: Hinweis 'keine zusätzliche Abdunkelung in CapCut' fehlt")

    # Manychat
    s11 = clean.get("11", "")
    # Seit 20.11.2026 laufen die DMs über die feste Meta-Automation (data/meta-automation.md):
    # ein Pitch ohne Agent-11-Block ist gültig; steht ein Block da, muss er vollständig sein.
    if pitch and s11.strip():
        g = R.group("Manychat-Flow vollständig (Transparenz, Affiliate-Hinweis, Buttons, Signatur)")
        need = {
            "{{Vorname}}": "Begrüssung mit {{Vorname}}",
            "automatisch": "Hinweis, dass die Nachricht automatisch ist",
            "Affiliate-Link, ich erhalte ggf. eine Provision. Für dich bleibt es kostenlos.": "Affiliate-Hinweis (wörtlich)",
            "Ich war anfangs selbst total planlos.": "Pflichtsatz 'Ich war anfangs selbst total planlos.'",
            "Auf mehr Zeit für dich.": "Abschluss 'Auf mehr Zeit für dich.'",
            "Deine Pamina 🤍": "Signatur 'Deine Pamina 🤍'",
            "Nachricht 1": "Block 'Nachricht 1'",
            "Nachricht 2": "Block 'Nachricht 2'",
        }
        for k, v in need.items():
            if k not in s11:
                R.fail(g, f"Agent 11: {v} fehlt")
        if s11.count("**Button:**") != 2:
            R.fail(g, f"Agent 11: genau 2 Buttons erwartet (gefunden: {s11.count('**Button:**')})")
        if "Info-Video" not in s11:
            R.warn(g, "Agent 11: 'kostenloses Info-Video' wird nicht erwähnt")

    # Zahlen & Versprechen
    g = R.group("Keine Einkommens-, Zeit- oder Mitgliederzahlen, keine nicht belegbaren Versprechen")
    claim_text = "\n".join(clean.get(k, "") for k in ("2&3", "7", "11"))
    claim_text = claim_text.replace("0€-Info-Video", "")
    for pat, what in [
        (r"\d[\d.,]*\s?(?:€|Euro|EUR)\b|€\s?\d", "Geldbetrag"),
        (r"\b\d[\d.]*\s*(?:Mitglieder|Frauen|Mütter|Mamas|Follower|Teilnehmerinnen)\b", "Mitglieder-/Community-Zahl"),
        (r"\b\d+(?:\s*[-–]\s*\d+)?\s*(?:Stunden|Std\.?|Minuten|Wochen|Monate|Monaten|Tage|Tagen)\b", "Zeitangabe"),
    ]:
        for m in re.finditer(pat, claim_text):
            R.warn(g, f"{what} im Text: {m.group(0)!r} – nur mit Pamina-Bestätigung zulässig")

    # Final
    if args.final:
        g = R.group("Agent 10: Checklisten-Abschnitt vorhanden")
        if "10" in secs and "✅" not in secs["10"] and "❌" not in secs["10"]:
            R.fail(g, "Agent 10: Abschnitt enthält keine Checkliste (✅/❌)")

    return R, secs, clean, vars_


def log_history(path, slug, secs, clean, vars_):
    rec = {
        "date": datetime.date.today().isoformat(),
        "slug": slug,
        "motiv": field(clean.get("5", ""), "Motiv"),
        "audio": field(clean.get("4", ""), "Audio"),
        "stimmung": field(clean.get("4", ""), "Stimmung"),
    }
    rec.update({k: vars_.get(n) for k, n in zip(VAR_KEYS, VAR_NAMES)})
    pool = [x.strip() for x in re.split(r"[,;]", field(clean.get("6", ""), "Pool") or "") if x.strip()]
    if pool:
        rec["pool"] = pool
    old = [r for r in read_history(path) if r.get("slug") != slug]
    old.append(rec)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in old), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--checklist", action="store_true")
    ap.add_argument("--log", action="store_true")
    ap.add_argument("--history", default=str(ROOT / "data" / "prompt-history.jsonl"))
    ap.add_argument("--slug")
    ap.add_argument("--names", default=str(NAMES_FILE))
    ap.add_argument("--week", action="store_true", help="Wochen-Datei (output/woche-<KW>.md) prüfen")
    ap.add_argument("--month", action="store_true", help="Monats-Videos (output/videos-<YYYY-MM>.md) prüfen")
    args = ap.parse_args()

    path = Path(args.file)
    if not path.exists():
        sys.exit(f"Datei nicht gefunden: {path}")
    if args.month:
        R, mon, items = run_month_checks(path.read_text(encoding="utf-8"), args)
        for g in R.groups:
            for level, msg in g["items"]:
                print(f"{level} [{g['label']}] {msg}")
        print(f"\n{mon}: {len(items)} Video-Prompts · Ergebnis: {R.n_fail} FAIL, {R.n_warn} WARN → "
              f"{'NICHT bestanden' if R.n_fail else 'bestanden'}")
        if args.log and not R.n_fail:
            log_week(Path(args.history), items)
            print(f"Historie aktualisiert: {args.history}")
        sys.exit(1 if R.n_fail else 0)
    if args.week:
        R, kw, items = run_week_checks(path.read_text(encoding="utf-8"), args)
        for g in R.groups:
            for level, msg in g["items"]:
                print(f"{level} [{g['label']}] {msg}")
        print(f"\n{kw}: {len(items)} Prompts · Ergebnis: {R.n_fail} FAIL, {R.n_warn} WARN → "
              f"{'NICHT bestanden' if R.n_fail else 'bestanden'}")
        if args.log and not R.n_fail:
            log_week(Path(args.history), items)
            print(f"Historie aktualisiert: {args.history}")
        sys.exit(1 if R.n_fail else 0)
    slug = args.slug or path.stem
    R, secs, clean, vars_ = run_checks(path.read_text(encoding="utf-8"), args, slug)

    if args.checklist:
        for g in R.groups:
            print(f"{R.status(g)} {g['label']}")
        print()
    for g in R.groups:
        for level, msg in g["items"]:
            print(f"{level} [{g['label']}] {msg}")
    print(f"\nErgebnis: {R.n_fail} FAIL, {R.n_warn} WARN → {'NICHT bestanden' if R.n_fail else 'bestanden'}")

    if args.log and not R.n_fail:
        log_history(Path(args.history), slug, secs, clean, vars_)
        print(f"Historie aktualisiert: {args.history}")
    elif args.log:
        print("Historie NICHT aktualisiert (Prüfung fehlgeschlagen).")
    sys.exit(1 if R.n_fail else 0)


if __name__ == "__main__":
    main()

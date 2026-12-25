#!/usr/bin/env python3
"""Automatische Antworten auf die Stichwörter START und ABEND (Instagram), ersetzt die Meta-Inbox-Automation,
die Meta in der Schweiz/EU nicht anbietet.

    python3 scripts/antworten.py                 # Probemodus: zeigt nur, wem geantwortet würde, schickt NICHTS
    python3 scripts/antworten.py --senden        # schickt die Nachrichten wirklich (und merkt sie sich in Supabase)
    python3 scripts/antworten.py --senden --nur 17900000000000000   # nur diesen einen Kommentar/diese Nachricht (Test)

Was beantwortet wird:
- Kommentare unter den letzten Posts (höchstens 7 Tage alt, so lange erlaubt Meta eine private Antwort; pro Kommentar
  genau eine) → private Nachricht an die Kommentierende.
- Direktnachrichten und Story-Antworten (höchstens 24 Stunden alt, so lange darf ein Konto antworten).

Wann ein Text als Stichwort zählt (damit „Jeden Abend …“ kein PDF auslöst):
- der Text besteht nur aus dem Stichwort (Gross/klein egal, Satzzeichen und Emojis egal), z. B. „Abend!“, „start 🙏“, oder
- das Stichwort steht irgendwo in GROSSBUCHSTABEN, z. B. „Gern, ABEND bitte“.

Texte: data/meta-automation.md (je Stichwort „DM und Story-Antwort“ und „Kommentar → DM“).
Links: nur lokal bzw. als GitHub-Secret, nie im Repo: ANTWORT_LINK_START, ANTWORT_LINK_ABEND.
Gedächtnis: Supabase-Tabelle auto_replies (sql/auto_replies.sql), damit niemand zweimal dieselbe Nachricht bekommt.
Gibt nie einen Schlüssel oder Token aus.
"""
import argparse
import datetime
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish  # noqa: E402
from publish import ENV, Fehler, ROOT, graph  # noqa: E402
import warteschlange  # noqa: E402

TABLE = "auto_replies"
TEXTE = ROOT / "data" / "meta-automation.md"
KOMMENTAR_TAGE = 7
NACHRICHT_STUNDEN = 24
OEFFENTLICH_STUNDEN = 48  # sichtbare Antwort nur auf Kommentare der letzten 2 Tage
MEDIEN_ANZAHL = 25

for k in ("ANTWORT_LINK_START", "ANTWORT_LINK_ABEND"):
    if os.environ.get(k) and not ENV.get(k):
        ENV[k] = os.environ[k].strip()

STICHWORTE = {
    "START": {"link": "ANTWORT_LINK_START", "platzhalter": "[DEIN LINK ZUM INFO-VIDEO]", "teil": 0},
    "ABEND": {"link": "ANTWORT_LINK_ABEND", "platzhalter": "[DEIN LINK ZUM PDF]", "teil": 1},
}


# ---------- Texte ----------
def lade_texte():
    """{(STICHWORT, 'dm'|'kommentar'): Text} aus data/meta-automation.md. Teil 0 = START, Teil 1 = ABEND."""
    md = TEXTE.read_text(encoding="utf-8")
    teile = re.split(r"(?m)^# Zweite Automation.*$", md)
    if len(teile) != 2:
        raise Fehler("data/meta-automation.md: Abschnitt „# Zweite Automation“ (ABEND) nicht gefunden")
    texte = {}
    for wort, info in STICHWORTE.items():
        teil = teile[info["teil"]]
        for art, kopf in (("dm", r"Nachricht \(DM und Story-Antwort\)"), ("kommentar", r"Nachricht \(Kommentar → DM\)")):
            m = re.search(rf"(?ms)^## {kopf}\s*\n(.*?)(?=^## |^---\s*$|^# |\Z)", teil)
            if not m:
                raise Fehler(f"data/meta-automation.md: Text „{kopf}“ für {wort} fehlt")
            text = m.group(1).strip()
            if info["platzhalter"] not in text:
                raise Fehler(f"data/meta-automation.md: Platzhalter {info['platzhalter']} fehlt im {wort}-Text")
            link = ENV.get(info["link"], "")
            if not link.startswith("https://"):
                raise Fehler(f"{info['link']} fehlt (in .env bzw. als GitHub-Secret eintragen)")
            texte[(wort, art)] = text.replace(info["platzhalter"], link)
    return texte


def lade_oeffentlich():
    """Texte für die öffentliche Antwort unter dem Kommentar (Abschnitt „# Öffentliche Antwort …“); leer = aus."""
    md = TEXTE.read_text(encoding="utf-8")
    m = re.search(r"(?ms)^# Öffentliche Antwort.*?^## Antworten\s*\n(.*?)(?=^#|^---\s*$|\Z)", md)
    return [z[2:].strip() for z in m.group(1).splitlines() if z.startswith("- ") and z[2:].strip()] if m else []


# ---------- Stichwort erkennen ----------
def stichwort(text):
    if not text:
        return None
    nur_wort = re.sub(r"[^\wäöüÄÖÜ]+", " ", text).strip()
    for wort in STICHWORTE:
        if nur_wort.upper() == wort:
            return wort
        if re.search(rf"(?<![A-Za-zÄÖÜäöü]){wort}(?![A-Za-zÄÖÜäöü])", text):  # in Grossbuchstaben irgendwo im Text
            return wort
    return None


# ---------- Zeit ----------
def jetzt():
    return datetime.datetime.now(datetime.timezone.utc)


def zeit(text):
    """Meta-Zeit ('2026-12-10T19:34:12+0000') → datetime UTC."""
    return datetime.datetime.strptime(text[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)


# ---------- Gedächtnis (Supabase) ----------
class Gedaechtnis:
    def __init__(self, pflicht):
        self.rest, self.keys, self.fehler = None, set(), None
        try:
            self.rest = warteschlange.Rest()
            seit = (jetzt() - datetime.timedelta(days=KOMMENTAR_TAGE + 2)).strftime("%Y-%m-%dT%H:%M:%SZ")
            rows = self.rest.call("GET", TABLE, params={"select": "key", "created_at": f"gte.{seit}", "limit": "5000"})
            self.keys = {r["key"] for r in rows or []}
        except Fehler as e:
            self.fehler = str(e).replace("publish_queue", TABLE).replace("sql/publish_queue.sql", "sql/auto_replies.sql")
            if pflicht:
                raise Fehler(f"Antwort-Liste nicht lesbar, deshalb wird nichts gesendet: {self.fehler}")

    def schon(self, key):
        return key in self.keys

    def merke(self, key, wort, art, ziel, ergebnis):
        self.rest.call("POST", TABLE, {"key": key, "keyword": wort, "kind": art, "target": ziel, "result": ergebnis},
                       prefer="return=minimal")
        self.keys.add(key)


# ---------- Meta ----------
def seiten_token(token, page_id):
    d = graph("GET", page_id, token, fields="access_token")
    if not d.get("access_token"):
        raise Fehler("Kein Seiten-Zugang für die Facebook-Seite (FB_PAGE_ID) – System-Nutzer braucht Zugriff auf die Seite")
    return d["access_token"]


def kommentare(token, ig_id, eigener_name):
    """Kommentare (inkl. Antworten) der letzten Posts, höchstens KOMMENTAR_TAGE alt, ohne eigene."""
    grenze = jetzt() - datetime.timedelta(days=KOMMENTAR_TAGE)
    medien = graph("GET", f"{ig_id}/media", token, fields="id,timestamp,comments_count,permalink",
                   limit=str(MEDIEN_ANZAHL)).get("data", [])
    treffer = []
    for m in medien:
        if not m.get("comments_count"):
            continue
        d = graph("GET", f"{m['id']}/comments", token, limit="50",
                  fields="id,text,timestamp,username,replies{id,text,timestamp,username}")
        for c in d.get("data", []):
            for k in [c] + (c.get("replies") or {}).get("data", []):
                if k.get("username") == eigener_name or zeit(k["timestamp"]) < grenze:
                    continue
                treffer.append({"id": k["id"], "text": k.get("text", ""), "zeit": k["timestamp"],
                                "wer": k.get("username", "?"), "post": m.get("permalink", m["id"])})
    return treffer


def nachrichten(token, ig_id):
    """Letzte Nachricht jeder Unterhaltung, wenn sie von der anderen Person ist und höchstens NACHRICHT_STUNDEN alt."""
    grenze = jetzt() - datetime.timedelta(hours=NACHRICHT_STUNDEN)
    convs = graph("GET", f"{ig_id}/conversations", token, platform="instagram", limit="25",
                  fields="updated_time,messages.limit(3){id,message,created_time,from}").get("data", [])
    treffer = []
    for c in convs:
        if zeit(c["updated_time"]) < grenze:
            continue
        for msg in (c.get("messages") or {}).get("data", []):
            von = msg.get("from") or {}
            if von.get("id") == ig_id:
                break  # neueste Nachricht ist von uns: schon beantwortet
            if zeit(msg["created_time"]) < grenze:
                break
            treffer.append({"id": msg["id"], "text": msg.get("message", ""), "zeit": msg["created_time"],
                            "wer": von.get("username", "?"), "an": von.get("id")})
            break  # nur die neueste Nachricht der Person
    return treffer


def antworte_oeffentlich(token, comment_id, text):
    d = graph("POST", f"{comment_id}/replies", token, message=text)
    return {"reply_id": d.get("id")}


def sende(page_token, page_id, empfaenger, text):
    d = graph("POST", f"{page_id}/messages", page_token, recipient=json.dumps(empfaenger),
              message=json.dumps({"text": text}), messaging_type="RESPONSE")
    return {"message_id": d.get("message_id"), "recipient_id": d.get("recipient_id")}


# ---------- Ablauf ----------
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--senden", action="store_true", help="wirklich senden (sonst nur Probemodus)")
    ap.add_argument("--anonym", action="store_true",
                    help="keine Namen und Texte ausgeben (für GitHub Actions: Protokolle sind öffentlich)")
    ap.add_argument("--nur", help="nur diese Kommentar- bzw. Nachrichten-ID beantworten (Test)")
    a = ap.parse_args()

    for k in ("IG_USER_ID", "FB_PAGE_ID", "META_SYSTEM_TOKEN"):
        if not ENV.get(k):
            raise Fehler(f"{k} fehlt (.env oder GitHub-Secret)")
    token, ig_id, page_id = ENV["META_SYSTEM_TOKEN"], ENV["IG_USER_ID"], ENV["FB_PAGE_ID"]
    texte = lade_texte()
    mem = Gedaechtnis(pflicht=a.senden)
    lauf = jetzt().astimezone(warteschlange.ZH).strftime("%d.%m. %H:%M") if warteschlange.ZH else jetzt().strftime("%d.%m. %H:%M UTC")
    print(f"[{lauf}] " + ("PROBEMODUS – es wird nichts gesendet." if not a.senden else "SENDEN – Nachrichten gehen wirklich raus."))
    if mem.fehler:
        print(f"Hinweis: Antwort-Liste nicht lesbar ({mem.fehler}). Im Probemodus egal, zum Senden nötig.")

    name = graph("GET", ig_id, token, fields="username").get("username", "")
    faelle = []
    for k in kommentare(token, ig_id, name):
        w = stichwort(k["text"])
        if w:
            faelle.append(("kommentar", w, f"c:{k['id']}", {"comment_id": k["id"]}, k))
    for n in nachrichten(token, ig_id):
        w = stichwort(n["text"])
        if w and n.get("an"):
            faelle.append(("dm", w, f"m:{n['id']}", {"id": n["an"]}, n))

    if a.nur:
        faelle = [f for f in faelle if f[4]["id"] == a.nur]
    if not faelle:
        print("Keine offenen START- oder ABEND-Anfragen.")
        return 0

    page_token = seiten_token(token, page_id) if a.senden else None
    oeffentlich = lade_oeffentlich()
    n_oeff = sum(1 for k in mem.keys if k.startswith("r:"))
    grenze_oeff = jetzt() - datetime.timedelta(hours=OEFFENTLICH_STUNDEN)
    gesendet = fehler = 0
    for art, wort, key, empfaenger, f in faelle:
        wo = f"Kommentar unter {f['post']}" if art == "kommentar" else "Nachricht/Story-Antwort"
        um = zeit(f["zeit"]).astimezone(warteschlange.ZH).strftime("%d.%m. %H:%M") if warteschlange.ZH else f["zeit"][:16] + " UTC"
        kopf = f"{wort:<5} @{f['wer']} · {wo} · {um} · „{f['text'][:60]}“"
        if a.anonym:
            kopf = f"{wort:<5} · {'Kommentar' if art == 'kommentar' else 'Nachricht/Story-Antwort'} · {um}"
        if mem.schon(key):
            print(f"  schon beantwortet: {kopf}")
        elif not a.senden:
            print(f"  würde antworten:   {kopf}")
        else:
            try:
                erg = sende(page_token, page_id, empfaenger, texte[(wort, art)])
                mem.merke(key, wort, art, f["wer"], erg)
                gesendet += 1
                print(f"  gesendet:          {kopf}")
            except Fehler as e:
                fehler += 1
                print(f"  FEHLER:            {kopf}\n                     {e}")
                continue
        # sichtbare Antwort unter dem Kommentar (nur frische Kommentare, je Kommentar einmal, Texte im Wechsel)
        rkey = "r:" + key[2:]
        if art != "kommentar" or not oeffentlich or mem.schon(rkey) or zeit(f["zeit"]) < grenze_oeff:
            continue
        text = oeffentlich[n_oeff % len(oeffentlich)]
        if not a.senden:
            print(f"  würde öffentlich:  {kopf} → „{text}“")
            n_oeff += 1
            continue
        try:
            erg = antworte_oeffentlich(token, empfaenger["comment_id"], text)
            mem.merke(rkey, wort, art, f["wer"], erg)
            n_oeff += 1
            print(f"  öffentlich:        {kopf}")
        except Fehler as e:
            # fehlt die Berechtigung (instagram_manage_comments), läuft die private Nachricht trotzdem weiter
            print(f"  Hinweis:           öffentliche Antwort nicht möglich ({str(e)[:120]})")
    if a.senden:
        print(f"Fertig: {gesendet} gesendet, {fehler} Fehler.")
    return 1 if fehler else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Fehler as e:
        print(f"FEHLER: {e}")
        sys.exit(2)

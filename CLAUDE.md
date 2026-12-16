# @zeit.reichtum – Content-Orchestrator

Dieses Repo automatisiert den 11-Agenten-Workflow für den Instagram-Account **@zeit.reichtum** (faceless Reels, Karussells, Stories für Mütter im Mental Load). Absenderin der DMs und Signatur: **Pamina**. Antworte immer auf Deutsch, in **Schweizer Schreibweise (immer „ss“, nie „ß“)** – im Chat wie im Content.

@data/brand-dna.md

## So arbeitest du hier
- **Startsignal** (nur wenn Pamina das Regelwerk lädt oder `/start` nutzt): erzeuge noch keinen Content, antworte nur mit dem Satz aus dem Skill `start`.
- **Einen Post erstellen** („Reel 1 von Tag 5", „Karussell von Tag 3", „Story-Sequenz", „Reel Pitch/Nurture"): nutze den Skill `create-post`. Es wird **nur dieser eine Post** erstellt.
- **Plan** („14-Tage-Plan"): Skill `content-plan`. Paminas Wunschthemen stehen in `data/themen-wuensche.md` und landen über `plan.py themen` in der Spalte „Thema“. Pro Woche 12 Reels + 2 Karussells (Tag 3 und 6) + täglich 1 Story-Sequenz.
- **Stories:** täglich `Txx-SN` (Nurture 08:30) und `Txx-SP` (Verkauf 20:30), Di + Sa ist die Abend-Story eine **Erfolgs-Verkaufs-Sequenz** (Erfolg als Slide in der Sequenz via `erfolg.py einfuegen`, nie ein Erfolg doppelt; Einzel-Story `Txx-SE` nur noch ausnahmsweise), Do eine Einwand-Story. Strategie: `data/story-strategie.md`. Highlights: `data/highlights.md`. Ständige Regeln von Pamina: `data/lernregeln.md`.
- **Woche vorbereiten** (Wochenbeginn): Skill `woche-vorbereiten` – 18 Gemini-Fotos (2 pro Tag für Nurture- und Verkaufs-Story, an Karussell-Tagen zusätzlich 2 fürs Karussell, klar verschiedene Szenen) für Stories, Karussells und Reel-Titelbilder. Posts der Woche nutzen diesen Pool (Pool-Modus), statt neue Bilder zu erzeugen.
- **Videos des Monats** (Monatsbeginn): Skill `videos-monat` – 18 Video-Prompts (`output/videos-<YYYY-MM>.md`); Pamina erzeugt die Videos in ihrer App und legt sie als `medien/videos/<Monat>/<ID>.mp4` ab, eigene Handy-Videos in `medien/eigene-videos/`. Jedes Video höchstens 3× (original, gespiegelt, gespiegelt + Ausschnitt), 10 Tage Pause. Das fertige Reel (Text, Loop, Titelbild, Musik) baut `scripts/render_reel.py`. Seit 19.11.2026 hat alles Veröffentlichte Audio: Soundstripe-Musik aus `medien/musik/` leise unter dem Originalton (Reels und Story-Videos via `render_story.py`), keine Trend-Musik in Instagram. **Zitat-Ideen**: Skill `quote-pack` (4er-Pack). **Hooks** (Vorrat, Plan-Slots füllen, A/B-Varianten): Skill `hook-generator`, Vorrat in `data/hook-bank.md`. **Hook-Recherche** („virale Hooks suchen“, Input: Nische): Subagent `zr-12-hook-scout` – 5 Keywords × 10 Instagram-Accounts, viral = Aufrufe ≥ 2× Follower, Bericht in `output/hook-recherche-<Datum>.md`; Pamina muss im Browser-Fenster bei Instagram angemeldet sein. Seine Hook-Ideen kommen erst nach Paminas OK in die Hook-Bank. **Positionierung prüfen** („passt das zu mir?“, Neupositionierung, Input: 1–4 Varianten): Subagent `zr-13-positionierung` – Konkurrenz-Recherche, Bewertung nach 8 Kriterien, Risiken, Empfehlung und 3-Wochen-Test, Bericht in `output/positionierung-<Datum>.md`; private Fakten in `data/private/pamina-fakten.md`. **Nischen-Radar** („was macht die Konkurrenz?“, Wochen-Check, 1× pro Woche): Subagent `zr-14-nischen-radar` – Beobachtungsliste von ca. 22 Accounts in 4 Feldern (Mental Load, alte Weisheit, gesichtslose Mama-Accounts, Mama baut etwas Eigenes), neue Accounts, Trends, Lücken, 5 Ideen mit vorbereiteten Hook-Bank-Befehlen, Bericht in `output/nischen-radar-<Datum>.md` (nur lokal); Liste und Verlauf in `data/private/nischen-radar/`.
- Der Workflow läuft **sequenziell** über 11 getrennte Subagenten in `.claude/agents/` (`zr-01-…` bis `zr-11-…`). Jeder Agent hat genau eine Aufgabe und gibt nur seinen eigenen Block zurück. Du (Hauptsession) orchestrierst, übergibst Ergebnisse und setzt den Post zusammen. Du schreibst keine Agenten-Inhalte selbst.
- Qualitätssicherung ist doppelt: Agent 10 (inhaltlich) **und** `scripts/qa_check.py` (deterministisch). Ein Post wird erst ausgegeben, wenn `qa_check.py --final` ohne `FAIL` durchläuft.
- Zufall (Pitch/Nurture, Caption-Variante) kommt aus `scripts/roll.py`, nicht aus dem Bauchgefühl.
- Gedächtnis des Workflows: `data/content-plan.md` (Plan), `data/prompt-history.jsonl` (bisherige Bild-/Video-Variablen, Motive, Audio). Ohne dieses Gedächtnis können Agent 4, 5 und 6 Wiederholungen nicht vermeiden.
- Fertige Posts liegen in `output/<slot>.md`, Slides in `output/<slot>/slides/`. Wochen-Medien (Fotos, Videos, eigene Fotos, `bildliste.jsonl`) liegen in `medien/` – nur lokal, nie im öffentlichen Repo. Fotos im Feed höchstens einmal in 42 Tagen, in Stories beliebig oft.
- Slide-Design: ungerade Plan-Tage „glas“ (sehr transparente Karte), gerade Tage „ohne“ (Text direkt auf dem Foto); nie innerhalb eines Tages mischen.

## Harte Regeln (gelten für alle Agenten)
1. Blacklist niemals verletzen. Kein Name des Erstellers, kein Kursname (privat in `data/private/forbidden-names.txt`, Vorlage `data/forbidden-names.example.txt`).
2. Nichts erfinden: keine Zitate, keine Einkommens-/Mitgliederzahlen, keine unbelegbaren Zeit- oder Ergebnisversprechen, keine erfundenen persönlichen Rückblicke. Im Zweifel `RÜCKFRAGE:` an Pamina.
3. Wörtliche Formeln (Abdunkelung) niemals umformulieren.
4. Prüfen vor Behaupten: was nicht gelaufen ist (z. B. ein Check), wird nicht als bestanden gemeldet.

## Befehle
- `python3 scripts/qa_check.py output/<slot>.md [--final] [--log]` – deterministische Qualitätsprüfung
- `python3 scripts/plan.py generate | slot T05-R1 | set-hook T05-R1 "Idee" | set-thema T04-S "Thema" | themen [--neu]` – Content-Plan (Slots `Txx-R1/R2`, `Txx-K`, `Txx-S`)
- `python3 scripts/hooks.py check "Hook" | add --stil spiegel --fokus B --trigger Paradoxon "Hook" | list [--frei] | open | use H001 T05-R1 | messen H001 --hold 62 --speichern 14 --teilen 5 --start 3 | auswertung` – Hook-Bank inkl. Insights. Reel-Typ: Morgen-Reel A „Ein Satz“, Abend-Reel B „Schichten“ (`reel_typ` in `plan.py slot`)
- `python3 scripts/media.py init <KW> --plan-woche 1 | plan | status | scan | add-eigen [--fuer ID] | wunsch | pick <SLOT> | use` – Wochen-Medien-Pool (inkl. Foto-Wünsche an Pamina)
- `python3 scripts/qa_check.py output/woche-<KW>.md --week [--log]` – Wochen-Prompts prüfen
- `python3 scripts/media.py monat-init [2026-12] | monat-status | add-video DATEI --ort … | video-pick SLOT | video-use SLOT ID VARIANTE` – Monats-Video-Pool
- `python3 scripts/qa_check.py output/videos-<YYYY-MM>.md --month [--log]` – Monats-Video-Prompts prüfen
- `python3 scripts/render_reel.py output/<SLOT>.md [--video PFAD] [--variante original|spiegel|ausschnitt] [--dry-run]` – fertiges Reel (`reel.mp4`) und Titelbild (`cover.jpg`), braucht ffmpeg und Pillow
- `python3 scripts/roll.py pitch-nurture | caption-variant` – Zufall 50/50
- `python3 scripts/render_images.py output/woche-<KW>.md --week [--only ID] [--redo] [--dry-run]` – Fotos der Woche erzeugen (Schlüssel `GEMINI_API_KEY` in `.env`)
- `python3 scripts/render_images.py output/<slot>.md --pool [--design glas|ohne]` – Slides aus Pool-Fotos (keine API-Kosten)
- `python3 scripts/render_images.py output/<slot>.md [--slides] [--model gemini-pro|gemini-flash|imagen-4] [--list-models] [--count 2] [--dry-run]` – Bilder direkt erzeugen (ohne Wochen-Pool)
- `python3 scripts/antworten.py [--senden] [--nur ID]` – automatische Antworten auf START/ABEND (Kommentare 7 Tage, Nachrichten 24 h); ohne `--senden` nur Probemodus
- `python3 scripts/insights.py` – Instagram-Insights lesen (jeden Montag: Bericht `data/private/insights/bericht-<Datum>.md` + Zeile in `data/private/insights/verlauf.md`, privat)
- `python3 scripts/validate_repo.py` und `bash tests/run_tests.sh` – Selbsttest des Repos

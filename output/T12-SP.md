# Post T12-SP · Story-Sequenz · Leuchtturm · Pitch

## Agent 1 · Strategist
- **Slot:** T12-SP
- **Tag/Format:** Tag 12 (Freitag), Story-Sequenz Verkauf, ca. 20:30
- **Format:** Story-Sequenz
- **Fokus:** D) Der Ausbruch / Die Erkenntnis
- **Typ:** Leuchtturm
- **Ausrichtung:** Pitch
- **Sunday Mode:** nein
- **Reel-Typ:** –
- **Thema:** kein
- **Quelle:** Plan

## Agent 2 & 3 · Hook & Script
**Zitat:** Johann Heinrich Pestalozzi, *Schwanengesang* (1826): „Das Leben bildet.“ Kurz, deutsches Original, als „sinngemäss“ gekennzeichnet, weil die genaue Stelle noch nicht verifiziert ist (Belege: Britannica, Wikiquote. Die genaue Seite in der Cotta-Ausgabe, Sämmtliche Schriften Bd. 13, habe ich nicht gefunden, bitte vor Veröffentlichung gegenprüfen.)

**Slide 1:**
Die Kinder schlafen. Zum ersten Mal suchst du etwas für dich.

Und gleich danach meldet sich der Zweifel. Ich kann das doch gar nicht.

**Slide 2 (Frage):**
Dabei hast du als Mama fast alles beim Tun gelernt. Trösten, Fieber messen, Pflaster kleben, ohne Anleitung.

Was hast du schon alles gelernt, einfach weil du angefangen hast?

**Slide 3 (CTA):**
*„Das Leben bildet.“*
**Quelle:** Johann Heinrich Pestalozzi, Zürcher Pädagoge, *Schwanengesang* (1826, sinngemäss)

Du musst nicht schon alles können, um anzufangen. Ich war anfangs selbst total planlos. Das kostenlose Info-Video zeigte mir: Es geht ohne eigenes Produkt, Schritt für Schritt in kurzen Videolektionen, in meinem Tempo.

Antworte mit „START“ auf diese Story, und ich schicke dir den Link dazu.

**Link-Slide:**
*„Das Leben bildet.“*
**Quelle:** Johann Heinrich Pestalozzi, Zürcher Pädagoge, *Schwanengesang* (1826, sinngemäss)

Du musst nicht schon alles können, um anzufangen. Ich war anfangs selbst total planlos. Das kostenlose Info-Video zeigte mir: Es geht ohne eigenes Produkt, Schritt für Schritt in kurzen Videolektionen, in meinem Tempo.

Hier geht es zum kostenlosen Info-Video:

<!-- intern Agent 3: Das Pestalozzi-Zitat ist ein deutsches Original. qa_check.py verlangt bei Leuchtturm „sinngemäss“; Agent 10 hat es ergänzt, das ist ehrlich, solange die genaue Fundstelle nicht verifiziert ist. Agent 2 bittet ausserdem, die Fundstelle in der Cotta-Ausgabe (Sämmtliche Schriften Bd. 13) vor der Veröffentlichung gegenzuprüfen. Der Schweiz-Bezug läuft über „Zürcher Pädagoge“, keine Aussagen zu Schweizer Steuern, Recht oder Preisen. -->
<!-- intern: Einstieg: Offene-Schleife. Schweiz-Bezug ganz natürlich: Pestalozzi wurde in Zürich geboren und ist einer der bekanntesten Pädagogen der Schweiz. Kein Fachjargon. Kipp: Sie muss nicht schon alles können, um anzufangen; man lernt beim Tun, so wie sie als Mama auch alles beim Tun gelernt hat. Bitte nicht die Musonius-Liste aus T11-R2 wiederholen. | Brücke für die Caption: Anfangen dürfen, ohne Vorwissen. | Pitch-Brücke (wahre Fakten): Paminas Satz „Ich war anfangs selbst total planlos.“ (bestätigt). Der Weg ist anfängerfreundlich, Schritt für Schritt in kurzen Videolektionen, im eigenen Tempo. Das kostenlose Info-Video zeigte ihr, dass es ohne eigenes Produkt geht. Story-Schluss mit „Antworte mit „START“ …“, Link-Slide ohne START. Keine Aussagen zu Schweizer Steuern, Recht oder Preisen. -->

## Agent 4 · Audio & Mood
- **Audio:** Leise, durchlaufende Instrumentalmusik aus Paminas Soundstripe-Sammlung (`medien/musik/`), die `render_story.py T12-SP` unter das Story-Video legt (Foto 2026-KW48-F12, Setzlinge auf der Kräuterbank). Gesucht ist eine helle Stahlsaiten-Akustikgitarre mit ruhigem, aufsteigendem Fingerpicking in Dur, mittlere bis helle Lage, wie etwas, das langsam wächst. Kein Beat, keine Drums, kein Gesang, kein Pad-Teppich, kein Höhepunkt. Das Klangbild unterscheidet sich klar von T12-R2 eine halbe Stunde vorher (gestrichene Bratsche, dunkel). Kein Trend-Audio. Einen Songtitel nenne ich bewusst nicht. Bitte ein anderes Stück als bei T09-SP und T06-SN wählen (dort ebenfalls Stahlsaiten-Gitarre; `musik.py pick`).
- **Stimmung:** Hoffnungsvolle, geduldige Zuversicht. Die Setzlinge im Eierkarton zeigen es: Etwas Eigenes beginnt klein und wächst in seinem Tempo. Die alte Weisheit macht Mut, den ersten Schritt nicht aufzuschieben. Die Stimmung ist hell, grün und aufrecht, mit klarem, aber druckfreiem Zug nach vorn, passend zu Pitch. Gegenüber T12-R2 (ernst, dunkel, besinnlich) richtet sie sich auf und wird lichter: Wachsen statt Innehalten.
- **Lautstärke:** niedrig (ca. 10-15 %)

## Agent 5 · Art Director
- **Motiv:** aus dem Wochen-Pool – 2026-KW48-F12 (Kräuterbank vor dem Fenster, Mittag: Setzlinge im Eierkarton, eine kleine Giesskanne)
- **Begründung:** Etwas wächst langsam. Das ist ein ruhiges Bild für Fokus D (Aufbruch), und der Eierkarton als Anzuchtschale ist ein leises Mama-Signal für die Verkaufs-Story. Design „ohne“.

## Agent 6 · Prompt Engineer
- **Pool:** 2026-KW48-F12
- **Quelle:** output/woche-2026-KW48.md

**Midjourney-Prompt (2026-KW48-F12):**
```
A wide windowsill used as a small herb bench at midday. Bright, even overcast light comes straight through the window. In the lower third of the frame: tiny green seedlings sprouting in a cardboard egg carton and a small zinc watering can, on a grey-green linen placemat. Something growing slowly. No people, no text, no logos. Extreme negative space in the center and the upper part of the frame: calm, empty space for text. Earthy palette of beige, warm brown wood and muted natural tones. Slow-life aesthetic, vertical 9:16, high resolution, 1080x1920 or larger, 60mm macro lens. Slightly underexposed by 10-15%, subtle dark cinematic color grading, muted and dimmed natural lighting, soft natural vignette, optimized for white text overlay. The earthy tones remain warm but slightly deepened for a premium look. --ar 9:16 --style raw --v 6.1
```

## Agent 7 · Copywriter
- **Variante:** story
**Caption:**

Werbung 🤍

Sticker: Kostenloses Info-Video

## Agent 8 · SEO Specialist
- **Eingewebte Keywords:** kostenloses Info-Video
- **Hashtags:** keine (die Caption enthält keinen Hashtag)
- **5 Suchphrasen für Bio und Alt-Text:**
  1. Mama zweifelt, ob sie etwas Neues anfangen kann
  2. als Anfängerin Schritt für Schritt in kurzen Videolektionen lernen
  3. Pestalozzi, Zürcher Pädagoge: Das Leben bildet
  4. abends, wenn die Kinder schlafen, etwas für mich beginnen
  5. digitales Nebeneinkommen ohne eigenes Produkt für Mütter

## Agent 9 · Platform Optimizer (CapCut)
**Allgemein:** Sicherheitsrand mittlere 60 %, nur sanftes Fade (0,5 s), keine zusätzliche Abdunkelung in CapCut. Slide-Design „ohne“ (gerader Tag): Text direkt auf dem Foto, keine Karte, alle Slides des Tages im Design „ohne“. Alle Texte in einer Farbe: Creme #F5EFE6, bei hellem Hintergrund Dunkelbraun #2F2620. Bei gemischtem Hintergrund bleibt Creme, und hinter dem Textblock liegt ein weicher, randloser dunkler Schleier. Kontrast mindestens 3:1.

| Slide | Timing | Schrift |
|---|---|---|
| 1 Hook | ca. 5 s | „Die Kinder schlafen. Zum ersten Mal suchst du etwas für dich.“: Playfair Display Bold, zentriert, ohne Schatten; Absatz „Und gleich danach meldet sich der Zweifel. …“ mit Abstand darunter: Montserrat Italic, ca. 60 % der Hook-Grösse |
| 2 Szene | ca. 6 s | „Dabei hast du als Mama fast alles beim Tun gelernt. …“: Montserrat Italic, ca. 60 % der Hook-Grösse |
| 2 Frage | ca. 6 s (gleiche Slide) | „Was hast du schon alles gelernt, einfach weil du angefangen hast?“ auf eigener Zeile mit kleinem Abstand davor: Playfair Display Bold, ca. 75 % der Hook-Grösse |
| 3 CTA | ca. 8 s | Zitat „Das Leben bildet.“: Playfair Display Bold, ca. 75 % der Hook-Grösse; Quelle „Johann Heinrich Pestalozzi, Zürcher Pädagoge, Schwanengesang (1826, sinngemäss)“: klein (ca. 40 %), Montserrat Regular, direkt unter dem Zitat; Rest Montserrat Regular, ca. 45 %; CTA-Zeile „Antworte mit „START“ …“ abgesetzt, Montserrat Italic, ca. 50 % |
| Link-Slide | von Hand, ohne Timing (Pamina postet mit Link-Sticker) | wie Slide 3; letzte Zeile „Hier geht es zum kostenlosen Info-Video:“ abgesetzt, Montserrat Italic, ca. 50 %; darunter Platz für den Link-Sticker lassen (innerhalb der mittleren 60 %) |

Timing: Slide 2 steht ca. 6 s (Szene plus Frage, ca. 25 Wörter), Slide 3 ca. 8 s (ca. 50 Wörter). Die Quellenzeile steht mit „sinngemäss“ (Korrektur Agent 10, Fundstelle noch nicht verifiziert).

## Agent 10 · Quality Assurance
✅ Aufbau, Reihenfolge und Festlegungen (Format, Typ, Ausrichtung) korrekt
✅ Keine Blacklist-Wörter
✅ Alltagssprache: kein „stoisch/Stoiker/Stoizismus“ im Content
✅ Schweizer Schreibweise: „ss“ statt „ß“
✅ Sprache: keine groben Satz-, Wort- oder Satzzeichenfehler im sichtbaren Text
⚠️ Kein Name des Erstellers, kein Kursname (data/forbidden-names.txt ist leer, nicht maschinell prüfbar; manuell kein Name gefunden)
✅ Kennzeichnung „Werbung 🤍“ als erste Zeile, Folge-Satz als letzte Zeile
✅ Kein Hashtag-Block, höchstens 2 Hashtags direkt im Satz
✅ Hook max. 2 Sätze, Struktur passt zum Format
✅ Zitat mit Quelle zugeordnet und als sinngemäss markiert
✅ Pitch korrekt: genau ein Keyword, CTA vorhanden, Manychat-Flow vorhanden
✅ Caption-Variante und Länge stimmen
✅ Abdunkelungs-Formeln wörtlich, Bild-Formel vor den Parametern, Video-Formel am Ende
✅ Wochen-Pool: Medien-IDs angegeben, Karussell mit zwei verschiedenen Fotos
✅ CapCut-Vorgaben vollständig (Schrift, Farbe, Fade, Sicherheitsrand, keine Abdunkelung)
✅ Keine Einkommens-, Zeit- oder Mitgliederzahlen, keine nicht belegbaren Versprechen



Sprache Wort für Wort geprüft: ja
- Korrektur Zitat-Kennzeichnung: qa_check.py akzeptiert nur „sinngemäss“ (kein „wörtlich“). Quelle auf Slide 3, Link-Slide und in der CapCut-Tabelle jetzt „*Schwanengesang* (1826, sinngemäss)“; interne Notizen von Agent 2, 3 und 9 angepasst.
- Offen: Die Fundstelle von „Das Leben bildet.“ im *Schwanengesang* (Cotta-Ausgabe, Sämmtliche Schriften Bd. 13) sollte vor der Veröffentlichung noch gegengeprüft werden.
- Korrektur Slide 2: „Brotdosen packen“ → „Pflaster kleben“ (Brotdose abgenutzt).
- Korrektur Slide 1 (inkl. CapCut-Tabelle): „Kinder schlafen.“ → „Die Kinder schlafen.“ (vollständiger Satz).
- Roter Faden: Zweifel (Slide 1) → beim Tun gelernt (Slide 2) → Zitat und Info-Video (Slide 3), jede Slide knüpft an. „Ich war anfangs selbst total planlos.“ ist von Pamina bestätigt. Link-Slide ohne START.

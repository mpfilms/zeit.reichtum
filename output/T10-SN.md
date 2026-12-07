# Post T10-SN · Story-Sequenz · Spiegel · Nurture

## Agent 1 · Strategist
- **Slot:** T10-SN
- **Tag/Format:** Tag 10 (Mittwoch), Story-Sequenz Nurture, ca. 08:30
- **Format:** Story-Sequenz
- **Fokus:** A) Erschöpfung am Morgen / Funktionieren-Müssen
- **Typ:** Spiegel
- **Ausrichtung:** Nurture
- **Sunday Mode:** nein
- **Reel-Typ:** –
- **Thema:** Community-Einblick: was Frauen in der Community erleben
- **Thema-Hinweise:** Nur qualitativ oder als fremder Einzelfall mit „Einzelfall, kein Ergebnisversprechen“, nur mit Einverständnis bzw. anonym, nie als Paminas Ergebnis, Zahlen höchstens einmal pro Woche.
- **Quelle:** Plan

## Agent 2 & 3 · Hook & Script
**Trigger:** Validierung

**Slide 1:**
07:20 Uhr. Kinderschuhe gebunden, deine Schnürsenkel offen.

Alle sind versorgt. An dich hat niemand gedacht. Auch du nicht.

Und vielleicht kennst du das Gefühl, das dann bleibt:

**Slide 2 (Frage):**
Du sorgst für alle und merkst erst unterwegs, dass du selbst noch gar nicht angekommen bist.

Wann hat dich zuletzt jemand gefragt, wie es dir geht?

**Slide 3 (CTA):**
Du bist nicht allein mit diesem Morgen. In der Community, die ich selbst nutze, teilen Frauen kleine Anfänge.

Eine Frau schrieb nach ihrer ersten Woche, wie stolz sie auf ihren neuen Kanal ist.
Geteilt mit Erlaubnis · Einzelfall, kein Ergebnisversprechen

Wie beginnt dein Tag? Folge mir, wenn du solche kleinen Anfänge mitverfolgen möchtest.
<!-- intern: Highlight „Erfolg“, zeitlos (kein „heute“, kein Datum; „07:20 Uhr“ ist Szene, kein Datum). Hook und Wendung wörtlich von Agent 2. Slide 3: echter Einzelfall aus der Community, von Pamina mit Erlaubnis geliefert und anonym wiedergegeben (Quelle: medien/erfolge/verwendet/IMG_6116.jpg, nur als Text nacherzählt; Screenshot wird nicht gezeigt, keine Zahlen, keine Namen, keine Website). Markiert als „Geteilt mit Erlaubnis · Einzelfall, kein Ergebnisversprechen“, nie als Paminas Ergebnis. Belegt: Pamina nutzt die Community selbst. Schluss = Einladung zum Folgen (kein Info-Video, kein START, kein Link). Requisiten: nur die Kinderschuhe aus dem Hook, keine Brotdose, kein Turnsack, kein Kuchen. -->
<!-- intern: Einstieg: Uhrzeit-Szene. Agent 3: Slide 2 = das Gefühl, morgens für alle zu sorgen und sich selbst zu vergessen. Slide 3 = Gemeinschaft von Frauen in derselben Lage, belegt durch einen echten, anonymen Einzelfall mit Erlaubnis (eine Frau ist nach ihrer ersten Woche stolz auf ihren neuen Kanal; Quelle IMG_6116.jpg, nur als Text). Keine Zahlen, keine Namen, keine Website, kein weiteres Mitgliederzitat, kein „viele erzählen mir“. Nie als Paminas Ergebnis. Schluss: Frage „Wie beginnt dein Tag?“ plus Einladung zum Folgen, ohne Keyword, ohne Info-Video. Nurture, kein Pitch, kein START. -->

## Agent 4 · Audio & Mood
- **Audio:** Leise, durchlaufende Instrumentalmusik aus Paminas Soundstripe-Sammlung (`medien/musik/`), die `render_story.py T10-SN` unter das Story-Video legt (Foto 2026-KW48-F05, Café-Fensterplatz). Gesucht ist ein warmes Duo aus sanftem Rhodes-Piano und leisem Kontrabass-Pizzicato, eine ruhige Café-Ballade in mittlerer Lage mit sanftem Puls, aber ohne Schlagzeug. Kein Beat, keine Drums, kein Gesang, kein Vinyl-Knistern, kein Höhepunkt. Das Klangbild unterscheidet sich klar von T10-R1 (Solo-Harfe), weil es geerdeter und geselliger klingt. Kein Trend-Audio. Einen Songtitel nenne ich bewusst nicht. Bitte ein anderes Stück als bei T09-R1 wählen (dort Rhodes solo; `musik.py pick`). Falls die Sammlung kein solches Duo hat, passt ein ruhiges Rhodes-Stück mit tiefer, runder Basslinie.
- **Stimmung:** Warme, leise Verbundenheit am Vormittag. Am langen Tisch sind noch Stühle frei, und genau das ist das Gefühl: Andere Frauen kennen diesen Morgen auch, und manche haben schon einen kleinen Anfang gewagt. Die Stimmung ist freundlich, offen und tröstlich („Du bist damit nicht allein“), ohne Verkauf und ohne Druck, passend zu Nurture. Gegenüber T10-R1 (still, allein, nach innen gekehrt) öffnet sie sich zum Gegenüber: Gemeinschaft statt Rückzug.
- **Lautstärke:** niedrig (ca. 10-15 %)

## Agent 5 · Art Director
- **Motiv:** aus dem Wochen-Pool – 2026-KW48-F05 (Café-Fensterplatz, Vormittag: die Frau von hinten allein an einem langen Holztisch, zwei leere Stühle gegenüber)
- **Begründung:** Die leeren Stühle, als käme gleich jemand dazu, tragen das Thema „Community-Einblick“ ohne Personen und ohne Zahlen. Für diese ID gibt es einen Foto-Wunsch an Pamina (Handy oder Notizbuch mit Tasse auf einem Café-Tisch, ohne lesbare Nachrichten). Laut pick.json liegt aber noch kein eigenes Foto vor, also gilt F05. Design „ohne“.

## Agent 6 · Prompt Engineer
- **Pool:** 2026-KW48-F05
- **Quelle:** output/woche-2026-KW48.md

**Midjourney-Prompt (2026-KW48-F05):**
```
A quiet café window seat in the morning. Bright, soft side light comes through a large shop window on the right. At a long wooden communal table, in the lower third of the frame: the same woman, seen only from behind: fair skin, shoulder-length straight medium-brown hair, slim build of average height; her face is never visible, no profile, she is turned away from the camera, wearing a soft caramel knit sweater, with a cappuccino in a thick white porcelain cup in front of her. Two empty wooden chairs across the table, as if someone will join soon. No other people. No other people, no text, no logos. Extreme negative space in the center and the upper part of the frame: calm, empty space for text. Earthy palette of beige, warm brown wood and muted natural tones. Slow-life aesthetic, vertical 9:16, high resolution, 1080x1920 or larger, 35mm lens. Slightly underexposed by 10-15%, subtle dark cinematic color grading, muted and dimmed natural lighting, soft natural vignette, optimized for white text overlay. The earthy tones remain warm but slightly deepened for a premium look. --ar 9:16 --style raw --v 6.1
```

## Agent 7 · Copywriter
- **Variante:** story
**Caption:**

Werbung 🤍

Sticker (Fragen-Sticker auf Slide 3): So beginnt mein Tag: …

## Agent 8 · SEO Specialist
- **Eingewebte Keywords:** So beginnt mein Tag
- **Hashtags:** keine (die Caption enthält keinen Hashtag)
- **5 Suchphrasen für Bio und Alt-Text:**
  1. Kinderschuhe gebunden, die eigenen Schnürsenkel offen
  2. Mama-Morgen im Mental Load
  3. alle versorgt, nur die Mama nicht
  4. Community für Mütter in derselben Lage
  5. Wie geht es dir als Mama wirklich?

## Agent 9 · Platform Optimizer (CapCut)
**Allgemein:** Sicherheitsrand mittlere 60 %, nur sanftes Fade (0,5 s), keine zusätzliche Abdunkelung in CapCut. Slide-Design „ohne“ (keine Karte, Text direkt auf dem Foto), auf allen 3 Slides gleich. Alle Texte in einer Farbe: Creme #F5EFE6 (ist der Hintergrund hinter dem Text hell, auf allen Slides einheitlich Dunkelbraun #2F2620; bei unruhigem Hintergrund Creme mit weichem, randlosem dunklem Schleier hinter dem Textblock, Kontrast mindestens 3:1).

| Einblendung | Timing | Schrift |
|---|---|---|
| Slide 1 Hook („07:20 Uhr. Kinderschuhe gebunden, deine Schnürsenkel offen.“) | 0,0-5,0 s | Playfair Display Bold, Creme #F5EFE6 (bei hellem Hintergrund Dunkelbraun #2F2620), zentriert, ohne Schatten |
| Slide 1 Erklärtext („Alle sind versorgt. …“ / „Und vielleicht kennst du das Gefühl, das dann bleibt:“) | 0,0-5,0 s | Montserrat Italic, ca. 60 % der Hook-Grösse, #F5EFE6; die Brückenzeile mit „:“ auf eigener Zeile, kleiner Abstand davor |
| Slide 2 Hook („Du sorgst für alle und merkst erst unterwegs, dass du selbst noch gar nicht angekommen bist.“) | 5,0-10,0 s | Playfair Display Bold, Creme #F5EFE6, zentriert, ohne Schatten |
| Slide 2 Frage („Wann hat dich zuletzt jemand gefragt, wie es dir geht?“) | 5,0-10,0 s | Montserrat Italic, ca. 60 % der Hook-Grösse, #F5EFE6; auf eigener Zeile, kleiner Abstand davor |
| Slide 3 Einstieg („Du bist nicht allein mit diesem Morgen. In der Community, die ich selbst nutze, teilen Frauen kleine Anfänge.“) | 10,0-15,0 s | Playfair Display Bold, Creme #F5EFE6, zentriert, ohne Schatten |
| Slide 3 Einzelfall („Eine Frau schrieb nach ihrer ersten Woche, wie stolz sie auf ihren neuen Kanal ist.“) | 10,0-15,0 s | Montserrat Italic, ca. 60 % der Hook-Grösse, #F5EFE6; eigener Absatz, kleiner Abstand davor |
| Slide 3 Kennzeichnung („Geteilt mit Erlaubnis · Einzelfall, kein Ergebnisversprechen“) | 10,0-15,0 s | Montserrat Regular, klein, ca. 40 % der Hook-Grösse, #F5EFE6; direkt unter dem Einzelfall, gut lesbar, nicht versteckt |
| Slide 3 CTA („Wie beginnt dein Tag? Folge mir, wenn du solche kleinen Anfänge mitverfolgen möchtest.“) | 10,0-15,0 s | Montserrat Italic, ca. 60 % der Hook-Grösse, #F5EFE6; auf eigener Zeile, kleiner Abstand davor; Fragen-Sticker darunter |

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
✅ Spiegel-Hook ohne Zitat, mit Trigger
✅ Nurture korrekt: kein Pitch/Keyword/Manychat, Community-Frage am Ende
✅ Caption-Variante und Länge stimmen
✅ Abdunkelungs-Formeln wörtlich, Bild-Formel vor den Parametern, Video-Formel am Ende
✅ Wochen-Pool: Medien-IDs angegeben, Karussell mit zwei verschiedenen Fotos
✅ CapCut-Vorgaben vollständig (Schrift, Farbe, Fade, Sicherheitsrand, keine Abdunkelung)
✅ Keine Einkommens-, Zeit- oder Mitgliederzahlen, keine nicht belegbaren Versprechen

Sprache Wort für Wort geprüft: ja
- Slide 3 (neu, von Pamina) Wort für Wort gelesen: grammatisch vollständig, keine Sprachfehler, unverändert übernommen.
- Interne Kommentare unter Slide 3 an die neue Lage angepasst: echter, anonymer Einzelfall mit Erlaubnis (Quelle medien/erfolge/verwendet/IMG_6116.jpg, nur als Text, ohne Zahlen, Namen, Website), Schluss = Einladung zum Folgen statt Info-Video.
- CapCut-Tabelle Slide 3 an den neuen Text angepasst (Einstieg, Einzelfall, Kennzeichnungszeile klein ca. 40 %, CTA mit Folgen-Einladung).
- Einzelfall korrekt gekennzeichnet („Geteilt mit Erlaubnis · Einzelfall, kein Ergebnisversprechen“), keine Zahlen, nie als Paminas Ergebnis. Nurture ohne START, ohne Link, ohne Info-Video.
- WARN (forbidden-names.txt leer) akzeptiert: manuell kein Ersteller- oder Kursname gefunden.
- Frühere Korrekturen: Slide 3 „Wie sieht dein Morgen aus?“ → „Wie beginnt dein Tag?“; Sticker „So beginnt mein Tag: …“, SEO-Keyword angeglichen; Alt-Text-Phrase 5 gekürzt.

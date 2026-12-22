# Automatische Antworten auf START und ABEND (seit 10.12.2026 eigenes Skript)

**Stand 10.12.2026:** Die Meta Business Suite bietet für dieses Konto keine Stichwort- und Kommentar-Automationen an
(„wegen regionaler Datenschutzregeln“ nur Begrüssung, Abwesenheit, unbeantwortete Nachrichten). Die frühere
START-Automation war deshalb nie aktiv. Stattdessen verschickt `scripts/antworten.py` diese Texte über die eigene
Meta-App (Probemodus ohne `--senden`). Gedächtnis: Supabase-Tabelle `auto_replies` (`sql/auto_replies.sql`).
Kommentare: private Nachricht, höchstens 7 Tage nach dem Kommentar. Nachrichten/Story-Antworten: höchstens 24 Stunden.
Stichwort zählt, wenn der Text nur aus dem Wort besteht („Start!“, „abend 🙏“) oder es in GROSSBUCHSTABEN vorkommt.
Die Links stehen nur in `.env` bzw. als GitHub-Secret (`ANTWORT_LINK_START`, `ANTWORT_LINK_ABEND`), nie im Repo.
Signatur (seit 20.11.2026): Begrüssung „Hallo 🌿“, Schluss „Auf mehr Zeit für dich.“ / „Deine Pamina 🤍“ – zwei verschiedene Emojis, nie die Taube.

## Nachricht (DM und Story-Antwort)

Hallo 🌿

Kurz vorab: Diese Nachricht kommt automatisch, damit du nicht warten musst.

Schön, dass du dich meldest. Ich war anfangs selbst total planlos.

In diesem kostenlosen Info-Video wird die Strategie erklärt, mit der ich mir gerade mein eigenes digitales Projekt aufbaue, ganz ohne eigene Produkte. Schritt für Schritt, auch für Anfängerinnen:

👉 [DEIN LINK ZUM INFO-VIDEO]

Kurz zur Transparenz: Das ist ein Affiliate-Link, ich erhalte ggf. eine Provision. Für dich bleibt es kostenlos.

Schau es dir in Ruhe an. Und wenn du Fragen hast, schreib mir einfach, ich antworte dir persönlich.

Auf mehr Zeit für dich.
Deine Pamina 🤍

## Nachricht (Kommentar → DM)

Hallo 🌿

Danke für deinen Kommentar. Diese Nachricht kommt automatisch, damit du nicht warten musst.

Ich war anfangs selbst total planlos. In diesem kostenlosen Info-Video wird die Strategie erklärt, mit der ich mir gerade mein eigenes digitales Projekt aufbaue, ganz ohne eigene Produkte. Schritt für Schritt, auch für Anfängerinnen:

👉 [DEIN LINK ZUM INFO-VIDEO]

Kurz zur Transparenz: Das ist ein Affiliate-Link, ich erhalte ggf. eine Provision. Für dich bleibt es kostenlos.

Auf mehr Zeit für dich.
Deine Pamina 🤍

---

# Zweite Automation: Gratis-Heft „7 Abende, 7 Sätze“ (seit 05.12.2026)

Zweck: Geschenk für die Community (Community-Aufbau zuerst). Kein Verkauf in der DM – der Workshop steht auf der letzten Seite des Hefts („Schreib mir START“).
Verschickt wie START über `scripts/antworten.py`.
PDF: `Claude outputs/7-abende-7-saetze.pdf` (10 Seiten), online in Google Drive („Jeder mit dem Link“), Link in `ANTWORT_LINK_ABEND`.

## Nachricht (DM und Story-Antwort)

Hallo 🌿

Wie schön, dass du dir ein paar ruhige Abende schenken möchtest. Diese Nachricht kommt automatisch, damit du nicht warten musst.

Hier ist mein kleines Heft „7 Abende, 7 Sätze“, für die Momente, in denen die Kinder schlafen und der Kopf trotzdem weiterläuft:

👉 [DEIN LINK ZUM PDF]

Du musst nichts nachholen. Wenn ein Abend nicht klappt, nimm einfach den nächsten. Und wenn du magst, druck es aus und leg es neben dein Bett.

Ich würde mich freuen, wenn du mir nach ein paar Abenden schreibst, welcher Satz bei dir geblieben ist.

Auf mehr Zeit für dich.
Deine Pamina 🤍

## Nachricht (Kommentar → DM)

Hallo 🌿

Danke für deinen Kommentar. Diese Nachricht kommt automatisch, damit du nicht warten musst.

Hier ist mein kleines Heft „7 Abende, 7 Sätze“, sieben kurze Pausen für den Kopf, wenn das Haus still ist:

👉 [DEIN LINK ZUM PDF]

Wenn ein Abend nicht klappt, nimm einfach den nächsten. Und wenn du magst, schreib mir, welcher Satz bei dir hängen geblieben ist.

Auf mehr Zeit für dich.
Deine Pamina 🤍

---

# Öffentliche Antwort unter dem Kommentar

Nach der privaten Nachricht antwortet `scripts/antworten.py` zusätzlich sichtbar unter dem START- bzw. ABEND-Kommentar,
damit die Frau weiss, wo sie nachschauen muss (wer nicht folgt, findet die Nachricht unter „Nachrichtenanfragen“).
Die Texte wechseln der Reihe nach, nie zweimal hintereinander derselbe. Kein Link, kein Kursname, kein Stichwort.
Braucht im Meta-Schlüssel die Berechtigung instagram_manage_comments. Eine Zeile = ein Text.

## Antworten

- Ist unterwegs 🤍 Schau auch in deine Nachrichtenanfragen.
- Hab dir geschrieben 🌿 Falls du nichts siehst: bei den Anfragen nachschauen.
- Gern 🤍 Die Nachricht ist bei dir, manchmal versteckt sie sich unter den Anfragen.
- Schön, dass du da bist 🌿 Ich hab dir eine Nachricht geschickt.
- Ist in deinem Postfach 🤍 Wenn du mir nicht folgst, liegt sie bei den Anfragen.
- Danke dir 🌿 Schau in deine Nachrichten, auch bei den Anfragen.

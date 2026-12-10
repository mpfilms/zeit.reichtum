-- Gedächtnis der automatischen Antworten (scripts/antworten.py). Einmal im Supabase SQL Editor ausführen.
-- key = "c:<Kommentar-ID>" oder "m:<Nachrichten-ID>"; der Primärschlüssel verhindert eine zweite Antwort.
create table if not exists public.auto_replies (
  key         text        primary key,
  keyword     text        not null check (keyword in ('START','ABEND')),
  kind        text        not null check (kind in ('kommentar','dm')),
  target      text,
  result      jsonb       not null default '{}',
  created_at  timestamptz not null default now()
);
-- Zeilen-Sicherheit an, ohne Regeln: nur der geheime Schlüssel kommt an die Tabelle.
alter table public.auto_replies enable row level security;

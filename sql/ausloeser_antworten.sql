-- Auslöser für die automatischen Antworten auf START/ABEND (einmal im Supabase SQL Editor ausführen).
--
-- Startet alle 10 Minuten den GitHub-Workflow .github/workflows/antworten.yml (scripts/antworten.py --senden --anonym).
-- Nutzt denselben GitHub-Schlüssel wie sql/ausloeser_pg_cron.sql (Vault: github_dispatch_token), darum zuerst jene Datei.
-- Doppelte Antworten sind ausgeschlossen: antworten.py merkt sich jede beantwortete Anfrage in der Tabelle auto_replies.

create or replace function public.antworten_dispatch()
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  tok text;
begin
  select decrypted_secret into tok from vault.decrypted_secrets where name = 'github_dispatch_token';
  if tok is null then
    raise warning 'github_dispatch_token fehlt im Vault';
    return;
  end if;
  perform net.http_post(
    url     := 'https://api.github.com/repos/mpfilms/zeit.reichtum/actions/workflows/antworten.yml/dispatches',
    headers := jsonb_build_object(
                 'Authorization', 'Bearer ' || tok,
                 'Accept', 'application/vnd.github+json',
                 'X-GitHub-Api-Version', '2022-11-28',
                 'User-Agent', 'zeit-reichtum-supabase',
                 'Content-Type', 'application/json'),
    body    := '{"ref":"main"}'::jsonb
  );
end;
$$;
revoke all on function public.antworten_dispatch() from public, anon, authenticated;

select cron.schedule('zr-antworten-dispatch', '*/10 * * * *', 'select public.antworten_dispatch()');

-- Kontrolle:  select status_code, created from net._http_response order by created desc limit 5;   -- 204 = angenommen
-- Abschalten: select cron.unschedule('zr-antworten-dispatch');

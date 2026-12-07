#!/usr/bin/env python3
"""Instagram-Insights von @zeit.reichtum lesen (nur lesen, nichts posten).

    python3 scripts/insights.py            # Konto, alle Beiträge mit Kennzahlen, Konto-Werte der letzten 28 Tage

Schreibt data/private/insights/<Datum>.json (privat, nicht im Repo) und gibt eine Übersicht aus.
Braucht IG_USER_ID und META_SYSTEM_TOKEN in .env und beim Systemnutzer die Berechtigung instagram_manage_insights.
Story-Insights liefert Meta nur 24 Stunden lang; ältere Storys fehlen deshalb. Gibt nie einen Schlüssel aus.
"""
import datetime
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish  # noqa: E402

ROOT = publish.ROOT
REEL_METRICS = ["reach", "views", "saved", "shares", "total_interactions", "ig_reels_avg_watch_time",
                "ig_reels_video_view_total_time"]
FEED_METRICS = ["reach", "views", "saved", "shares", "total_interactions"]


def safe(fn, *a, **k):
    try:
        return fn(*a, **k), None
    except publish.Fehler as e:
        return None, str(e)


def media_insights(mid, kind, token):
    metrics = REEL_METRICS if kind == "REELS" else FEED_METRICS
    out, err = {}, None
    d, err = safe(publish.graph, "GET", f"{mid}/insights", token, metric=",".join(metrics))
    if d is None:  # einzeln versuchen, falls eine Kennzahl für diesen Typ nicht erlaubt ist
        for m in metrics:
            d1, _ = safe(publish.graph, "GET", f"{mid}/insights", token, metric=m)
            if d1:
                for x in d1.get("data", []):
                    out[x["name"]] = (x.get("values") or [{}])[0].get("value", x.get("total_value", {}).get("value"))
        return out, (err if not out else None)
    for x in d.get("data", []):
        out[x["name"]] = (x.get("values") or [{}])[0].get("value", x.get("total_value", {}).get("value"))
    return out, None


def main():
    env = publish.ENV
    ig, token = env.get("IG_USER_ID"), env.get("META_SYSTEM_TOKEN")
    if not ig or not token:
        sys.exit("IG_USER_ID oder META_SYSTEM_TOKEN fehlt in .env")
    res = {"abgerufen": datetime.datetime.now().isoformat(timespec="minutes")}
    acc, err = safe(publish.graph, "GET", ig, token,
                    fields="username,followers_count,follows_count,media_count")
    res["konto"], res["konto_fehler"] = acc, err

    media, cursor = [], None
    for _ in range(10):
        params = dict(fields="id,caption,media_type,media_product_type,timestamp,like_count,comments_count,permalink",
                      limit=50)
        if cursor:
            params["after"] = cursor
        d, err = safe(publish.graph, "GET", f"{ig}/media", token, **params)
        if not d:
            res["media_fehler"] = err
            break
        media += d.get("data", [])
        cursor = (d.get("paging") or {}).get("cursors", {}).get("after")
        if not (d.get("paging") or {}).get("next"):
            break
    for m in media:
        kind = m.get("media_product_type") or m.get("media_type")
        m["insights"], m["insights_fehler"] = media_insights(m["id"], kind, token)
    res["beitraege"] = media

    since = int((datetime.datetime.now() - datetime.timedelta(days=28)).timestamp())
    until = int(datetime.datetime.now().timestamp())
    konto = {}
    for metric in ("reach", "views", "profile_views", "accounts_engaged", "total_interactions", "follows_and_unfollows",
                   "website_clicks", "profile_links_taps"):
        d, err = safe(publish.graph, "GET", f"{ig}/insights", token, metric=metric, period="day",
                      metric_type="total_value", since=since, until=until)
        konto[metric] = (d["data"][0].get("total_value") if d and d.get("data") else {"fehler": err})
    d, err = safe(publish.graph, "GET", f"{ig}/insights", token, metric="follower_count", period="day",
                  since=since, until=until)
    konto["follower_count_taeglich"] = d["data"][0].get("values") if d and d.get("data") else {"fehler": err}
    res["konto_28_tage"] = konto

    out = ROOT / "data" / "private" / "insights" / f"{datetime.date.today().isoformat()}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

    a = res.get("konto") or {}
    print(f"Konto: @{a.get('username')}  Follower {a.get('followers_count')}  folgt {a.get('follows_count')}  "
          f"Beiträge {a.get('media_count')}" if a else f"Konto: FEHLER {res['konto_fehler']}")
    print(f"{len(media)} Beiträge geladen → {out.relative_to(ROOT)}")
    for m in sorted(media, key=lambda x: x["timestamp"]):
        i = m.get("insights") or {}
        cap = (m.get("caption") or "").replace("Werbung 🤍", "").strip().split("\n")[0][:60]
        print(f"{m['timestamp'][:10]} {m.get('media_product_type', ''):6} reach {i.get('reach', '-'):>5} "
              f"views {i.get('views', '-'):>5} likes {m.get('like_count', '-'):>3} kom {m.get('comments_count', '-'):>2} "
              f"save {i.get('saved', '-'):>3} share {i.get('shares', '-'):>3} "
              f"watch {i.get('ig_reels_avg_watch_time', '-')}  {cap}"
              + (f"  FEHLER {m['insights_fehler'][:80]}" if m.get("insights_fehler") else ""))
    for k, v in konto.items():
        print(f"28 Tage {k}: {json.dumps(v, ensure_ascii=False)[:300]}")


if __name__ == "__main__":
    main()

"""Fetch a match and its timeline from the Riot API (Match-V5), cached as JSON in data/riot/."""
import json
import time

import requests

from vodreview.settings import settings

ROUTING = {"NA1": "americas"}  # platform (match ID prefix) -> regional API host


def _get(url):
    key = settings().riot_api_key
    if not key:
        raise RuntimeError("RIOT_API_KEY missing: add it to .env")
    headers = {"X-Riot-Token": key, "User-Agent": "vodreview"}
    for _ in range(3):
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 429:  # rate limited: wait as long as Riot asks
            time.sleep(int(r.headers.get("Retry-After", 5)))
            continue
        if r.status_code in (401, 403):
            raise RuntimeError("Riot API refused the key (dev keys expire every 24 h): update .env")
        r.raise_for_status()
        return r.json()
    raise RuntimeError("Riot API still rate limited after 3 tries")


def _cached(match_id, kind, url):
    cache = settings().data_dir / "riot"
    path = cache / f"{match_id}_{kind}.json"
    if path.exists():
        return json.loads(path.read_text())
    data = _get(url)
    cache.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))
    return data


def _match_url(match_id):
    platform = match_id.split("_")[0]
    return f"https://{ROUTING[platform]}.api.riotgames.com/lol/match/v5/matches/{match_id}"


def get_match(match_id):
    return _cached(match_id, "match", _match_url(match_id))


def get_timeline(match_id):
    return _cached(match_id, "timeline", _match_url(match_id) + "/timeline")

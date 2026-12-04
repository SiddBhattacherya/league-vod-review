"""What a champion's abilities do, from Riot's Data Dragon (public, no key), so the coach knows that e.g.
Garen's E is a damage spin and his W the defensive one. Downloaded once per champion, cached in data/ddragon/."""
import json
import re
from pathlib import Path

import requests

CACHE_DIR = Path(__file__).resolve().parents[2] / "data" / "ddragon"
BASE = "https://ddragon.leagueoflegends.com"
MAX_CHARS = 300  # per ability: enough to say what it does


def clean(text):
    """Data Dragon descriptions can contain HTML (<br>, <font ...>): plain text, trimmed."""
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= MAX_CHARS else text[:MAX_CHARS].rsplit(" ", 1)[0] + "..."


def parse_abilities(champion_json, champion):
    """{'passive': 'Perseverance: ...', 'Q': 'Decisive Strike: ...', ...} from a Data Dragon champion file."""
    c = champion_json["data"][champion]
    out = {"passive": f"{c['passive']['name']}: {clean(c['passive']['description'])}"}
    for key, spell in zip("QWER", c["spells"]):
        out[key] = f"{spell['name']}: {clean(spell['description'])}"
    return out


def abilities(champion):
    """What the champion's passive and Q/W/E/R do (champion = Riot's championName, e.g. 'MasterYi')."""
    path = CACHE_DIR / f"{champion}.json"
    if not path.exists():
        version = requests.get(f"{BASE}/api/versions.json", timeout=20).json()[0]  # newest patch first
        r = requests.get(f"{BASE}/cdn/{version}/data/en_US/champion/{champion}.json", timeout=20)
        r.raise_for_status()
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        path.write_text(r.text, encoding="utf-8")
    return parse_abilities(json.loads(path.read_text(encoding="utf-8")), champion)

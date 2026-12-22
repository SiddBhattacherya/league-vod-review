"""Riot's Data Dragon (public, no key): what each champion's abilities do (so the coach knows that e.g. Garen's E
is a damage spin and his W the defensive one) and item prices. Each file is downloaded once, cached in data/ddragon/."""
import json
import re
from pathlib import Path

import requests

CACHE_DIR = Path(__file__).resolve().parents[3] / "data" / "ddragon"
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


def cached(name, url):
    """A Data Dragon JSON file, downloaded from url() the first time and read from data/ddragon/ after that."""
    path = CACHE_DIR / name
    if not path.exists():
        r = requests.get(url(), timeout=20)
        r.raise_for_status()
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        path.write_text(r.text, encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))


def abilities(champion):
    """What the champion's passive and Q/W/E/R do (champion = Riot's championName, e.g. 'MasterYi')."""
    def url():
        version = requests.get(f"{BASE}/api/versions.json", timeout=20).json()[0]  # newest patch first
        return f"{BASE}/cdn/{version}/data/en_US/champion/{champion}.json"
    return parse_abilities(cached(f"{champion}.json", url), champion)


def version_for(match):
    """The Data Dragon version for the match's patch: gameVersion '16.23.715.1234' -> '16.23.1'."""
    major, minor = match["info"]["gameVersion"].split(".")[:2]
    return f"{major}.{minor}.1"


def item_prices(version):
    """{item_id: total cost} from Data Dragon's item list for that patch."""
    items = cached(f"items_{version}.json", lambda: f"{BASE}/cdn/{version}/data/en_US/item.json")["data"]
    return {int(i): item["gold"]["total"] for i, item in items.items()}

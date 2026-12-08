"""Each player's items, level and gold at a moment, rebuilt from the Riot timeline (item events have exact times),
with item prices from Data Dragon for the match's patch."""
import json
from pathlib import Path

import requests

CACHE_DIR = Path(__file__).resolve().parents[2] / "data" / "ddragon"
BASE = "https://ddragon.leagueoflegends.com"


def ddragon_version(match):
    """The Data Dragon version for the match's patch: gameVersion '16.23.715.1234' -> '16.23.1'."""
    major, minor = match["info"]["gameVersion"].split(".")[:2]
    return f"{major}.{minor}.1"


def item_prices(version):
    """{item_id: total cost} from Data Dragon's item list for that patch (downloaded once, cached in data/ddragon/)."""
    path = CACHE_DIR / f"items_{version}.json"
    if not path.exists():
        r = requests.get(f"{BASE}/cdn/{version}/data/en_US/item.json", timeout=20)
        r.raise_for_status()
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        path.write_text(r.text, encoding="utf-8")
    items = json.loads(path.read_text(encoding="utf-8"))["data"]
    return {int(i): item["gold"]["total"] for i, item in items.items()}


def player_events(timeline, participant_id, game_s):
    """The player's timeline events up to game_s, in order."""
    return [e for f in timeline["info"]["frames"] for e in f["events"]
            if e.get("participantId") == participant_id and e["timestamp"] / 1000 <= game_s]


def inventory(events):
    """Item ids held after these events: bought, minus sold / used up / built into something bigger, undos reversed."""
    held = []
    for e in events:
        if e["type"] == "ITEM_PURCHASED":
            held.append(e["itemId"])
        elif e["type"] in ("ITEM_SOLD", "ITEM_DESTROYED") and e["itemId"] in held:
            held.remove(e["itemId"])
        elif e["type"] == "ITEM_UNDO":
            if e["beforeId"] in held:  # an undone purchase: beforeId = the item, afterId = 0
                held.remove(e["beforeId"])
            if e["afterId"]:  # an undone sale: the item comes back
                held.append(e["afterId"])
    return held


def total_gold(timeline, participant_id, game_s):
    """Gold earned so far, in between Riot's once-a-minute readings."""
    points = [(f["timestamp"] / 1000, f["participantFrames"][str(participant_id)]["totalGold"])
              for f in timeline["info"]["frames"]]
    for (t0, a), (t1, b) in zip(points, points[1:]):
        if t0 <= game_s <= t1:
            return round(a + (b - a) * (game_s - t0) / (t1 - t0))
    return points[-1][1]


def loadout(match, timeline, champion, game_s, prices):
    """{champion, level, items (most expensive first), items_worth, total_gold} for one player at game_s."""
    p = next(p for p in match["info"]["participants"] if p["championName"] == champion)
    events = player_events(timeline, p["participantId"], game_s)
    items = sorted(inventory(events), key=lambda i: -prices.get(i, 0))
    return {"champion": champion,
            "level": max([e["level"] for e in events if e["type"] == "LEVEL_UP"], default=1),
            "items": items,
            "items_worth": sum(prices.get(i, 0) for i in items),
            "total_gold": total_gold(timeline, p["participantId"], game_s)}

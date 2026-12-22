"""Items rebuilt from timeline events."""
from vodreview.riot.items import inventory, loadout, total_gold

EVENTS = [
    {"type": "ITEM_PURCHASED", "itemId": 1055, "timestamp": 0},      # Doran's Blade
    {"type": "ITEM_PURCHASED", "itemId": 2003, "timestamp": 0},      # potion...
    {"type": "ITEM_DESTROYED", "itemId": 2003, "timestamp": 90000},  # ...drunk
    {"type": "ITEM_PURCHASED", "itemId": 1036, "timestamp": 300000},
    {"type": "ITEM_UNDO", "beforeId": 1036, "afterId": 0, "timestamp": 301000},  # bought by mistake, undone
    {"type": "ITEM_SOLD", "itemId": 1055, "timestamp": 1500000},
    {"type": "ITEM_UNDO", "beforeId": 0, "afterId": 1055, "timestamp": 1501000},  # sale undone: it's back
]


def test_inventory_follows_buys_sells_and_undos():
    assert inventory(EVENTS) == [1055]


TIMELINE = {"info": {"frames": [
    {"timestamp": 0, "events": [], "participantFrames": {"1": {"totalGold": 500}}},
    {"timestamp": 60000, "events": [{"type": "ITEM_PURCHASED", "itemId": 1055, "timestamp": 30000, "participantId": 1},
                                    {"type": "LEVEL_UP", "level": 2, "timestamp": 50000, "participantId": 1}],
     "participantFrames": {"1": {"totalGold": 1100}}},
    {"timestamp": 120000, "events": [{"type": "ITEM_PURCHASED", "itemId": 3071, "timestamp": 70000, "participantId": 1}],
     "participantFrames": {"1": {"totalGold": 1700}}},
]}}
MATCH = {"info": {"participants": [{"championName": "Garen", "participantId": 1}]}}


def test_total_gold_between_minutes():
    assert total_gold(TIMELINE, 1, 90) == 1400


def test_loadout_at_a_moment():
    prices = {1055: 450, 3071: 3000}
    assert loadout(MATCH, TIMELINE, "Garen", 60, prices) == {
        "champion": "Garen", "level": 2, "items": [1055], "items_worth": 450, "total_gold": 1100}
    assert loadout(MATCH, TIMELINE, "Garen", 100, prices)["items"] == [3071, 1055]  # most expensive first

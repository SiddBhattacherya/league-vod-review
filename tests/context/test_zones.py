from vodreview.context.zones import zone, zones_at


def test_zone():
    assert zone(13566, 5951) == "bot"     # Yi pushing bot at 26:00
    assert zone(5100, 13247) == "top"     # Yi pushing top at 40:00
    assert zone(7604, 7698) == "mid"
    assert zone(14340, 14390) == "base"   # Kog'Maw in red fountain
    assert zone(9000, 5000) == "jungle"


def test_split_push_at_26_min(game2):
    zones = zones_at(*game2, 26 * 60 + 15)  # Yi took the bot inner tower at 26:15
    assert zones["MasterYi"] == "bot"
    assert [c for c, z in zones.items() if z == "mid"] == [
        "Camille", "Yasuo", "Caitlyn", "Lux", "Garen", "Sett", "Katarina", "Soraka"]

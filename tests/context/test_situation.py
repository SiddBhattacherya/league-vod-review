from vodreview.context.situation import last_seen, seen_near, situation
from vodreview.riot.timeline import events, find_player


def test_situation_at_yi_tower(game2):
    match, timeline = game2
    s = situation(match, timeline, events(match, timeline), find_player(match, "Me#NA1"), 26 * 60 + 15)
    assert s["died_last_60s"] == {"Yasuo": 22, "Sett": 17, "Katarina": 11}  # the 4v4 fight mid just before
    assert s["in_base_5_min"] == ["KogMaw"]
    assert s["enemy_positions"]["MasterYi"] == "bot"


# a hand-made minimap track: Yi seen bot at 26:10-26:14, then lost in the fog
YI_BOT = (13500, 5900)
SEEN = {"MasterYi": [(1570.0, *YI_BOT), (1572.0, *YI_BOT), (1574.0, *YI_BOT)]}


def test_seen_near_and_last_seen():
    assert seen_near(SEEN, "MasterYi", 1575) == YI_BOT          # 1 s after the last sighting
    assert seen_near(SEEN, "MasterYi", 1590) is None            # 16 s later: too old to count
    assert seen_near(SEEN, "Camille", 1575) is None             # never seen
    assert last_seen(SEEN, "MasterYi", 1590) == 16
    assert last_seen(SEEN, "MasterYi", 1500) is None            # not seen yet at that point


def test_situation_uses_the_minimap(game2):
    match, timeline = game2
    me = find_player(match, "Me#NA1")
    seen = {"MasterYi": [(1575.0, 1000, 13500)]}  # pretend the minimap showed Yi top, not where Riot's minute says
    s = situation(match, timeline, events(match, timeline), me, 26 * 60 + 15, seen=seen)
    assert s["enemy_positions"]["MasterYi"] == "top" and s["positions_from_minimap"] == ["MasterYi"]
    assert s["map_positions"]["MasterYi"] == [1000, 13500]  # the minimap's coordinates, for the map in the UI
    assert s["enemy_last_seen_s"]["MasterYi"] == 0 and s["enemy_last_seen_s"]["Camille"] is None
    without = situation(match, timeline, events(match, timeline), me, 26 * 60 + 15)
    assert without["enemy_positions"]["MasterYi"] == "bot" and without["enemy_last_seen_s"] == {}

from vodreview.economy import gold_spikes
from vodreview.timeline import events, find_player
from vodreview.tower_context import tower_context


def test_yi_split_push_tower(game2):
    match, timeline = game2
    ev = events(match, timeline)
    me = find_player(match, "Me#NA1")
    lost = next(e for e in ev if e.kind == "tower" and int(e.time_s) == 26 * 60 + 15)
    c = tower_context(match, timeline, ev, me, lost, gold_spikes(match, timeline, 100))
    assert (c["structure"], c["taken_by"], c["helpers"]) == ("bot inner tower", "MasterYi", [])
    assert c["enemy_positions"]["MasterYi"] == "bot"
    assert sorted(z for z in c["enemy_positions"].values()) == ["bot", "mid", "mid", "mid", "mid"]
    assert c["in_base_5_min"] == ["KogMaw"]
    assert c["you"]["position"] == "mid"
    assert c["enemy_gold_spike"]["from"] == "25:00"

from vodreview.context.economy import gold_spikes
from vodreview.riot.timeline import events, find_player
from vodreview.context.towers import tower_context


def test_yi_split_push_tower(game2):
    match, timeline = game2
    ev = events(match, timeline)
    me = find_player(match, "Me#NA1")
    lost = next(e for e in ev if e.kind == "tower" and int(e.time_s) == 26 * 60 + 15)
    c = tower_context(match, timeline, ev, me, lost, gold_spikes(match, timeline, 100))
    assert (c["structure"], c["taken_by"], c["helpers"]) == ("bot inner tower", "MasterYi", [])
    assert c["enemy_gold_spike"]["from"] == "25:00"
    s = c["situation"]
    assert sorted(z for z in s["enemy_positions"].values()) == ["bot", "mid", "mid", "mid", "mid"]
    assert s["you"]["cs"] > 0 and s["your_team_positions"]["Garen"] == "mid"

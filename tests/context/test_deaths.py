from vodreview.context.deaths import death_context
from vodreview.riot.timeline import deaths, events, find_player


def test_first_death_context(game2):
    match, timeline = game2
    ev = events(match, timeline)
    f = death_context(match, timeline, ev, find_player(match, "Me#NA1"), deaths(ev, "Garen")[0])
    assert (f["game_time"], f["killer"], f["assists"]) == ("11:51", "Camille", [])
    assert f["lane_opponent"] == {"champion": "Camille", "level": 8, "total_gold": 2590}
    s = f["situation"]
    assert {k: s["you"][k] for k in ("level", "total_gold", "unspent_gold")} == \
        {"level": 10, "total_gold": 4784, "unspent_gold": 434}
    assert s["team_gold"]["yours"] - s["team_gold"]["enemy"] == 3481
    assert s["nearby_events"][0] == "11:10 Lux (enemy team) killed Soraka"
    assert any("grubs" in e for e in s["nearby_events"])  # Yi was top side just before

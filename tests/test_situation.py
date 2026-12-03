from vodreview.situation import situation
from vodreview.timeline import events, find_player


def test_situation_at_yi_tower(game2):
    match, timeline = game2
    s = situation(match, timeline, events(match, timeline), find_player(match, "Me#NA1"), 26 * 60 + 15)
    assert s["died_last_60s"] == {"Yasuo": 22, "Sett": 17, "Katarina": 11}  # the 4v4 fight mid just before
    assert s["in_base_5_min"] == ["KogMaw"]
    assert s["enemy_positions"]["MasterYi"] == "bot"

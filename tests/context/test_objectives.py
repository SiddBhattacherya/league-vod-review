from vodreview.context.objectives import dragon_count, objective_context
from vodreview.riot.timeline import events, find_player


def test_enemy_baron_too_far(game2):
    match, timeline = game2
    ev = events(match, timeline)
    me = find_player(match, "Me#NA1")
    baron = next(e for e in ev if e.kind == "baron" and e.team == 100)  # Yi's baron at 44:08
    c = objective_context(match, timeline, ev, me, baron)
    assert (c["ours"], c["taken_by"]) == (False, "MasterYi")
    one_min = {champ: rows[1]["distance"] for champ, rows in c["your_team_distance"].items()}
    assert min(one_min.values()) > 9000  # nobody within 9000 units a minute before


def test_dragon_count(game2):
    match, timeline = game2
    ev = events(match, timeline)
    assert dragon_count(ev, find_player(match, "Me#NA1"), 41 * 60) == {"yours": 3, "enemy": 3}


def test_distance_uses_the_minimap(game2):
    match, timeline = game2
    ev = events(match, timeline)
    me = find_player(match, "Me#NA1")
    baron = next(e for e in ev if e.kind == "baron" and e.team == 100)
    seen = {"Garen": [(baron.time_s - 60, *baron.position)]}  # pretend Garen stood in the pit a minute before
    c = objective_context(match, timeline, ev, me, baron, seen)
    one_min = c["your_team_distance"]["Garen"][1]
    assert (one_min["distance"], one_min["source"]) == (0, "minimap")
    assert c["your_team_distance"]["Sett"][1]["source"] == "minute"

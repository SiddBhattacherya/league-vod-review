import json
from pathlib import Path

from vodreview.death_context import death_context
from vodreview.timeline import deaths, events, find_player

FIXTURES = Path(__file__).parent / "fixtures" / "riot"


def test_first_death_context():
    load = lambda kind: json.loads((FIXTURES / f"NA1_5690104142_{kind}.json").read_text())
    match, timeline = load("match"), load("timeline")
    ev = events(match, timeline)
    f = death_context(match, timeline, ev, find_player(match, "Me#NA1"), deaths(ev, "Garen")[0])
    assert (f["game_time"], f["killer"], f["assists"]) == ("11:51", "Camille", [])
    assert f["you"] == {"level": 10, "total_gold": 4784, "unspent_gold": 434}
    assert f["lane_opponent"] == {"champion": "Camille", "level": 8, "total_gold": 2590}
    assert f["team_gold_lead"] == 3481
    assert f["nearby_events"][0] == "11:10 Lux (enemy team) killed Soraka"
    assert any("grubs" in e for e in f["nearby_events"])  # Yi was top side just before

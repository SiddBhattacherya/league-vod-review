import json
from pathlib import Path

import pytest

from vodreview.timeline import deaths, events, find_player

FIXTURES = Path(__file__).parent / "fixtures" / "riot"


@pytest.fixture(scope="module")
def game2():
    load = lambda kind: json.loads((FIXTURES / f"NA1_5690104142_{kind}.json").read_text())
    return load("match"), load("timeline")


def test_find_player(game2):
    match, _ = game2
    assert find_player(match, "me#na1")["championName"] == "Garen"
    with pytest.raises(ValueError):
        find_player(match, "Nobody#NA1")


def test_garen_deaths(game2):
    d = deaths(events(*game2), "Garen")
    assert [int(e.time_s) for e in d] == [711, 874, 1357, 1856, 2020, 2492, 2665, 2742]
    assert (d[0].killer, d[0].assists) == ("Camille", ())
    assert (d[-1].killer, d[-1].assists) == ("Lux", ("Camille", "Yasuo", "Caitlyn"))
    assert all(e.team == 100 for e in d)  # Garen is red (200), so blue gets the kills


def test_objectives(game2):
    ev = events(*game2)
    barons = [(int(e.time_s), e.team) for e in ev if e.kind == "baron"]
    assert barons == [(1815, 200), (2263, 200), (2648, 100)]
    first_dragon = next(e for e in ev if e.kind == "dragon")
    assert (first_dragon.victim, first_dragon.team) == ("HEXTECH_DRAGON", 200)


def test_building_names(game2):
    b = [(int(e.time_s), e.team, e.victim) for e in events(*game2) if e.kind in ("tower", "inhibitor")]
    assert b[:2] == [(853, 200, "top outer tower"), (860, 100, "bot outer tower")]
    assert (1977, 200, "mid inhibitor") in b

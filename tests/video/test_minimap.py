import json
from pathlib import Path

import cv2
import numpy as np
import pytest

from vodreview.video.minimap import (find_icons, fit_map, identify, learn_icons, pair_with_riot, riot_positions,
                               teams)
from vodreview.riot.timeline import find_player

FIXTURES = Path(__file__).parents[1] / "fixtures" / "minimap"
NEAR_PX = 4  # a candidate this close to a labelled icon's centre counts as finding it

# champion icons visible in each crop (not hidden under another icon), labelled by eye: (team, x, y)
VISIBLE = {
    300: [("ally", 278, 241), ("ally", 187, 96), ("ally", 185, 137), ("ally", 61, 57), ("enemy", 48, 66)],
    690: [("ally", 290, 178), ("ally", 168, 149), ("ally", 303, 54), ("enemy", 292, 234), ("enemy", 32, 93)],
    1000: [("ally", 248, 83), ("ally", 156, 56), ("ally", 67, 169), ("enemy", 182, 161), ("enemy", 38, 172)],
    1547: [("ally", 181, 139), ("ally", 164, 167), ("enemy", 289, 191), ("enemy", 153, 168)],  # Yi bot, fight mid
    1800: [("ally", 116, 98), ("ally", 221, 98), ("ally", 262, 268)],
    2315: [("ally", 144, 179), ("ally", 76, 242), ("ally", 107, 213)],
}


@pytest.mark.parametrize("second", VISIBLE)
def test_every_visible_icon_is_a_candidate(second):
    found = find_icons(cv2.imread(str(FIXTURES / f"{second}.png")))
    for team, x, y in VISIBLE[second]:
        assert any(t == team and abs(fx - x) <= NEAR_PX and abs(fy - y) <= NEAR_PX for t, fx, fy, _ in found), \
            f"{team} icon at ({x}, {y}) not found at {second}s"


def test_few_extra_candidates():
    """Extras (map icons that look like rings) are fine here, step 2 drops them; but not a flood of them."""
    for second, icons in VISIBLE.items():
        found = find_icons(cv2.imread(str(FIXTURES / f"{second}.png")))
        assert len(found) - len(icons) <= 5, f"{len(found)} candidates for {len(icons)} icons at {second}s"


# --- step 2: learning the map conversion and each champion's icon from Riot's minute positions ---

@pytest.fixture(scope="module")
def minutes(game2):
    """(samples, team_of): the minimap at each minute mark with its candidates and Riot positions."""
    match, timeline = game2
    data = np.load(FIXTURES / "minutes.npz")
    frames = timeline["info"]["frames"]
    samples = [(minimap, [tuple(c) for c in cands], riot_positions(match, frames[i]))
               for minimap, cands, i in zip(data["minimaps"], json.loads(str(data["candidates"])), data["frame_index"])]
    return samples, teams(match, find_player(match, "Me#NA1"))


def test_fit_map(minutes):
    samples, team_of = minutes
    fit = fit_map(samples, team_of)
    assert abs(fit.ax - 0.0207) < 0.0005 and abs(fit.ay + 0.0207) < 0.0005  # same scale both ways: the map is square
    errors = [np.hypot(*np.subtract(fit.to_pixel(rx, ry), (x, y)))
              for _, _, x, y, rx, ry in pair_with_riot(samples, fit, team_of, 6)]
    assert np.median(errors) <= 3.5


def test_identify_held_out(minutes):
    """Learn icons from even minutes, name the icons of odd minutes."""
    samples, team_of = minutes
    fit = fit_map(samples, team_of)
    icons = learn_icons(samples[::2], fit, team_of)
    pairs = pair_with_riot(samples[1::2], fit, team_of, 6)
    named = [identify(minimap, [(team_of[champ], x, y, 1.0)], icons, team_of) for champ, minimap, x, y, _, _ in pairs]
    correct = sum(bool(n) and n[0][0] == champ for n, (champ, *_) in zip(named, pairs))
    assert correct / len(pairs) >= 0.9, f"{correct}/{len(pairs)}"


def test_map_icon_rejected(minutes):
    """The round structure icon near (283, 40) is a ring candidate, but no champion."""
    samples, team_of = minutes
    fit = fit_map(samples, team_of)
    icons = learn_icons(samples, fit, team_of)
    checked = 0
    for minimap, candidates, _ in samples:
        structure = [c for c in candidates if abs(c[1] - 283) <= 2 and abs(c[2] - 40) <= 2]
        if structure:
            checked += 1
            assert identify(minimap, structure, icons, team_of) == []
    assert checked > 0

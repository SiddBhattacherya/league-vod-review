import csv
from pathlib import Path

import cv2
import pytest

from vodreview.video.hud import SLOTS, read_slot

FIXTURES = Path(__file__).parents[1] / "fixtures" / "cooldowns"
with open(FIXTURES / "labels.csv") as f:
    ROWS = list(csv.DictReader(f))


def expected(label):
    return float(label) if label[0].isdigit() else label  # '13' -> 13.0, 'ready' stays 'ready'


@pytest.mark.parametrize("row", ROWS, ids=lambda r: r["file"])
def test_slots(row):
    """Every slot in frames the templates never saw: seconds left, ready, cc or unavailable."""
    frame = cv2.imread(str(FIXTURES / row["file"]))
    assert {s: read_slot(frame, s) for s in SLOTS} == {s: expected(row[s]) for s in SLOTS}


def test_states():
    frame = lambda name: cv2.imread(str(FIXTURES / name))
    assert read_slot(frame("2650.4.png"), "R") == "cc"     # crowd-controlled just before dying
    assert read_slot(frame("859.5.png"), "R") == "ready"   # died with ult up

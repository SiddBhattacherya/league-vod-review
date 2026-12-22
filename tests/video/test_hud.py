import csv
from pathlib import Path

import cv2
import numpy as np
import pytest

from vodreview.video.hud import read_hp, read_timer

FIXTURE_DIR = Path(__file__).parents[1] / "fixtures" / "hud"

with open(FIXTURE_DIR / "labels.csv") as f:
    CASES = list(csv.DictReader(f))


def load(name):
    frame = cv2.imread(str(FIXTURE_DIR / name))
    assert frame is not None, f"missing fixture {name}"
    return frame


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["file"])
def test_read_timer(case):
    minutes, seconds = case["timer"].split(":")
    assert read_timer(load(case["file"])) == int(minutes) * 60 + int(seconds)


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["file"])
def test_read_hp(case):
    current, maximum = case["hp"].split("/")
    assert read_hp(load(case["file"])) == (int(current), int(maximum))


def test_blank_frame_reads_nothing():
    frame = np.zeros((1080, 1920, 3), np.uint8)
    assert read_timer(frame) is None
    assert read_hp(frame) is None

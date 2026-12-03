# (x1, y1, x2, y2) in pixels, for 1920x1080 recordings.
# Text regions (hp_text, timer) leave ocr.MARGIN empty rows above and below the text.
import re

import cv2
import numpy as np

from vodreview.ocr import read_text

REGIONS = {
    "minimap": (1590, 750, 1900, 1060),
    "hp_bar": (748, 1042, 1064, 1053),
    "hp_text": (800, 1037, 1012, 1057),  # "2220 / 2220", centred in the HP bar
    "timer": (1855, 5, 1910, 25),  # "11:42", top right
}

HP_GREEN_LOW = np.array([45, 150, 50])
HP_GREEN_HIGH = np.array([75, 255, 255])

def crop(frame, region):
    x1, y1, x2, y2 = REGIONS[region]
    if x2 <= x1 or y2 <= y1:
        raise ValueError(f"Bad region {region}: {REGIONS[region]}")
    return frame[y1:y2, x1:x2]

def hp_mask(frame):
    """White where HP bar is green, black elsewhere."""
    hsv = cv2.cvtColor(crop(frame, "hp_bar"), cv2.COLOR_BGR2HSV)
    return cv2.inRange(hsv, HP_GREEN_LOW, HP_GREEN_HIGH)

def hp_percent(frame):
    """How full the HP bar is, 0 - 100, measured by how far right the green reaches."""
    mask = hp_mask(frame)
    green_cols = np.where(mask.mean(axis=0) > 127)[0] # coloumns that are mostly green 
    if len(green_cols) == 0:
        return 0.0
    return 100 * (green_cols.max() + 1) / mask.shape[1]

def read_timer(frame):
    """In-game clock in seconds ('11:42' -> 702), or None if it can't be read."""
    text = read_text(crop(frame, "timer"), "timer")
    match = re.fullmatch(r"(\d{1,2}):([0-5]\d)", text)
    if not match:
        return None
    return int(match[1]) * 60 + int(match[2])

def read_hp(frame):
    """(current, max) HP from the numbers on the HP bar ('2220 / 2220' -> (2220, 2220)), or None."""
    text = read_text(crop(frame, "hp_text"), "hp")
    match = re.fullmatch(r"(\d{1,5})/(\d{1,5})", text)
    if not match:
        return None
    current, maximum = int(match[1]), int(match[2])
    if current > maximum:  # misread
        return None
    return current, maximum

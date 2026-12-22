# (x1, y1, x2, y2) in pixels, for 1920x1080 recordings.
# Text regions (hp_text, timer) leave ocr.MARGIN empty rows above and below the text.
import re

import cv2
import numpy as np

from vodreview.video.ocr import read_text

REGIONS = {
    "minimap": (1590, 750, 1900, 1060),
    "hp_bar": (748, 1042, 1064, 1053),
    "hp_text": (800, 1037, 1012, 1057),  # "2220 / 2220", centred in the HP bar
    "timer": (1855, 5, 1910, 25),  # "11:42", top right
}

# the six ability/summoner slots: (x1, y1, x2, y2) of the icon. Q W E R are 40 px, the summoners D F are 28 px
SLOTS = {"Q": (786, 982, 826, 1022), "W": (837, 982, 877, 1022), "E": (888, 982, 928, 1022),
         "R": (939, 982, 979, 1022), "D": (996, 982, 1024, 1010), "F": (1035, 982, 1063, 1010)}
# the rows the cooldown number sits in (plus ocr.MARGIN above and below), per font
COOLDOWN_TEXT = {"big": (994, 1011), "small": (988, 1004)}  # big = Q W E R, small = summoners
READY_BRIGHTNESS = 130  # ready icons are full colour (150+); cooldown/greyed/CC'd ones are dark (<=105)
CC_RED = 0.15  # share of strong red pixels: the red figure drawn while you're crowd-controlled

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

def slot_font(slot):
    return "small" if slot in "DF" else "big"

def read_slot(frame, slot):
    """Seconds left on a slot's cooldown, or 'ready', 'cc' (crowd-controlled: can't cast) or 'unavailable' (greyed out)."""
    x1, y1, x2, y2 = SLOTS[slot]
    ty1, ty2 = COOLDOWN_TEXT[slot_font(slot)]
    text = read_text(frame[ty1:ty2, x1:x2], f"cooldown_{slot_font(slot)}")
    if re.fullmatch(r"\d+(\.\d)?", text):
        return float(text)  # the white number: on cooldown
    hsv = cv2.cvtColor(frame[y1 + 4:y2 - 4, x1 + 4:x2 - 4], cv2.COLOR_BGR2HSV)  # inside the gold frame
    if hsv[..., 2].mean() >= READY_BRIGHTNESS:
        return "ready"
    # red sits at both ends of OpenCV's 0-180 hue scale
    red = ((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 150) & (hsv[..., 2] > 120)
    return "cc" if red.mean() >= CC_RED else "unavailable"

def read_cooldowns(frame):
    """{'Q': 3.0, 'W': 'ready', ..., 'F': 'cc'} for all six slots."""
    return {slot: read_slot(frame, slot) for slot in SLOTS}

# (x1, y1, x2, y2) in pixels, for 1920x1080 recordings
import cv2
import numpy as np

REGIONS = {
    "minimap": (1590, 750, 1900, 1060),
    "hp_bar": (748, 1042, 1064, 1053),
    "timer": (1860, 0, 1900, 25),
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
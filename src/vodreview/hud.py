# (x1, y1, x2, y2) in pixels, for 1920x1080 recordings
REGIONS = {
    "minimap": (1590, 750, 1900, 1060),
    "hp_bar": (740, 1040, 1070, 1055),
    "timer": (1860, 0, 1900, 25),
}


def crop(frame, region):
    x1, y1, x2, y2 = REGIONS[region]
    if x2 <= x1 or y2 <= y1:
        raise ValueError(f"Bad region {region}: {REGIONS[region]}")
    return frame[y1:y2, x1:x2]
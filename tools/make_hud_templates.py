"""Build the HUD digit templates and the HUD test fixtures from hand-labelled game-2 frames.

  templates: src/vodreview/video/templates/<font>/<char>.png  (made from TEMPLATE_FRAMES)
  fixtures:  tests/fixtures/hud/<frame>.png + labels.csv  (made from TEST_FRAMES)

Template and test frames are different, so the tests check frames the templates never saw.
Fixtures are full 1920x1080 frames with everything except the HUD text blacked out, which keeps
each PNG small while the code under test still gets a normal full frame.

Usage: python tools/make_hud_templates.py [--frames data/frames_garen]
"""

import argparse
import csv
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

from vodreview.video.hud import REGIONS, crop
from vodreview.video.ocr import FILE_NAMES, TEMPLATE_DIR, text_image

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_DIR = ROOT / "tests" / "fixtures" / "hud"

# video second -> (timer, HP text), read by eye from data/frames_garen/<second>.jpg
LABELS = {
    "0030": ("00:42", "810/810"),
    "0100": ("01:52", "199/891"),
    "0310": ("05:22", "1149/1448"),
    "0360": ("06:12", "764/1545"),
    "0420": ("07:12", "1333/1646"),
    "0540": ("09:12", "1378/1751"),
    "0690": ("11:42", "2220/2220"),
    "0960": ("16:13", "2454/2454"),
    "1020": ("17:13", "2022/2575"),
    "1100": ("18:33", "2575/2575"),
    "1140": ("19:13", "2700/2700"),
    "1350": ("22:43", "0/2961"),
    "1500": ("25:13", "2961/2961"),
    "1560": ("26:13", "1905/3097"),
    "1620": ("27:13", "753/3097"),
    "1700": ("28:33", "3585/3585"),
    "1840": ("30:53", "2021/3618"),
    "2000": ("33:33", "2810/3618"),
    "2160": ("36:13", "1671/4268"),
    "2220": ("37:13", "2144/4268"),
    "2300": ("38:33", "3968/3968"),
    "2400": ("40:13", "694/3968"),
    "2480": ("41:33", "0/3968"),
    "2650": ("44:23", "3719/4268"),
    "2730": ("45:43", "0/4268"),
}
TEMPLATE_FRAMES = ["0030", "0310", "0420", "0540", "0690", "0960", "1100", "1140", "1500", "1700", "2300"]
TEST_FRAMES = [f for f in LABELS if f not in TEMPLATE_FRAMES]
FONTS = {"timer": "timer", "hp": "hp_text"}  # font name -> HUD region it appears in
TEXT_THRESHOLD = 140  # whiteness above this counts as text when cutting glyphs apart
DIGIT_W = 7  # typical width of one digit (px) without padding


def cut_glyphs(region_crop):
    """Split a crop into characters at empty columns: [(x0, x1)], each padded by 1 px.

    Touching digits come out as one wide run ("22" is ~14 px); those are split into equal parts,
    since every digit in the HUD font is about DIGIT_W wide.
    """
    is_text = (text_image(region_crop) > TEXT_THRESHOLD).any(axis=0)
    runs, x = [], 0
    while x < len(is_text):
        if is_text[x]:
            x0 = x
            while x < len(is_text) and is_text[x]:
                x += 1
            runs.append((x0, x))
        else:
            x += 1
    glyphs = []
    for x0, x1 in runs:
        n = max(1, round((x1 - x0) / DIGIT_W))
        edges = np.linspace(x0, x1, n + 1).round().astype(int)
        for a, b in zip(edges, edges[1:]):
            glyphs.append((max(0, a - 1), min(len(is_text), b + 1)))
    return glyphs


def make_templates(frames_dir):
    for font, region in FONTS.items():
        examples = {}  # char -> [glyph images]
        for name in TEMPLATE_FRAMES:
            text = LABELS[name][0 if font == "timer" else 1]
            region_crop = crop(cv2.imread(str(frames_dir / f"{name}.jpg")), region)
            glyphs = cut_glyphs(region_crop)
            if len(glyphs) != len(text):  # cut went wrong (e.g. a split in the wrong place): skip
                print(f"  skip {name} {font}: {len(glyphs)} glyphs for '{text}'")
                continue
            for ch, (x0, x1) in zip(text, glyphs):
                examples.setdefault(ch, []).append(text_image(region_crop)[:, x0:x1])

        out = TEMPLATE_DIR / font
        out.mkdir(parents=True, exist_ok=True)
        for ch, imgs in sorted(examples.items()):
            width = Counter(i.shape[1] for i in imgs).most_common(1)[0][0]  # ignore odd-sized cuts
            same = [i for i in imgs if i.shape[1] == width]
            template = np.mean(same, axis=0).round().astype(np.uint8)  # average out JPEG noise
            cv2.imwrite(str(out / f"{FILE_NAMES.get(ch, ch)}.png"), template)
        print(f"{font}: {''.join(sorted(examples))} -> {out}")


def make_fixtures(frames_dir):
    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in TEST_FRAMES:
        frame = cv2.imread(str(frames_dir / f"{name}.jpg"))
        fixture = np.zeros_like(frame)
        for region in FONTS.values():
            x1, y1, x2, y2 = REGIONS[region]
            fixture[y1:y2, x1:x2] = frame[y1:y2, x1:x2]
        cv2.imwrite(str(FIXTURE_DIR / f"{name}.png"), fixture)
        rows.append([f"{name}.png", *LABELS[name]])
    with open(FIXTURE_DIR / "labels.csv", "w", newline="") as f:
        csv.writer(f).writerows([["file", "timer", "hp"], *rows])
    print(f"{len(rows)} fixtures -> {FIXTURE_DIR}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", type=Path, default=ROOT / "data" / "frames_garen")
    args = parser.parse_args()
    make_templates(args.frames)
    make_fixtures(args.frames)

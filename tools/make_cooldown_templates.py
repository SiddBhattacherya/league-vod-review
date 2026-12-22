"""Build the cooldown digit templates and the cooldown test fixtures from hand-labelled game-2 frames.

  templates: src/vodreview/video/templates/cooldown_big/  (Q W E R numbers)
             src/vodreview/video/templates/cooldown_small/ (summoner numbers)
  fixtures:  tests/fixtures/cooldowns/<video second>.png + labels.csv

Like make_hud_templates.py, but frames come straight from the video (the moments just before
deaths fall between whole seconds), and every slot is labelled: seconds left, or ready / cc / unavailable.
Template and test frames are different, so the tests check frames the templates never saw.

Usage: python tools/make_cooldown_templates.py [--video C:/leagueVods/garen_top_NA1_5690104142.mp4]
"""

import argparse
import csv
from collections import Counter
from pathlib import Path

import cv2
import numpy as np

from vodreview.video.hud import COOLDOWN_TEXT, SLOTS, slot_font
from vodreview.video.ocr import FILE_NAMES, TEMPLATE_DIR, text_image

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_DIR = ROOT / "tests" / "fixtures" / "cooldowns"
VIDEO = Path("C:/leagueVods/garen_top_NA1_5690104142.mp4")

# video second -> Q W E R D F, read by eye. A number = seconds left on the cooldown.
LABELS = {
    400.0: ("ready", "17", "3", "110", "177", "84"),
    560.0: ("3", "5", "ready", "94", "17", "ready"),
    696.6: ("0.5", "13", "2", "93", "176", "ready"),   # 2 s before death 1
    830.0: ("ready", "ready", "5", "ready", "43", "ready"),
    859.5: ("3", "13", "5", "ready", "14", "ready"),   # death 2: ult and Flash up
    1180.0: ("2", "ready", "3", "ready", "ready", "ready"),
    1342.0: ("3", "3", "ready", "68", "176", "296"),
    1360.0: ("unavailable", "unavailable", "unavailable", "50", "158", "278"),  # dead
    1650.0: ("7", "ready", "ready", "46", "ready", "ready"),
    1840.6: ("4", "6", "ready", "ready", "61", "177"),
    1900.0: ("unavailable", "unavailable", "unavailable", "unavailable", "1", "118"),  # dead
    2005.2: ("7", "0.2", "5", "70", "115", "12"),
    2100.0: ("ready", "ready", "ready", "ready", "20", "ready"),
    2350.0: ("6", "ready", "ready", "ready", "12", "126"),
    2477.5: ("5", "5", "ready", "ready", "96", "ready"),
    2550.0: ("ready", "ready", "ready", "ready", "23", "ready"),
    2650.4: ("3", "10", "cc", "cc", "ready", "cc"),     # crowd-controlled before death 7
    2727.5: ("2", "cc", "3", "cc", "ready", "cc"),
}
TEMPLATE_FRAMES = [400.0, 560.0, 696.6, 830.0, 1342.0, 1360.0, 1900.0, 2005.2, 2100.0, 2350.0]
TEST_FRAMES = [t for t in LABELS if t not in TEMPLATE_FRAMES]
TEXT_THRESHOLD = 140  # whiteness above this counts as text when cutting glyphs apart


def read_frames(video, times):
    cap = cv2.VideoCapture(str(video))
    frames = {}
    for t in times:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, frame = cap.read()
        if not ok:
            raise RuntimeError(f"can't read {video} at {t}s")
        frames[t] = frame
    cap.release()
    return frames


def text_crop(frame, slot):
    x1, _, x2, _ = SLOTS[slot]
    y1, y2 = COOLDOWN_TEXT[slot_font(slot)]
    return frame[y1:y2, x1:x2]


def cut_glyphs(img):
    """Split a text image into characters at empty columns: [(x0, x1)], each padded by 1 px."""
    is_text = (img > TEXT_THRESHOLD).any(axis=0)
    glyphs, x = [], 0
    while x < len(is_text):
        if is_text[x]:
            x0 = x
            while x < len(is_text) and is_text[x]:
                x += 1
            glyphs.append((max(0, x0 - 1), min(len(is_text), x + 1)))
        else:
            x += 1
    return glyphs


def make_templates(frames):
    examples = {"big": {}, "small": {}}  # font -> char -> [glyph images]
    for t in TEMPLATE_FRAMES:
        for slot, label in zip(SLOTS, LABELS[t]):
            if not label[0].isdigit():
                continue  # no number on this slot
            img = text_image(text_crop(frames[t], slot))
            glyphs = cut_glyphs(img)
            if len(glyphs) != len(label):  # e.g. a '1' split in two: skip this one
                print(f"  skip {t} {slot}: {len(glyphs)} glyphs for '{label}'")
                continue
            for ch, (x0, x1) in zip(label, glyphs):
                examples[slot_font(slot)].setdefault(ch, []).append(img[:, x0:x1])

    for font, chars in examples.items():
        out = TEMPLATE_DIR / f"cooldown_{font}"
        out.mkdir(parents=True, exist_ok=True)
        for ch, imgs in sorted(chars.items()):
            width = Counter(i.shape[1] for i in imgs).most_common(1)[0][0]  # ignore odd-sized cuts
            template = np.mean([i for i in imgs if i.shape[1] == width], axis=0).round().astype(np.uint8)
            cv2.imwrite(str(out / f"{FILE_NAMES.get(ch, ch)}.png"), template)
        print(f"cooldown_{font}: {''.join(sorted(chars))} -> {out}")


def make_fixtures(frames):
    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for t in TEST_FRAMES:
        fixture = np.zeros_like(frames[t])  # black except the six slots, to keep the PNG small
        for x1, y1, x2, y2 in SLOTS.values():
            fixture[y1:y2, x1:x2] = frames[t][y1:y2, x1:x2]
        name = f"{t:g}.png"
        cv2.imwrite(str(FIXTURE_DIR / name), fixture)
        rows.append([name, *LABELS[t]])
    with open(FIXTURE_DIR / "labels.csv", "w", newline="") as f:
        csv.writer(f).writerows([["file", *SLOTS], *rows])
    print(f"{len(rows)} fixtures -> {FIXTURE_DIR}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", type=Path, default=VIDEO)
    args = parser.parse_args()
    frames = read_frames(args.video, LABELS)
    make_templates(frames)
    make_fixtures(frames)

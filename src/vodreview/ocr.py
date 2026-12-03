"""Read short strings of digits from the HUD by template matching.

The HUD always draws numbers in the same font at the same size, so we don't need a general OCR
model. We keep one small image ("template") per character and slide each one across the crop
with cv2.matchTemplate. Wherever a template matches well, that character is there.
"""

from functools import cache
from pathlib import Path

import cv2
import numpy as np

TEMPLATE_DIR = Path(__file__).parent / "templates"
FILE_NAMES = {":": "colon", "/": "slash", ".": "dot"}  # characters that can't (or shouldn't) be file names
MIN_SCORE = 0.7  # how well a template must match (1.0 = perfect)
MIN_BRIGHTNESS = 150  # HUD text is near-white; fainter shapes are never text
MAX_OVERLAP = 2  # px two neighbouring characters may overlap (the templates have 1 px padding)
MARGIN = 3  # empty rows above and below the text in every HUD text region


def whiteness(img):
    """How white each pixel is (0-255): the darkest of its three channels.

    White text scores high. The green/red HP bar, gold icons and the dark background score low,
    so the text looks the same whatever is behind it.
    """
    return img.min(axis=2)


def text_image(crop):
    """Whiteness of a HUD text crop, with vertical lines that cross the text removed.

    Every text region has MARGIN empty rows above and below the text. Something bright in both
    margins is a line running through the text (e.g. the tick at the edge of the HP fill), not
    text, so each column's margin brightness is subtracted from the whole column.
    """
    img = whiteness(crop).astype(np.float32)
    line = np.minimum(img[:MARGIN].max(axis=0), img[-MARGIN:].max(axis=0))
    return np.clip(img - line, 0, 255)


@cache
def load_templates(font):
    """{character: template image} for one font folder, e.g. 'timer' or 'hp'."""
    names = {name: ch for ch, name in FILE_NAMES.items()}  # 'colon' -> ':'
    templates = {}
    for path in sorted((TEMPLATE_DIR / font).glob("*.png")):
        ch = names.get(path.stem, path.stem)
        templates[ch] = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    if not templates:
        raise FileNotFoundError(f"No templates in {TEMPLATE_DIR / font}")
    return templates


def read_text(crop, font, min_score=MIN_SCORE):
    """The characters in a HUD crop, left to right, e.g. '11:42'. Returns '' if nothing matches.

    The crop must be exactly as tall as the templates, so templates only slide sideways.
    """
    img = text_image(crop)
    candidates = []  # (score, x, width, character)
    for ch, tpl in load_templates(font).items():
        scores = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)[0]  # one score per x position
        for x in np.flatnonzero(scores >= min_score):
            # the score ignores brightness, so also require real (bright) text under the template
            if img[:, x : x + tpl.shape[1]].max() >= MIN_BRIGHTNESS:
                candidates.append((float(scores[x]), int(x), tpl.shape[1], ch))

    # Keep the best matches first; drop any weaker match that overlaps one we already kept.
    # (A '1' can match inside a '4', but the '4' itself matches better.)
    kept = []
    for score, x, w, ch in sorted(candidates, reverse=True):
        if all(x + w - MAX_OVERLAP <= kx or kx + kw - MAX_OVERLAP <= x for _, kx, kw, _ in kept):
            kept.append((score, x, w, ch))
    return "".join(ch for _, _, _, ch in sorted(kept, key=lambda k: k[1]))

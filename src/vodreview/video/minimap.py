"""Champion icons on the minimap.

1. find_icons: candidate icons, by their team-coloured ring. Every champion is drawn as a ~22 px portrait
   inside a ring: light blue for your team, red for the enemy (relative to you, whichever side you're on).
   Some map icons (inhibitors, ward timers) also look like rings.
2. fit_map / learn_icons: with Riot's once-a-minute positions as the teacher, learn the pixel <-> map
   conversion and each champion's icon for this game (whatever skin). identify then names candidates,
   and drops the map icons that matched no champion.
3. track: do that for every second of the video -> where each champion was seen, in map coordinates.
"""
from dataclasses import dataclass

import cv2
import numpy as np

from vodreview.video.hud import crop

RING_R = (11, 14)        # the ring sits 11-13 px from the icon's centre
PORTRAIT_R = 8           # the portrait inside: not ring-coloured
MIN_SCORE = 0.4          # generous on purpose: better a few extra candidates than a missed champion
SAME_ICON_PX = 14        # two candidates closer than this are the same icon


def annulus(r0, r1):
    """A kernel averaging the pixels between radius r0 and r1 (a filled disc when r0 = 0)."""
    size = 2 * r1 + 1
    yy, xx = np.mgrid[:size, :size] - r1
    d = np.hypot(xx, yy)
    k = ((d >= r0) & (d < r1)).astype(np.float32)
    return k / k.sum()


RING, PORTRAIT = annulus(*RING_R), annulus(0, PORTRAIT_R)


def ring_colours(minimap):
    """{'ally': mask, 'enemy': mask}: 1 where a pixel has that team's ring colour."""
    h, s, v = cv2.split(cv2.cvtColor(minimap, cv2.COLOR_BGR2HSV))
    enemy = ((h < 10) | (h > 170)) & (s > 110) & (v > 110)  # red (both ends of OpenCV's hue scale)
    ally = (h >= 95) & (h <= 120) & (s > 50) & (v > 130)    # light blue
    return {"ally": ally.astype(np.float32), "enemy": enemy.astype(np.float32)}


def find_icons(minimap):
    """Candidate champion icons in a minimap crop (hud.crop(frame, 'minimap')): [(team, x, y, score)],
    x/y = icon centre in minimap pixels. Icons hidden under another icon are not found."""
    found = []
    for team, mask in ring_colours(minimap).items():
        # high where there's ring colour at radius ~12 and not inside: a ring around a portrait
        score = cv2.filter2D(mask, -1, RING) - cv2.filter2D(mask, -1, PORTRAIT)
        while True:
            _, best, _, (x, y) = cv2.minMaxLoc(score)
            if best < MIN_SCORE:
                break
            found.append((team, x, y, round(float(best), 2)))
            cv2.circle(score, (x, y), SAME_ICON_PX, -1, -1)  # blank it out, so the next-best is another icon
    return found


ICON_R = 9           # portrait radius kept when cutting an icon (inside the ring)
PAIR_PX = (30, 20, 12, 8, 6)  # fitting: pair Riot positions with icons this close, tightening each round
MIN_MATCH = 0.5      # an icon matching no champion this well is left unidentified (a map icon, or overlap)

_yy, _xx = np.mgrid[-ICON_R:ICON_R + 1, -ICON_R:ICON_R + 1]
PORTRAIT_MASK = (np.hypot(_xx, _yy) <= ICON_R).astype(np.uint8)  # compare only the round portrait


@dataclass(frozen=True)
class MapFit:
    """Minimap pixels <-> map coordinates: px = ax*x + bx, py = ay*y + by (ay < 0: map y grows upward)."""
    ax: float
    bx: float
    ay: float
    by: float

    def to_pixel(self, x, y):
        return self.ax * x + self.bx, self.ay * y + self.by

    def to_map(self, px, py):
        return (px - self.bx) / self.ax, (py - self.by) / self.ay


def teams(match, me):
    """{champion: 'ally' | 'enemy'}, the way the minimap colours them."""
    return {p["championName"]: "ally" if p["teamId"] == me["teamId"] else "enemy" for p in match["info"]["participants"]}


def riot_positions(match, frame):
    """{champion: (x, y)} from one of Riot's per-minute timeline frames."""
    return {p["championName"]: (frame["participantFrames"][str(p["participantId"])]["position"]["x"],
                                frame["participantFrames"][str(p["participantId"])]["position"]["y"])
            for p in match["info"]["participants"]}


def cut_icon(minimap, x, y):
    """The portrait around (x, y) as a float image, or None if it runs off the minimap."""
    r = ICON_R
    if x < r or y < r or x + r >= minimap.shape[1] or y + r >= minimap.shape[0]:
        return None
    return minimap[y - r:y + r + 1, x - r:x + r + 1].astype(np.float32)


def pair_with_riot(samples, fit, team_of, max_px):
    """[(champion, minimap, x, y, riot_x, riot_y)]: at each minute mark, the candidate icon of the right team
    nearest each champion's Riot position, if within max_px. samples = [(minimap, candidates, {champ: (x, y)})]."""
    pairs = []
    for minimap, candidates, positions in samples:
        used = set()
        for champ, (x, y) in positions.items():
            px, py = fit.to_pixel(x, y)
            near = sorted((abs(cx - px) + abs(cy - py), cx, cy) for team, cx, cy, _ in candidates
                          if team == team_of[champ] and (cx, cy) not in used)
            if near and near[0][0] <= max_px:
                used.add(near[0][1:])
                pairs.append((champ, minimap, near[0][1], near[0][2], x, y))
    return pairs


def fit_map(samples, team_of):
    """Learn the pixel <-> map conversion: pair icons with Riot positions, fit a line per axis, re-pair
    with the better fit and a tighter radius, repeat. Starts from 'the map fills the minimap'."""
    fit = MapFit(0.0195, 12, -0.0195, 300)
    for max_px in PAIR_PX:
        p = np.array([(rx, ry, x, y) for _, _, x, y, rx, ry in pair_with_riot(samples, fit, team_of, max_px)], float)
        ax, bx = np.polyfit(p[:, 0], p[:, 2], 1)
        ay, by = np.polyfit(p[:, 1], p[:, 3], 1)
        fit = MapFit(float(ax), float(bx), float(ay), float(by))
    return fit


def learn_icons(samples, fit, team_of):
    """{champion: average portrait}: this game's icon for each champion (whatever skin), from the paired icons."""
    crops = {}
    for champ, minimap, x, y, _, _ in pair_with_riot(samples, fit, team_of, PAIR_PX[-1]):
        icon = cut_icon(minimap, x, y)
        if icon is not None:
            crops.setdefault(champ, []).append(icon)
    return {champ: np.mean(c, axis=0) for champ, c in crops.items()}


def name_icon(crop, team, icons, team_of):
    """(champion, score) for the team's learned icon that best matches a cut icon, or None if none matches well."""
    scores = {c: float(cv2.matchTemplate(crop, icon, cv2.TM_CCOEFF_NORMED, mask=PORTRAIT_MASK)[0, 0])
              for c, icon in icons.items() if team_of[c] == team}
    if not scores or max(scores.values()) < MIN_MATCH:
        return None
    best = max(scores, key=scores.get)
    return best, scores[best]


def identify(minimap, candidates, icons, team_of):
    """[(champion, x, y, score)] for candidates that look like one of their team's learned icons."""
    found = []
    for team, x, y, _ in candidates:
        crop = cut_icon(minimap, x, y)
        named = name_icon(crop, team, icons, team_of) if crop is not None else None
        if named:
            found.append((named[0], x, y, named[1]))
    return found


# --- step 3: tracking every champion through the whole video ---

TRACK_STEP_S = 1  # read the minimap this often (video seconds)


def read_minimaps(video_path, step_s=TRACK_STEP_S):
    """(video_s, minimap crop) every step_s seconds. Reads the video in order and skips the frames in between
    with grab(), which is faster than seeking for each sample."""
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    every = max(1, round(step_s * fps))
    i = 0
    while True:
        if i % every == 0:
            ok, frame = cap.read()
            if not ok:
                break
            yield i / fps, crop(frame, "minimap")
        elif not cap.grab():
            break
        i += 1
    cap.release()


def track(video_path, sync, match, timeline, me, step_s=TRACK_STEP_S):
    """Where each champion's icon was on the minimap: {champion: [(game_s, x, y), ...]} in map coordinates,
    one entry per sample they were seen in. Enemies only appear while visible (fog of war).

    One pass over the video: find candidate icons in every sample and keep their portraits; the samples
    nearest Riot's minute marks also teach the map conversion and each champion's icon. Then name them all."""
    team_of = teams(match, me)
    minutes = sorted(((sync.to_video(f["timestamp"] / 1000), f) for f in timeline["info"]["frames"]), key=lambda m: m[0])
    samples = []   # (minimap, candidates, riot positions) at the minute marks
    scanned = []   # (video_s, [(team, x, y, portrait or None)])
    for video_s, minimap in read_minimaps(video_path, step_s):
        candidates = find_icons(minimap)
        scanned.append((video_s, [(team, x, y, cut_icon(minimap, x, y)) for team, x, y, _ in candidates]))
        while minutes and minutes[0][0] < video_s - step_s / 2:
            minutes.pop(0)  # minute marks we've passed (or that fall before the recording starts)
        if minutes and abs(minutes[0][0] - video_s) <= step_s / 2:  # this sample is the one nearest a minute mark
            samples.append((minimap, candidates, riot_positions(match, minutes.pop(0)[1])))

    fit = fit_map(samples, team_of)
    icons = learn_icons(samples, fit, team_of)
    seen = {}
    for video_s, candidates in scanned:
        best = {}  # champion -> (score, x, y): if two candidates look like the same champion, keep the better
        for team, x, y, portrait in candidates:
            named = name_icon(portrait, team, icons, team_of) if portrait is not None else None
            if named and named[1] > best.get(named[0], (0,))[0]:
                best[named[0]] = (named[1], x, y)
        for champ, (_, x, y) in best.items():
            mx, my = fit.to_map(x, y)
            seen.setdefault(champ, []).append((round(sync.to_game(video_s), 1), round(mx), round(my)))
    return seen

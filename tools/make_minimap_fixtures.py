"""Minimap test fixtures from game 2, in tests/fixtures/minimap/:

  <video second>.png  minimap crops whose champion icons are labelled by eye in tests/test_minimap.py
  minutes.npz         the minimap at every Riot minute mark, black except around each candidate icon
                      (keeps the file small), with the candidates and the timeline frame index of each

Usage: python tools/make_minimap_fixtures.py [--video C:/leagueVods/garen_top_NA1_5690104142.mp4]
"""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from vodreview.video.hud import crop
from vodreview.video.minimap import find_icons
from vodreview.riot.api import get_timeline
from vodreview.video.sync import measure

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_DIR = ROOT / "tests" / "fixtures" / "minimap"
VIDEO = Path("C:/leagueVods/garen_top_NA1_5690104142.mp4")
MATCH_ID = "NA1_5690104142"
SECONDS = [300, 690, 1000, 1547, 1800, 2315]
KEEP_R = 15  # keep this many px around each candidate (the ring is at 11-13)


def read(cap, video_s):
    cap.set(cv2.CAP_PROP_POS_MSEC, video_s * 1000)
    ok, frame = cap.read()
    return crop(frame, "minimap") if ok else None


def labelled_crops(cap):
    for t in SECONDS:
        cv2.imwrite(str(FIXTURE_DIR / f"{t}.png"), read(cap, t))
    print(f"{len(SECONDS)} labelled crops -> {FIXTURE_DIR}")


def minute_samples(cap, video):
    sync = measure(video)
    minimaps, candidates, frame_index = [], [], []
    for i, f in enumerate(get_timeline(MATCH_ID)["info"]["frames"]):
        video_s = sync.to_video(f["timestamp"] / 1000)
        minimap = read(cap, video_s) if video_s >= 0 else None
        if minimap is None:
            continue
        found = find_icons(minimap)
        sparse = np.zeros_like(minimap)
        for _, x, y, _ in found:
            y0, x0 = max(0, y - KEEP_R), max(0, x - KEEP_R)
            sparse[y0:y + KEEP_R + 1, x0:x + KEEP_R + 1] = minimap[y0:y + KEEP_R + 1, x0:x + KEEP_R + 1]
        minimaps.append(sparse)
        candidates.append(found)
        frame_index.append(i)
    np.savez_compressed(FIXTURE_DIR / "minutes.npz", minimaps=np.array(minimaps),
                        candidates=json.dumps(candidates), frame_index=np.array(frame_index))
    print(f"{len(minimaps)} minute samples -> {FIXTURE_DIR / 'minutes.npz'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", type=Path, default=VIDEO)
    args = parser.parse_args()
    FIXTURE_DIR.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(args.video))
    labelled_crops(cap)
    minute_samples(cap, args.video)

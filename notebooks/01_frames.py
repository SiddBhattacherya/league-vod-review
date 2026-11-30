# %% Setup: imports, paths, VideoInfo, HUD regions, open the video
import shutil
from dataclasses import dataclass
from pathlib import Path

import cv2
import matplotlib.pyplot as plt

from vodreview.vod import VideoInfo
from vodreview.hud import REGIONS, crop

PROJECT_ROOT = Path("C:/Code/leagueVodReview")
FRAMES_DIR = PROJECT_ROOT / "data" / "frames"
VOD_PATH = Path("C:/leagueVods/test_vod_zed_mid.mp4")

cap = cv2.VideoCapture(str(VOD_PATH))
if not cap.isOpened():
    raise FileNotFoundError(f"Could not open video: {VOD_PATH}")

info = VideoInfo.from_capture(cap)
print(info)
print(f"{info.duration_s:.1f}s")

# %% Extract a frame every 10 seconds into FRAMES_DIR
shutil.rmtree(FRAMES_DIR, ignore_errors=True)
FRAMES_DIR.mkdir(parents=True, exist_ok=True)

for t in range(0, int(info.duration_s), 10):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, frame = cap.read()
    if not ok:
        break
    cv2.imwrite(str(FRAMES_DIR / f"frame_{t:04d}.png"), frame)

print(f"Saved {len(list(FRAMES_DIR.glob('*.png')))} frames")

# %% Test the HUD crops on a saved frame
frame = cv2.imread(str(FRAMES_DIR / "frame_1700.png"))
if frame is None:
    raise FileNotFoundError("Could not load frame")

fig, axes = plt.subplots(1, len(REGIONS), figsize=(15, 4))
for ax, region in zip(axes, REGIONS):
    ax.imshow(cv2.cvtColor(crop(frame, region), cv2.COLOR_BGR2RGB))
    ax.set_title(region)
    ax.axis("off")
plt.show()

# %% Close the video when done
cap.release()

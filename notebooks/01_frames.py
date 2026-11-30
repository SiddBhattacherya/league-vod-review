# %% Setup: imports, paths, VideoInfo, HUD regions, open the video
import shutil
from dataclasses import dataclass
from pathlib import Path

import cv2
import matplotlib.pyplot as plt

PROJECT_ROOT = Path("C:/Code/leagueVodReview")
FRAMES_DIR = PROJECT_ROOT / "data" / "frames"
VOD_PATH = Path("C:/leagueVods/test_vod_zed_mid.mp4")


@dataclass(frozen=True)
class VideoInfo:
    fps: float
    frame_count: int
    width: int
    height: int

    @property
    def duration_s(self) -> float:
        return self.frame_count / self.fps

    @classmethod
    def from_capture(cls, cap) -> "VideoInfo":
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        return cls(fps=fps, frame_count=frame_count, width=width, height=height)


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

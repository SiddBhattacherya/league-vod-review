# %%
import cv2
from pathlib import Path
import matplotlib.pyplot as plt
from dataclasses import dataclass
VOD_PATH = Path("C:/leagueVods/EUW1_8060685599.mp4")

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

def seconds_to_frames(video_info: VideoInfo, seconds: int):
    return video_info.fps * seconds

cap = cv2.VideoCapture(VOD_PATH)
info = VideoInfo.from_capture(cap)
duration = info.duration_s
print(info)
print(duration)

frames = []
increments = seconds_to_frames(info, 10)
out_dir = Path("data/frames")
out_dir.mkdir(parents=True, exist_ok=True)
for t in range(0, int(info.duration_s), 10):
    set, frame = cap.read(cv2.CAP_PROP_POS_FRAMES)
    if set:
        out_path = out_dir / f"frame_{t:04d}.png"
        cv2.imwrite(str(out_path), frame)
    cap.set(cv2.CAP_PROP_POS_MSEC, t*1000)

if not cap.isOpened():
    print("Error: Could not open video file.")
else:
    print("Video File Opened!")

cap.release()

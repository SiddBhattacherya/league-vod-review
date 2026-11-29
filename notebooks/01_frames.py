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
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        return cls(fps=fps, frame_count=frame_count, width=width, height=height)

cap = cv2.VideoCapture(VOD_PATH)
info = VideoInfo.from_capture(cap)
duration = info.duration_s
print(info)
print(duration)

if not cap.isOpened():
    print("Error: Could not open video file.")
else:
    print("Video File Opened!")

ret, frame = cap.read()

if ret:
    plt.imshow(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    plt.axis("off")
    plt.show()
else:
    print("Error: Could not read the frame.")

cap.release()

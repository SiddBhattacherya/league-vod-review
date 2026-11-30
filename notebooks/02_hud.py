from vodreview.hud import REGIONS, crop
import cv2
from pathlib import Path
from vodreview.display import show, show_row

PROJECT_ROOT = Path("C:/Code/leagueVodReview")
FRAMES_DIR = PROJECT_ROOT / "data" / "frames"

frames = { "full_hp": "0070", "half_hp" : "0130", "low_hp": "0210"}
hp_bar_crops = []
for frame in frames.values():
    curr_frame = cv2.imread(str(FRAMES_DIR / f"frame_{frame}.png"))
    if curr_frame is not None:
        hp_bar_crops.append(crop(curr_frame, "hp_bar"))
    else:
        raise FileNotFoundError("file not found ", curr_frame)

show_row(hp_bar_crops, titles=list(frames))

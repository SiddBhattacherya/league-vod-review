from vodreview.hud import REGIONS, crop, hp_mask, hp_percent
import cv2
from pathlib import Path
from vodreview.display import show, show_row

PROJECT_ROOT = Path("C:/Code/leagueVodReview")
FRAMES_DIR = PROJECT_ROOT / "data" / "frames"

frames = { "full_hp": "0070", "half_hp" : "0130", "low_hp": "0210"}
hp_bar_crops = []
for label, num in frames.items():
    curr_frame = cv2.imread(str(FRAMES_DIR / f"frame_{num}.png"))
    if curr_frame is None:
        raise FileNotFoundError(f"Could not load frame_{num}.png")
    hp = hp_percent(curr_frame)
    show_row([crop(curr_frame, "hp_bar"), hp_mask(curr_frame)], [f"{label}: {hp:.0f}%", "green mask"])
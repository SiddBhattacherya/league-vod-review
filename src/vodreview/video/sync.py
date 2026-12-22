"""Map game time to video time by reading the in-game timer every few seconds."""
from dataclasses import dataclass
from pathlib import Path

import cv2

from vodreview.video.hud import read_timer

STEP_S = 30      # read the timer every 30 s of video
TOLERANCE_S = 2  # readings whose offset disagrees with all nearby readings by more are treated as misreads


@dataclass(frozen=True)
class Sync:
    samples: tuple[tuple[float, float], ...]  # (video_s, offset_s), offset = game_s - video_s

    @classmethod
    def from_readings(cls, readings):
        """readings: [(video_s, clock_s)] in video order, where clock_s is the whole second the timer showed."""
        # the timer shows 11:51 for the whole second 11:51.0-11:51.99, so assume the middle
        raw = [(t, clock + 0.5 - t) for t, clock in readings]
        kept = tuple(s for i, s in enumerate(raw) if _agrees(raw, i))
        if not kept:
            raise ValueError("couldn't read the game timer anywhere in the video")
        return cls(kept)

    def to_video(self, game_s):
        """The video second where the game clock shows game_s (uses the nearest reading, so pauses are ok)."""
        _, offset = min(self.samples, key=lambda s: abs(s[0] + s[1] - game_s))
        return game_s - offset

    def to_game(self, video_s):
        """The game clock at video second video_s (the reverse of to_video)."""
        _, offset = min(self.samples, key=lambda s: abs(s[0] - video_s))
        return video_s + offset


def _agrees(raw, i):
    neighbours = raw[max(0, i - 2):i] + raw[i + 1:i + 3]
    return not neighbours or any(abs(raw[i][1] - n[1]) <= TOLERANCE_S for n in neighbours)


def measure(video_path: Path, step_s=STEP_S):
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    readings = []
    for i in range(0, int(cap.get(cv2.CAP_PROP_FRAME_COUNT)), round(step_s * fps)):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, frame = cap.read()
        clock = read_timer(frame) if ok else None
        if clock is not None:  # None on loading screens or when the OCR isn't sure
            readings.append((i / fps, clock))
    cap.release()
    return Sync.from_readings(readings)

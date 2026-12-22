"""The context around each of your deaths: who killed you and your lane matchup from the Riot timeline,
your HP from the HUD, and the shared situation (situation.py)."""
import cv2

from vodreview.video.hud import read_cooldowns, read_hp
from vodreview.context.situation import mmss, situation, snapshot
from vodreview.riot.timeline import Event

HP_WINDOW_S, HP_STEP_S = 20, 2
COOLDOWN_SAMPLES_S = (5, 1)  # read your abilities this many seconds before a death


def death_context(match, timeline, events, me, death: Event, seen=None):
    players = match["info"]["participants"]
    opponent = next(p for p in players if p["teamId"] != me["teamId"] and p["teamPosition"] == me["teamPosition"])
    opp = snapshot(timeline, opponent["participantId"], death.time_s)
    return {
        "game_time": mmss(death.time_s),
        "killer": death.killer,
        "assists": list(death.assists),
        "map_position": death.position,
        "lane_opponent": {"champion": opponent["championName"], "level": opp["level"], "total_gold": opp["totalGold"]},
        "situation": situation(match, timeline, events, me, death.time_s, skip=death, seen=seen),
    }


def hp_before(video_path, sync, game_s):
    """Your HP every HP_STEP_S seconds over the HP_WINDOW_S before game time game_s, read from the HUD."""
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    out = []
    for back in range(HP_WINDOW_S, 0, -HP_STEP_S):
        cap.set(cv2.CAP_PROP_POS_FRAMES, round(sync.to_video(game_s - back) * fps))
        ok, frame = cap.read()
        hp = read_hp(frame) if ok else None
        out.append(f"-{back}s: {hp[0]}/{hp[1]}" if hp else f"-{back}s: unreadable")
    cap.release()
    return out


def cooldowns_before(video_path, sync, game_s, summoners):
    """Your abilities and summoners shortly before game_s, read from the HUD:
    {'-5s': {'Q': 3.0, 'W': 'ready', ..., 'Flash': 'ready'}, '-1s': {...}}. `summoners` = {'D': 'Ignite', 'F': 'Flash'}."""
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    out = {}
    for back in COOLDOWN_SAMPLES_S:
        cap.set(cv2.CAP_PROP_POS_FRAMES, round(sync.to_video(game_s - back) * fps))
        ok, frame = cap.read()
        slots = read_cooldowns(frame) if ok else {}
        out[f"-{back}s"] = {summoners.get(slot, slot): value for slot, value in slots.items()}
    cap.release()
    return out

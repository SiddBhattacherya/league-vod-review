"""The context around each of your deaths: game state and nearby events from the Riot timeline, your HP from the HUD."""
import cv2

from vodreview.hud import read_hp
from vodreview.timeline import Event

BEFORE_S, AFTER_S = 60, 15  # events this long before / after a death count as context
HP_WINDOW_S, HP_STEP_S = 20, 2


def mmss(seconds):
    s = int(seconds)
    return f"{s // 60}:{s % 60:02d}"


def snapshot(timeline, participant_id, game_s):
    """A player's gold and level from the last per-minute snapshot at or before game_s."""
    frames = [f for f in timeline["info"]["frames"] if f["timestamp"] <= game_s * 1000]
    return frames[-1]["participantFrames"][str(participant_id)]


def team_gold(match, timeline, me, game_s):
    """(your team's total gold, the enemy's) from the last per-minute snapshot at or before game_s."""
    gold = lambda team: sum(snapshot(timeline, p["participantId"], game_s)["totalGold"]
                            for p in match["info"]["participants"] if p["teamId"] == team)
    return gold(me["teamId"]), gold(300 - me["teamId"])


def describe(e: Event, my_team):
    side = "your team" if e.team == my_team else "enemy team"
    if e.kind == "kill":
        return f"{mmss(e.time_s)} {e.killer or 'minion/tower'} ({side}) killed {e.victim}"
    return f"{mmss(e.time_s)} {side} took {e.kind} ({e.victim}) at map {e.position}"


def death_context(match, timeline, events, me, death: Event):
    players = match["info"]["participants"]
    opponent = next(p for p in players if p["teamId"] != me["teamId"] and p["teamPosition"] == me["teamPosition"])
    snap = lambda p: snapshot(timeline, p["participantId"], death.time_s)
    context = [e for e in events if e is not death and -BEFORE_S <= e.time_s - death.time_s <= AFTER_S]
    ours, theirs = team_gold(match, timeline, me, death.time_s)
    return {
        "game_time": mmss(death.time_s),
        "killer": death.killer,
        "assists": list(death.assists),
        "map_position": death.position,
        "you": {"level": snap(me)["level"], "total_gold": snap(me)["totalGold"],
                "unspent_gold": snap(me)["currentGold"]},
        "lane_opponent": {"champion": opponent["championName"], "level": snap(opponent)["level"],
                          "total_gold": snap(opponent)["totalGold"]},
        "team_gold_lead": ours - theirs,
        "nearby_events": [describe(e, me["teamId"]) for e in context],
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

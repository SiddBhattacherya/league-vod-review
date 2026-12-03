"""Context for each epic monster (dragon, baron, herald, grubs) either team took: the dragon count, and for the
enemy's, how far your teammates were from the pit beforehand."""
import math

from vodreview.situation import mmss, situation
from vodreview.timeline import Event

MOVE_SPEED = 380  # units per second, a typical champion with boots: for a rough travel time
LOOKBACK_MIN = (2, 1)  # how many minutes before the objective to check positions


def dragon_count(events, me, game_s):
    """{'yours': n, 'enemy': n} elemental dragons taken up to and including game_s (4 = soul; elder not counted)."""
    taken = [e for e in events if e.kind == "dragon" and e.victim != "ELDER_DRAGON" and e.time_s <= game_s]
    return {"yours": sum(e.team == me["teamId"] for e in taken), "enemy": sum(e.team != me["teamId"] for e in taken)}


def distance_before(match, timeline, me, pit, game_s):
    """{teammate: [{minutes_before, distance, travel_s}, ...]}: straight-line distance to the pit (walls make
    the real walk longer) from the nearest snapshot 2 and 1 minutes before game_s."""
    frames = timeline["info"]["frames"]
    out = {}
    for p in match["info"]["participants"]:
        if p["teamId"] != me["teamId"]:
            continue
        rows = []
        for back in LOOKBACK_MIN:
            frame = min(frames, key=lambda f: abs(f["timestamp"] / 1000 - (game_s - 60 * back)))
            pos = frame["participantFrames"][str(p["participantId"])]["position"]
            d = math.dist((pos["x"], pos["y"]), pit)
            rows.append({"minutes_before": back, "distance": round(d), "travel_s": round(d / MOVE_SPEED)})
        out[p["championName"]] = rows
    return out


def objective_context(match, timeline, events, me, obj: Event):
    ours = obj.team == me["teamId"]
    context = {
        "game_time": mmss(obj.time_s),
        "kind": obj.kind,          # dragon / baron / herald / grubs
        "what": obj.victim,        # e.g. AIR_DRAGON, BARON_NASHOR
        "ours": ours,
        "taken_by": obj.killer or "minions",
        "dragons": dragon_count(events, me, obj.time_s),
        "situation": situation(match, timeline, events, me, obj.time_s, skip=obj),
    }
    if not ours:  # could your team have been there?
        context["your_team_distance"] = distance_before(match, timeline, me, obj.position, obj.time_s)
    return context

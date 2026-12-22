"""Context for each epic monster (dragon, baron, herald, grubs) either team took: the dragon count, and for the
enemy's, how far your teammates were from the pit beforehand."""
import math

from vodreview.context.situation import mmss, seen_near, situation
from vodreview.riot.timeline import Event

MOVE_SPEED = 380  # units per second, a typical champion with boots: for a rough travel time
LOOKBACK_MIN = (2, 1)  # how many minutes before the objective to check positions
BEFORE_S = 30  # where everyone was this long before the take: when you'd decide whether to contest


def dragon_count(events, me, game_s):
    """{'yours': n, 'enemy': n} elemental dragons taken up to and including game_s (4 = soul; elder not counted)."""
    taken = [e for e in events if e.kind == "dragon" and e.victim != "ELDER_DRAGON" and e.time_s <= game_s]
    return {"yours": sum(e.team == me["teamId"] for e in taken), "enemy": sum(e.team != me["teamId"] for e in taken)}


def distance_before(match, timeline, me, pit, game_s, seen=None):
    """{teammate: [{minutes_before, distance, travel_s, source}, ...]}: straight-line distance to the pit (walls
    make the real walk longer) 2 and 1 minutes before game_s. From the minimap track where the teammate was seen
    then (your team is always on your minimap, unless dead or hidden under another icon), else Riot's nearest minute."""
    frames = timeline["info"]["frames"]
    out = {}
    for p in match["info"]["participants"]:
        if p["teamId"] != me["teamId"]:
            continue
        rows = []
        for back in LOOKBACK_MIN:
            when = game_s - 60 * back
            pos = seen_near(seen or {}, p["championName"], when)
            source = "minimap"
            if pos is None:
                frame = min(frames, key=lambda f: abs(f["timestamp"] / 1000 - when))
                riot = frame["participantFrames"][str(p["participantId"])]["position"]
                pos, source = (riot["x"], riot["y"]), "minute"
            d = math.dist(pos, pit)
            rows.append({"minutes_before": back, "distance": round(d), "travel_s": round(d / MOVE_SPEED),
                         "source": source})
        out[p["championName"]] = rows
    return out


def objective_context(match, timeline, events, me, obj: Event, seen=None):
    ours = obj.team == me["teamId"]
    context = {
        "game_time": mmss(obj.time_s),
        "kind": obj.kind,          # dragon / baron / herald / grubs
        "what": obj.victim,        # e.g. AIR_DRAGON, BARON_NASHOR
        "ours": ours,
        "taken_by": obj.killer or "minions",
        "dragons": dragon_count(events, me, obj.time_s),
        "situation": situation(match, timeline, events, me, obj.time_s, skip=obj, seen=seen),
    }
    if not ours:  # could your team have been there?
        context["your_team_distance"] = distance_before(match, timeline, me, obj.position, obj.time_s, seen)
        context["before"] = situation(match, timeline, events, me, obj.time_s - BEFORE_S, seen=seen)
    return context

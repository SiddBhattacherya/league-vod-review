"""Context for each tower or inhibitor your team lost: who took it, where everyone was, what the enemy earned."""
from vodreview.death_context import AFTER_S, BEFORE_S, describe, mmss, snapshot, team_gold
from vodreview.timeline import Event
from vodreview.zones import zone, zones_at

BASE_MIN = 5  # in base at each of the last 5 per-minute snapshots: likely AFK (deaths + shopping rarely last that long)


def stayed_in_base(match, timeline, game_s):
    """Champions who were in their base at each of the last BASE_MIN snapshots before game_s."""
    frames = [f for f in timeline["info"]["frames"] if f["timestamp"] <= game_s * 1000][-BASE_MIN:]
    if len(frames) < BASE_MIN:
        return []  # too early in the game to tell
    out = []
    for p in match["info"]["participants"]:
        positions = [f["participantFrames"][str(p["participantId"])]["position"] for f in frames]
        if all(zone(pos["x"], pos["y"]) == "base" for pos in positions):
            out.append(p["championName"])
    return out


def tower_context(match, timeline, events, me, lost: Event, spikes):
    """Facts around one of your structures going down; `spikes` = the enemy's gold spikes (economy.gold_spikes)."""
    zones = zones_at(match, timeline, lost.time_s)
    team_of = {p["championName"]: p["teamId"] for p in match["info"]["participants"]}
    you = snapshot(timeline, me["participantId"], lost.time_s)
    ours, theirs = team_gold(match, timeline, me, lost.time_s)
    context = [e for e in events if e is not lost and -BEFORE_S <= e.time_s - lost.time_s <= AFTER_S]
    return {
        "game_time": mmss(lost.time_s),
        "structure": lost.victim,
        "taken_by": lost.killer or "minions",
        "helpers": list(lost.assists),
        "enemy_positions": {c: z for c, z in zones.items() if team_of[c] != me["teamId"]},
        "your_team_positions": {c: z for c, z in zones.items() if team_of[c] == me["teamId"]},
        "you": {"position": zones[me["championName"]], "level": you["level"], "total_gold": you["totalGold"],
                "cs": you["minionsKilled"] + you["jungleMinionsKilled"]},
        "in_base_5_min": stayed_in_base(match, timeline, lost.time_s),
        "team_gold": {"yours": ours, "enemy": theirs},
        "enemy_gold_spike": next((s for s in spikes if s["start_s"] < lost.time_s <= s["end_s"]), None),
        "nearby_events": [describe(e, me["teamId"]) for e in context],
    }

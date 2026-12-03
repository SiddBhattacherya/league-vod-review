"""The state of the game at one moment, shared by every kind of moment (death, tower lost, gold spike, ...):
where everyone was, who was missing, gold, and what happened around it. All from the Riot match + timeline."""
from vodreview.timeline import Event
from vodreview.zones import zone, zones_at

BEFORE_S, AFTER_S = 60, 15  # events this long before / after a moment count as nearby
BASE_MIN = 5  # in base at each of the last 5 per-minute snapshots: likely AFK (deaths + shopping rarely last that long)
RECENT_DEATH_S = 60  # deaths this recent are listed (Riot gives no respawn timers, so no guess at who's still dead)


def mmss(seconds):
    s = int(seconds)
    return f"{s // 60}:{s % 60:02d}"


def snapshot(timeline, participant_id, game_s):
    """A player's gold, level, CS, ... from the last per-minute snapshot at or before game_s."""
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


def situation(match, timeline, events, me, game_s, skip=None):
    """The state of the game at game_s, shared by every kind of moment; `skip` = the moment's own event."""
    players = match["info"]["participants"]
    mine = {p["championName"] for p in players if p["teamId"] == me["teamId"]}
    zones = zones_at(match, timeline, game_s)
    you = snapshot(timeline, me["participantId"], game_s)
    ours, theirs = team_gold(match, timeline, me, game_s)
    nearby = [e for e in events if e is not skip and -BEFORE_S <= e.time_s - game_s <= AFTER_S]
    return {
        "game_time": mmss(game_s),
        "your_team_positions": {c: z for c, z in zones.items() if c in mine},
        "enemy_positions": {c: z for c, z in zones.items() if c not in mine},
        "in_base_5_min": stayed_in_base(match, timeline, game_s),
        "died_last_60s": {e.victim: round(game_s - e.time_s) for e in events  # champion -> seconds ago
                          if e.kind == "kill" and 0 < game_s - e.time_s <= RECENT_DEATH_S},
        "you": {"level": you["level"], "total_gold": you["totalGold"], "unspent_gold": you["currentGold"],
                "cs": you["minionsKilled"] + you["jungleMinionsKilled"]},
        "team_gold": {"yours": ours, "enemy": theirs},
        "nearby_events": [describe(e, me["teamId"]) for e in nearby],
    }

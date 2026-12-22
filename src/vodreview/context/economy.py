"""Gold, XP and CS for all 10 champions, and the moments an enemy earned far more than the rest of the lobby."""
from statistics import median

from vodreview.context.situation import mmss
from vodreview.riot.timeline import building_name

WINDOW_MIN = 2     # compare what each champion earned over 2-minute windows
SPIKE_GOLD = 1000  # flag a gain this much above the lobby's median gain over the same window


def stats(frame, pid):
    """(total gold, xp, cs) for one player in one per-minute snapshot."""
    pf = frame["participantFrames"][str(pid)]
    return pf["totalGold"], pf["xp"], pf["minionsKilled"] + pf["jungleMinionsKilled"]


def gold_spikes(match, timeline, team):
    """Every stretch where a champion on `team` out-earned the lobby by SPIKE_GOLD, with where the gold came from."""
    frames = timeline["info"]["frames"]  # one per minute: frames[i] is minute i
    pids = [p["participantId"] for p in match["info"]["participants"]]
    on_team = [p["participantId"] for p in match["info"]["participants"] if p["teamId"] == team]
    windows = {}  # pid -> [[start_minute, end_minute], ...]
    for end in range(WINDOW_MIN, len(frames)):
        start = end - WINDOW_MIN
        gains = {pid: stats(frames[end], pid)[0] - stats(frames[start], pid)[0] for pid in pids}
        typical = median(gains.values())
        for pid in on_team:
            if gains[pid] - typical >= SPIKE_GOLD:
                w = windows.setdefault(pid, [])
                if w and w[-1][1] >= start:
                    w[-1][1] = end  # overlaps the last flagged window: one longer spike, not two
                else:
                    w.append([start, end])
    spikes = [spike(match, timeline, pid, s, e) for pid, ws in windows.items() for s, e in ws]
    return sorted(spikes, key=lambda s: s["start_s"])


def spike(match, timeline, pid, start, end):
    """What one champion earned between two snapshots, and from what."""
    frames = timeline["info"]["frames"]
    champ = {p["participantId"]: p["championName"] for p in match["info"]["participants"]}
    (g0, x0, c0), (g1, x1, c1) = stats(frames[start], pid), stats(frames[end], pid)
    t0, t1 = frames[start]["timestamp"], frames[end]["timestamp"]
    evs = [e for f in frames for e in f["events"] if t0 < e["timestamp"] <= t1]
    kills = [e for e in evs if e["type"] == "CHAMPION_KILL" and e["killerId"] == pid]
    involved = lambda e: e.get("killerId") == pid or pid in e.get("assistingParticipantIds", [])
    return {
        "champion": champ[pid],
        "start_s": t0 / 1000, "end_s": t1 / 1000, "from": mmss(t0 / 1000), "to": mmss(t1 / 1000),
        "gold": g1 - g0,
        "lobby_median_gold": median(stats(frames[end], p)[0] - stats(frames[start], p)[0] for p in champ),
        "xp": x1 - x0,
        "cs": c1 - c0,
        "kills": [champ[e["victimId"]] for e in kills],
        "kill_gold": sum(e["bounty"] + e["shutdownBounty"] for e in kills),
        "assists": sum(1 for e in evs if e["type"] == "CHAMPION_KILL" and pid in e.get("assistingParticipantIds", [])),
        "structures": [building_name(e) for e in evs if e["type"] == "BUILDING_KILL" and involved(e)],
        "plates": sum(1 for e in evs if e["type"] == "TURRET_PLATE_DESTROYED" and e["killerId"] == pid),
        "monsters": [e.get("monsterSubType", e["monsterType"]) for e in evs
                     if e["type"] == "ELITE_MONSTER_KILL" and e["killerId"] == pid],
    }

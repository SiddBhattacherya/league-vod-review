"""Your deaths in a recording, each with its context and video time: built by `analyze`, read by the UI."""
from pathlib import Path

from vodreview.death_context import cooldowns_before, death_context, hp_before
from vodreview.economy import gold_spikes
from vodreview.minimap import track
from vodreview.objective_context import objective_context
from vodreview.riot import get_match, get_timeline
from vodreview.situation import mmss, situation, team_gold
from vodreview.sync import measure
from vodreview.timeline import deaths, events, find_player
from vodreview.tower_context import tower_context

REPORT_DIR = Path(__file__).resolve().parents[2] / "data" / "reports"
# Riot's summoner spell ids (match participants' summoner1Id = the D key, summoner2Id = F)
SUMMONER_SPELLS = {1: "Cleanse", 3: "Exhaust", 4: "Flash", 6: "Ghost", 7: "Heal", 11: "Smite",
                   12: "Teleport", 14: "Ignite", 21: "Barrier", 32: "Mark"}


def analyze(video, match_id, riot_id):
    """Every death of yours in the match, with its context and where it is in the video."""
    match, timeline = get_match(match_id), get_timeline(match_id)
    me = find_player(match, riot_id)
    sync = measure(video)
    ev = events(match, timeline)
    seen = track(video, sync, match, timeline, me)  # minimap positions every second (~3 min for a 45 min game)
    summoners = {"D": SUMMONER_SPELLS.get(me["summoner1Id"], "D"), "F": SUMMONER_SPELLS.get(me["summoner2Id"], "F")}
    report = {
        "match_id": match_id,
        "video": str(video),
        "player": {"champion": me["championName"], "role": me["teamPosition"],
                   "side": "blue" if me["teamId"] == 100 else "red", "result": "win" if me["win"] else "loss",
                   "summoners": summoners},
        "deaths": [],
    }
    for d in deaths(ev, me["championName"]):
        context = death_context(match, timeline, ev, me, d, seen)
        context["video_s"] = round(sync.to_video(d.time_s), 1)
        context["your_hp_before"] = hp_before(video, sync, d.time_s)
        context["cooldowns_before"] = cooldowns_before(video, sync, d.time_s, summoners)
        report["deaths"].append(context)
    report["objectives"] = [
        {"game_time": mmss(e.time_s), "video_s": round(sync.to_video(e.time_s), 1),
         "kind": e.kind, "what": e.victim, "ours": e.team == me["teamId"]}
        for e in ev if e.kind != "kill"
    ]
    report["kills"] = [
        {"game_time": mmss(e.time_s), "video_s": round(sync.to_video(e.time_s), 1),
         "victim": e.victim, "assists": list(e.assists)}
        for e in ev if e.kind == "kill" and e.killer == me["championName"]
    ]
    spikes = gold_spikes(match, timeline, 300 - me["teamId"])
    report["enemy_gold_spikes"] = [
        {**s, "video_s": round(sync.to_video(s["start_s"]), 1), "video_end_s": round(sync.to_video(s["end_s"]), 1),
         "situation": situation(match, timeline, ev, me, (s["start_s"] + s["end_s"]) / 2, seen=seen)}  # middle of the spike
        for s in spikes
    ]
    report["towers_lost"] = []
    for e in ev:
        if e.kind in ("tower", "inhibitor") and e.team != me["teamId"]:  # credited to the enemy = one of yours fell
            context = tower_context(match, timeline, ev, me, e, spikes, seen)
            context["video_s"] = round(sync.to_video(e.time_s), 1)
            report["towers_lost"].append(context)
    report["objective_moments"] = []
    for e in ev:
        if e.kind not in ("kill", "tower", "inhibitor"):  # dragon, baron, herald, grubs (and any new monster)
            context = objective_context(match, timeline, ev, me, e, seen)
            context["video_s"] = round(sync.to_video(e.time_s), 1)
            report["objective_moments"].append(context)
    report["minimap"] = seen  # {champion: [[game_s, x, y], ...]} where each was seen on the minimap
    minutes = [f["timestamp"] / 1000 for f in timeline["info"]["frames"]]
    report["gold_lead"] = []
    for t in minutes:
        if sync.to_video(t) < 0:  # minute 0 can fall before the recording starts
            continue
        ours, theirs = team_gold(match, timeline, me, t)
        report["gold_lead"].append({"game_s": t, "video_s": round(sync.to_video(t), 1),
                                    "ours": ours, "theirs": theirs, "lead": ours - theirs})
    return report


def to_markdown(report):
    p = report["player"]
    lines = [f"# {report['match_id']}: {p['champion']} {p['role'].lower()}, {p['side']} side, {p['result']}", ""]
    for d in report["deaths"]:
        helpers = f" + {', '.join(d['assists'])}" if d["assists"] else " (solo)"
        s = d["situation"]
        you, opp = s["you"], d["lane_opponent"]
        lead = s["team_gold"]["yours"] - s["team_gold"]["enemy"]
        lines += [
            f"## {d['game_time']} (video {mmss(d['video_s'])}): killed by {d['killer'] or 'minion/tower'}{helpers}",
            "",
            f"- You: level {you['level']}, {you['total_gold']} gold ({you['unspent_gold']} unspent)",
            f"- {opp['champion']}: level {opp['level']}, {opp['total_gold']} gold",
            f"- Team gold lead: {lead:+}",
            f"- HP before: {' | '.join(d['your_hp_before'])}",
            "- Nearby events:",
            *[f"  - {e}" for e in s["nearby_events"]],
            "",
        ]
    return "\n".join(lines)

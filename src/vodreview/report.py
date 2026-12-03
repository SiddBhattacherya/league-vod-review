"""Your deaths in a recording, each with its context and video time: built by `analyze`, read by the UI."""
from pathlib import Path

from vodreview.death_context import death_context, hp_before, mmss
from vodreview.riot import get_match, get_timeline
from vodreview.sync import measure
from vodreview.timeline import deaths, events, find_player

REPORT_DIR = Path(__file__).resolve().parents[2] / "data" / "reports"


def analyze(video, match_id, riot_id):
    """Every death of yours in the match, with its context and where it is in the video."""
    match, timeline = get_match(match_id), get_timeline(match_id)
    me = find_player(match, riot_id)
    sync = measure(video)
    ev = events(match, timeline)
    report = {
        "match_id": match_id,
        "video": str(video),
        "player": {"champion": me["championName"], "role": me["teamPosition"],
                   "side": "blue" if me["teamId"] == 100 else "red", "result": "win" if me["win"] else "loss"},
        "deaths": [],
    }
    for d in deaths(ev, me["championName"]):
        context = death_context(match, timeline, ev, me, d)
        context["video_s"] = round(sync.to_video(d.time_s), 1)
        context["your_hp_before"] = hp_before(video, sync, d.time_s)
        report["deaths"].append(context)
    return report


def to_markdown(report):
    p = report["player"]
    lines = [f"# {report['match_id']}: {p['champion']} {p['role'].lower()}, {p['side']} side, {p['result']}", ""]
    for d in report["deaths"]:
        helpers = f" + {', '.join(d['assists'])}" if d["assists"] else " (solo)"
        you, opp = d["you"], d["lane_opponent"]
        lines += [
            f"## {d['game_time']} (video {mmss(d['video_s'])}): killed by {d['killer'] or 'minion/tower'}{helpers}",
            "",
            f"- You: level {you['level']}, {you['total_gold']} gold ({you['unspent_gold']} unspent)",
            f"- {opp['champion']}: level {opp['level']}, {opp['total_gold']} gold",
            f"- Team gold lead: {d['team_gold_lead']:+}",
            f"- HP before: {' | '.join(d['your_hp_before'])}",
            "- Nearby events:",
            *[f"  - {e}" for e in d["nearby_events"]],
            "",
        ]
    return "\n".join(lines)

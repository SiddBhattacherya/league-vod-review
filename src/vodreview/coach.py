"""Coaching on the moments in a report (deaths, towers lost, objectives, enemy gold spikes), via whichever LLM
.env picks. Only the facts are sent: no video frames, no Riot ID."""
import json
import re

from vodreview.llm import complete

SYSTEM = """You are a League of Legends coach reviewing one of your student's games from facts only (no video).
You get the student's champion, role, side, result and summoner spells, and these moments:
- death: the student died. killer, assists, lane_opponent (level, gold), cooldowns_before (the student's
  Q/W/E/R and summoners 5 s and 1 s before dying, each "ready (not used)", "on cooldown, Ns left (already
  used)", "crowd-controlled, can't cast" or "greyed out"), your_hp_before (HP every 2 s over the 20 s before).
  Only "ready" means the student still had it; something on cooldown was already used.
- tower: the student's team lost a tower or inhibitor. taken_by, helpers, enemy_gold_spike (if an enemy was
  out-earning the lobby at the time).
- objective: a dragon/baron/herald/grubs either team took. ours, taken_by, dragons (count per team; 4 = soul),
  and for the enemy's: your_team_distance (each teammate's straight-line distance and rough walking time to
  the pit 2 and 1 minutes before; source "minimap" or "minute" = Riot's once-a-minute position).
- spike: an enemy earned far more gold than the lobby over a few minutes: gold vs lobby_median_gold, and
  where it came from (kills, structures, plates, monsters, cs).
Every moment has a situation: positions of all 10 by zone (top/mid/bot/jungle/base), positions_from_minimap
(the rest are from Riot's nearest minute, up to 30 s off), enemy_last_seen_s (seconds since each enemy was on
the student's minimap; None = not seen yet), died_last_60s, in_base_5_min (likely AFK), the student's level/
CS/gold, team_gold, and nearby_events (60 s before to 15 s after).
Clocks can be 1-2 s off between the video and the game, so treat "1 s before" as "just before".

For each moment, write 1-3 sentences: what most likely went wrong (or right) for the student and what to do
differently next time. Focus on the student's own decisions. Use only what the facts support, and say so when
they aren't enough. Skip moments with nothing useful to say.
Then give the 2-4 patterns across the game that matter most for the student to improve.

Answer with JSON only, no other text:
{"moments": [{"kind": "death|tower|objective|spike", "game_time": "<as given>", "coaching": "..."}],
 "patterns": ["...", "..."]}"""

MOMENTS = {"deaths": "death", "towers_lost": "tower", "objective_moments": "objective", "enemy_gold_spikes": "spike"}
VIDEO_ONLY = {"video_s", "video_end_s", "start_s", "end_s"}  # bookkeeping for the player, not facts for the coach


SLOT_WORDS = {"ready": "ready (not used)", "cc": "crowd-controlled, can't cast", "unavailable": "greyed out"}


def slot_words(value):
    """A HUD slot reading in words a model can't misread: 12.0 -> 'on cooldown, 12s left (already used)'."""
    if isinstance(value, (int, float)):
        return f"on cooldown, {value:g}s left (already used)"
    return SLOT_WORDS.get(value, value)


def coach_input(report):
    """The facts to send: who the student is and every moment, without video bookkeeping."""
    moments = []
    for key, kind in MOMENTS.items():
        for m in report.get(key, []):
            facts = {k: v for k, v in m.items() if k not in VIDEO_ONLY}
            if "cooldowns_before" in facts:  # numbers were misread as "available" in the first run
                facts["cooldowns_before"] = {when: {slot: slot_words(v) for slot, v in slots.items()}
                                             for when, slots in facts["cooldowns_before"].items()}
            # the moment type wins over an objective's own "kind" (baron, dragon, ...), which is also in "what"
            moments.append({**facts, "kind": kind, "game_time": m.get("game_time", m.get("from"))})
    return {"player": report["player"], "moments": moments}


def coach(report):
    """{'moments': [...], 'patterns': [...]} from the LLM, or {'raw': text} if the answer wasn't valid JSON."""
    text = complete(SYSTEM, json.dumps(coach_input(report)))
    found = re.search(r"\{.*\}", text, re.S)  # models sometimes wrap the JSON in ``` fences or add a sentence
    try:
        return json.loads(found.group(0))
    except (AttributeError, json.JSONDecodeError):
        return {"raw": text}

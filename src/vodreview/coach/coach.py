"""Coaching on the moments in a report (deaths, towers lost, objectives, enemy gold spikes), via whichever LLM
.env picks. Only the facts are sent: no video frames, no Riot ID."""
import json
import re

import requests

from vodreview.riot import ddragon
from vodreview.coach.llm import complete
from vodreview.report.summary import summary

SYSTEM = """You are a League of Legends coach reviewing one of your student's games from facts only (no video).
You get the student's champion, role, side, result, summoner spells and what each of their abilities does
(player.abilities, from Riot), and these moments:
- death: the student died. killer, assists, lane_opponent (level, gold), abilities_in_fight (what happened to
  each of the student's abilities and summoners in the seconds before dying: "used in the fight" = in the last
  5 s, "used 5+ s before death", "ready and NOT used", "crowd-controlled at the end, couldn't cast"),
  your_hp_before (HP every 2 s over the 20 s before).
  Anything used was used: never criticise it as missing or say the student fought without it. "Used 5+ s
  before death" counts as part of the fight if your_hp_before was already dropping by then.
  Only criticise what was "ready and NOT used", or something used well before the fight that would have mattered.
  Judge each ability by its description in player.abilities; don't call an ability defensive unless its
  description says it protects the student.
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

For each moment, write a tip: what the student should do in that situation, as an instruction, 15 words max
(e.g. "Flash or Q away when Camille commits; you had both."). Then 1-3 sentences of coaching: what most likely
went wrong (or right) for the student and why. Focus on the student's own decisions. Use only what the facts support, and say so when
they aren't enough. Skip moments with nothing useful to say.
You also get summary: counts computed from the game (deaths per phase, which summoners/R were ready at each
death, team gold lead at 10/15/20 min, enemy objectives the student was near, the deaths that cost the most
gold in the 90 s after). Trust its numbers; don't count moments yourself.
Then give 1-2 things for the student to focus on next game: a habit to change that shows up in 2+ moments, as an
instruction, 15 words max. Cite those moments as "<kind> <game_time>" (e.g. "death 11:51"). No generic advice
that would fit any game.

Answer with JSON only, no other text:
{"moments": [{"kind": "death|tower|objective|spike", "game_time": "<as given>", "tip": "...", "coaching": "..."}],
 "focus": [{"text": "...", "moments": ["death 11:51", "death 41:32"]}]}"""

MOMENTS = {"deaths": "death", "towers_lost": "tower", "objective_moments": "objective", "enemy_gold_spikes": "spike"}
VIDEO_ONLY = {"video_s", "video_end_s", "start_s", "end_s"}  # bookkeeping for the player, not facts for the coach


SLOT_WORDS = {"ready": "ready (not used)", "cc": "crowd-controlled, can't cast", "unavailable": "greyed out"}


def slot_words(value):
    """A HUD slot reading in words a model can't misread: 12.0 -> 'on cooldown, 12s left (already used)'."""
    if isinstance(value, (int, float)):
        return f"on cooldown, {value:g}s left (already used)"
    return SLOT_WORDS.get(value, value)


def slot_story(before, after):
    """What happened to one ability/summoner slot between the reading 5 s before death and 1 s before, in words.
    (Given the two raw readings, a model read 'on cooldown at -1 s' as 'fought without it'.)"""
    used_now = isinstance(after, (int, float))
    if before == "ready" and used_now:
        return f"used in the fight (ready 5 s before death, on cooldown {after:g}s at 1 s before)"
    if isinstance(before, (int, float)) and used_now:
        # it went on cooldown 5+ s before death: at the start of the fight, or before it (the HP trace tells which)
        return f"used 5+ s before death (still on cooldown, {after:g}s left)"
    if after == "ready":
        return "ready and NOT used"
    if after == "cc":
        return "crowd-controlled at the end, couldn't cast"
    return slot_words(after)


def abilities_in_fight(cooldowns_before):
    """{'W': 'used in the fight (...)', 'Flash': 'ready and NOT used', ...} from the -5s / -1s readings."""
    before, after = cooldowns_before.get("-5s", {}), cooldowns_before.get("-1s", {})
    return {slot: slot_story(before.get(slot), value) for slot, value in after.items()}


def coach_input(report, abilities=None):
    """The facts to send: who the student is (with what their abilities do, if given) and every moment,
    without video bookkeeping."""
    moments = []
    for key, kind in MOMENTS.items():
        for m in report.get(key, []):
            facts = {k: v for k, v in m.items() if k not in VIDEO_ONLY}
            if "cooldowns_before" in facts:
                facts["abilities_in_fight"] = abilities_in_fight(facts.pop("cooldowns_before"))
            for key in ("situation", "before"):  # map coordinates are for drawing the map; the coach gets zones
                if key in facts:
                    facts[key] = {k: v for k, v in facts[key].items() if k != "map_positions"}
            # the moment type wins over an objective's own "kind" (baron, dragon, ...), which is also in "what"
            moments.append({**facts, "kind": kind, "game_time": m.get("game_time", m.get("from"))})
    player = {**report["player"], "abilities": abilities} if abilities else report["player"]
    return {"player": player, "summary": summary(report), "moments": moments}


def checked_focus(focus, moments):
    """Focus items with only the moments that exist (a model can make up a time); items left citing none are dropped."""
    real = {f"{m['kind']} {m['game_time']}" for m in moments}
    kept = [{**f, "moments": [c for c in f.get("moments", []) if c in real]} for f in focus]
    return [f for f in kept if f["moments"]]


def coach(report):
    """{'moments': [...], 'focus': [...]} from the LLM, or {'raw': text} if the answer wasn't valid JSON."""
    try:
        known = ddragon.abilities(report["player"]["champion"])
    except requests.RequestException:
        known = None  # offline: coach without the ability descriptions rather than not at all
    sent = coach_input(report, known)
    text = complete(SYSTEM, json.dumps(sent))
    found = re.search(r"\{.*\}", text, re.S)  # models sometimes wrap the JSON in ``` fences or add a sentence
    try:
        answer = json.loads(found.group(0))
    except (AttributeError, json.JSONDecodeError):
        return {"raw": text}
    if "focus" in answer:
        answer["focus"] = checked_focus(answer["focus"], sent["moments"])
    return answer

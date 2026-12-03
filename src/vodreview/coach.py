"""Coaching on your deaths from the context in death_context.py (no video frames are sent), via whichever LLM is set up."""
import json

from vodreview.llm import complete

SYSTEM = """You are a League of Legends coach reviewing one of your student's games.
For each of their deaths you get facts from the Riot API and the game HUD:
- game_time, killer, assists
- map_position: map coordinates; blue base is near (0, 0) and red base near (14800, 14800).
  Top lane runs up the left side and along the top, bot lane along the bottom and up the right side.
- you / lane_opponent: level and gold from the last per-minute snapshot (up to a minute old)
- team_gold_lead: the student's team gold minus the enemy team's
- nearby_events: kills, objectives and towers from 60 s before to 15 s after the death
- your_hp_before: the student's HP every 2 s over the 20 s before dying

For each death, say in 2-4 sentences what most likely went wrong and what to do differently next time.
Use only what the facts support, and say so when they aren't enough to tell.
Then give the 2-3 patterns across the game that matter most.
Format: plain Markdown, a "## <game_time> - killed by <killer>" heading per death, then "## Patterns"."""


def coach(player, deaths):
    """player: who the student is (champion, role, side, result); deaths: death_context dicts. Returns Markdown."""
    return complete(SYSTEM, json.dumps({"player": player, "deaths": deaths}, indent=1))

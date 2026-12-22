"""Context for each tower or inhibitor your team lost: who took it, any enemy gold spike, and the shared situation."""
from vodreview.context.situation import mmss, situation
from vodreview.riot.timeline import Event


def tower_context(match, timeline, events, me, lost: Event, spikes, seen=None):
    """Facts around one of your structures going down; `spikes` = the enemy's gold spikes (economy.gold_spikes)."""
    return {
        "game_time": mmss(lost.time_s),
        "structure": lost.victim,
        "taken_by": lost.killer or "minions",
        "helpers": list(lost.assists),
        "enemy_gold_spike": next((s for s in spikes if s["start_s"] < lost.time_s <= s["end_s"]), None),
        "situation": situation(match, timeline, events, me, lost.time_s, skip=lost, seen=seen),
    }

"""The game summary for the left column, computed from a report with no LLM: deaths per phase, what you died with
ready, team gold at 10/15/20 min, enemy objectives you were near, and your deaths and kills ranked by what followed
them. Moments are named by game time ("11:51"); the UI finds them in the report to jump to them."""

PHASES = {"laning": (0, 14 * 60), "mid": (14 * 60, 25 * 60), "late": (25 * 60, float("inf"))}
AFTER_S = 90  # what a moment cost or won: what happened in the 90 s after it
NEAR_S = 20  # near an enemy objective: within ~20 s walk of the pit a minute before it was taken
STRUCTURES = ("tower", "inhibitor")
# summoner spells that can save you when you're focused (dying with Ignite, Teleport or Smite up says little)
LIFESAVERS = ("Flash", "Ghost", "Heal", "Barrier", "Cleanse", "Exhaust")


def seconds(game_time):
    """'11:51' -> 711"""
    minutes, secs = game_time.split(":")
    return int(minutes) * 60 + int(secs)


def lead_at(gold_lead, game_s):
    """Your team's gold lead at game_s, in between Riot's once-a-minute readings (held flat past either end)."""
    points = [(p["game_s"], p["lead"]) for p in gold_lead]
    if game_s <= points[0][0]:
        return points[0][1]
    for (t0, a), (t1, b) in zip(points, points[1:]):
        if game_s <= t1:
            return round(a + (b - a) * (game_s - t0) / (t1 - t0))
    return points[-1][1]


def objective_name(o):
    """'mid inhibitor' for structures, 'baron' / 'dragon' / ... for monsters"""
    return o["what"] if o["kind"] in STRUCTURES else o["kind"]


def what_followed(report, game_s):
    """{'gold': change in your team's gold lead, 'lost': [...], 'took': [...]} over the AFTER_S seconds after game_s."""
    after = [o for o in report["objectives"] if game_s < seconds(o["game_time"]) <= game_s + AFTER_S]
    gold = report["gold_lead"]
    return {"gold": lead_at(gold, game_s + AFTER_S) - lead_at(gold, game_s),
            "lost": [objective_name(o) for o in after if not o["ours"]],
            "took": [objective_name(o) for o in after if o["ours"]]}


def summary(report):
    player, deaths = report["player"], report["deaths"]
    by_phase = {phase: [d["game_time"] for d in deaths if lo <= seconds(d["game_time"]) < hi]
                for phase, (lo, hi) in PHASES.items()}
    # lifesaving summoner spells and ult that were off cooldown 1 s before each death (read from the HUD)
    slots = [*(s for s in player.get("summoners", {}).values() if s in LIFESAVERS), "R"]
    ready = {slot: [d["game_time"] for d in deaths
                    if d.get("cooldowns_before", {}).get("-1s", {}).get(slot) == "ready"] for slot in slots}
    game_end = report["gold_lead"][-1]["game_s"]
    gold_at = {m: lead_at(report["gold_lead"], m * 60) for m in (10, 15, 20) if m * 60 <= game_end}
    enemy = [o for o in report.get("objective_moments", []) if not o["ours"]]
    near = [o["game_time"] for o in enemy
            if any(r["minutes_before"] == 1 and r["travel_s"] <= NEAR_S
                   for r in o.get("your_team_distance", {}).get(player["champion"], []))]
    costly = [{"game_time": d["game_time"], **what_followed(report, seconds(d["game_time"]))} for d in deaths]
    kills = [{"game_time": k["game_time"], "victim": k["victim"], **what_followed(report, seconds(k["game_time"]))}
             for k in report.get("kills", [])]
    return {"deaths_by_phase": by_phase, "died_with_ready": ready, "gold_lead_at": gold_at,
            "enemy_objectives": [o["game_time"] for o in enemy], "near_enemy_objectives": near,
            "costliest_deaths": sorted(costly, key=lambda m: m["gold"]),  # biggest gold loss first
            "best_kills": sorted(kills, key=lambda m: -m["gold"])[:3]}

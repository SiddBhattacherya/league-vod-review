"""The game summary: counts and rankings computed from a report."""
from vodreview.report.summary import lead_at, summary

GOLD = [{"game_s": 60, "lead": 0}, {"game_s": 660, "lead": 1000}, {"game_s": 2160, "lead": 1000},
        {"game_s": 2220, "lead": -1000}]
REPORT = {
    "player": {"champion": "Garen", "summoners": {"D": "Ignite", "F": "Flash"}},
    "deaths": [{"game_time": "11:51", "cooldowns_before": {"-1s": {"R": 92.0, "Ignite": 175.0, "Flash": "ready"}}},
               {"game_time": "36:00", "cooldowns_before": {"-1s": {"R": "ready", "Ignite": "ready", "Flash": 100.0}}}],
    "kills": [{"game_time": "1:55", "victim": "Camille"}],
    "objectives": [{"game_time": "36:19", "kind": "inhibitor", "what": "mid inhibitor", "ours": False},
                   {"game_time": "37:00", "kind": "baron", "what": "BARON_NASHOR", "ours": False}],
    "objective_moments": [{"game_time": "37:00", "ours": False, "your_team_distance": {
        "Garen": [{"minutes_before": 2, "travel_s": 30}, {"minutes_before": 1, "travel_s": 8}]}}],
    "gold_lead": GOLD,
}


def test_lead_at_interpolates_between_minutes():
    assert lead_at(GOLD, 360) == 500
    assert lead_at(GOLD, 0) == 0 and lead_at(GOLD, 9999) == -1000  # held flat past the ends


def test_summary():
    s = summary(REPORT)
    assert s["deaths_by_phase"] == {"laning": ["11:51"], "mid": [], "late": ["36:00"]}
    assert s["died_with_ready"] == {"Flash": ["11:51"], "R": ["36:00"]}  # Ignite left out: it doesn't save you
    assert s["gold_lead_at"] == {10: 900, 15: 1000, 20: 1000}
    assert s["near_enemy_objectives"] == ["37:00"]  # 8 s away a minute before
    worst = s["costliest_deaths"][0]
    assert worst == {"game_time": "36:00", "gold": -2000, "lost": ["mid inhibitor", "baron"], "took": []}
    assert s["best_kills"] == [{"game_time": "1:55", "victim": "Camille", "gold": 150, "lost": [], "took": []}]

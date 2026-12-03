"""The coach without calling an LLM: what gets sent, and how answers are read."""
import vodreview.coach as coach_module
from vodreview.coach import coach, coach_input

REPORT = {
    "player": {"champion": "Garen", "role": "TOP"},
    "video": "C:/leagueVods/game.mp4",
    "deaths": [{"game_time": "11:51", "killer": "Camille", "video_s": 698.6,
            "cooldowns_before": {"-1s": {"W": 12.0, "R": "ready", "Flash": "cc"}}}],
    "towers_lost": [{"game_time": "26:15", "structure": "bot inner tower", "video_s": 1562.0}],
    "objective_moments": [{"game_time": "44:08", "kind": "baron", "video_s": 2634.7}],
    "enemy_gold_spikes": [{"from": "25:00", "to": "27:00", "start_s": 1500.0, "end_s": 1620.0, "video_s": 1487.0}],
    "minimap": {"MasterYi": [[1575.0, 13500, 5900]]},
}


def test_coach_input():
    sent = coach_input(REPORT)
    assert [m["kind"] for m in sent["moments"]] == ["death", "tower", "objective", "spike"]
    assert sent["moments"][3]["game_time"] == "25:00"  # spikes use their start as the time
    assert all("video_s" not in m and "start_s" not in m for m in sent["moments"])
    assert set(sent) == {"player", "moments"}  # no video path, no minimap track


def test_coach_reads_fenced_json(monkeypatch):
    answer = 'Here you go:\n```json\n{"moments": [{"kind": "death", "game_time": "11:51", "coaching": "x"}], "patterns": ["y"]}\n```'
    monkeypatch.setattr(coach_module, "complete", lambda system, user: answer)
    assert coach(REPORT) == {"moments": [{"kind": "death", "game_time": "11:51", "coaching": "x"}], "patterns": ["y"]}


def test_coach_keeps_non_json_answers(monkeypatch):
    monkeypatch.setattr(coach_module, "complete", lambda system, user: "You should ward more.")
    assert coach(REPORT) == {"raw": "You should ward more."}


def test_cooldowns_in_words():
    """A bare 12.0 was read as 'W available' by a model; words leave no room for that."""
    slots = coach_input(REPORT)["moments"][0]["cooldowns_before"]["-1s"]
    assert slots == {"W": "on cooldown, 12s left (already used)", "R": "ready (not used)",
                     "Flash": "crowd-controlled, can't cast"}
    assert REPORT["deaths"][0]["cooldowns_before"]["-1s"]["W"] == 12.0  # the report itself is unchanged

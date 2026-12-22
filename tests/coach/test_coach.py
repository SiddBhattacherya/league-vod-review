"""The coach without calling an LLM: what gets sent, and how answers are read."""
import json
from pathlib import Path

import vodreview.coach.coach as coach_module
from vodreview.coach.coach import coach, coach_input, slot_story
from vodreview.riot.ddragon import parse_abilities

REPORT = {
    "player": {"champion": "Garen", "role": "TOP"},
    "video": "C:/leagueVods/game.mp4",
    "deaths": [{"game_time": "11:51", "killer": "Camille", "video_s": 698.6,
            # the 11:51 death: R used in the last 5 s, W at the fight's start (-8 s), Flash never, Ignite earlier
            "cooldowns_before": {"-5s": {"W": 16.0, "R": "ready", "Ignite": 179.0, "Flash": "ready"},
                                 "-1s": {"W": 12.0, "R": 92.0, "Ignite": 175.0, "Flash": "ready"}}}],
    "towers_lost": [{"game_time": "26:15", "structure": "bot inner tower", "video_s": 1562.0}],
    "objective_moments": [{"game_time": "44:08", "kind": "baron", "ours": False, "video_s": 2634.7}],
    "enemy_gold_spikes": [{"from": "25:00", "to": "27:00", "start_s": 1500.0, "end_s": 1620.0, "video_s": 1487.0}],
    "minimap": {"MasterYi": [[1575.0, 13500, 5900]]},
    "objectives": [], "kills": [], "gold_lead": [{"game_s": 0, "lead": 0}],  # enough for a summary
}


def test_coach_input():
    sent = coach_input(REPORT)
    assert [m["kind"] for m in sent["moments"]] == ["death", "tower", "objective", "spike"]
    assert sent["moments"][3]["game_time"] == "25:00"  # spikes use their start as the time
    assert all("video_s" not in m and "start_s" not in m for m in sent["moments"])
    assert set(sent) == {"player", "summary", "moments"}  # no video path, no minimap track


def test_coach_reads_fenced_json(monkeypatch):
    answer = 'Here you go:\n```json\n{"moments": [{"kind": "death", "game_time": "11:51", "coaching": "x"}], "patterns": ["y"]}\n```'
    monkeypatch.setattr(coach_module, "complete", lambda system, user: answer)
    assert coach(REPORT) == {"moments": [{"kind": "death", "game_time": "11:51", "coaching": "x"}], "patterns": ["y"]}


def test_coach_drops_made_up_moments(monkeypatch):
    answer = json.dumps({"moments": [], "focus": [
        {"text": "Flash when focused", "moments": ["death 11:51", "death 12:00"]},  # no death at 12:00
        {"text": "Ward more", "moments": ["death 50:00"]}]})  # cites nothing real: dropped
    monkeypatch.setattr(coach_module, "complete", lambda system, user: answer)
    assert coach(REPORT)["focus"] == [{"text": "Flash when focused", "moments": ["death 11:51"]}]


def test_coach_keeps_non_json_answers(monkeypatch):
    monkeypatch.setattr(coach_module, "complete", lambda system, user: "You should ward more.")
    assert coach(REPORT) == {"raw": "You should ward more."}


def test_abilities_in_fight():
    """What happened to each slot, so the model doesn't have to compare two readings (it got that wrong)."""
    death = coach_input(REPORT)["moments"][0]
    assert "cooldowns_before" not in death
    story = death["abilities_in_fight"]
    assert story["R"].startswith("used in the fight")
    assert story["W"].startswith("used 5+ s before death")  # at the start of the fight: HP was dropping from -8 s
    assert story["Ignite"].startswith("used 5+ s before death")
    assert story["Flash"] == "ready and NOT used"
    assert REPORT["deaths"][0]["cooldowns_before"]["-1s"]["W"] == 12.0  # the report itself is unchanged


def test_slot_story_cc_and_used_in_fight():
    assert slot_story("ready", 12.0).startswith("used in the fight")
    assert slot_story("cc", "cc") == "crowd-controlled at the end, couldn't cast"
    assert slot_story(5.0, "ready") == "ready and NOT used"   # came off cooldown in time, still unused


def test_abilities_from_data_dragon():
    garen = json.loads((Path(__file__).parents[1] / "fixtures" / "ddragon" / "Garen.json").read_text())
    known = parse_abilities(garen, "Garen")
    assert known["E"].startswith("Judgment: Garen rapidly spins") and "<" not in known["E"]  # HTML stripped
    assert "shield" in known["W"] and known["passive"].startswith("Perseverance")
    assert coach_input(REPORT, known)["player"]["abilities"] == known

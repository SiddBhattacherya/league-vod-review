"""Write a small, anonymised copy of game 2's Riot data to tests/fixtures/riot/ for the timeline tests."""
import json
from pathlib import Path

from vodreview.riot.api import get_match, get_timeline

MATCH_ID = "NA1_5690104142"
ME = "Garen"
KEEP_EVENTS = {"CHAMPION_KILL", "ELITE_MONSTER_KILL", "BUILDING_KILL", "TURRET_PLATE_DESTROYED"}
EVENT_FIELDS = {"type", "timestamp", "killerId", "victimId", "assistingParticipantIds", "position",
                "killerTeamId", "monsterType", "monsterSubType", "teamId", "buildingType", "towerType", "laneType",
                "bounty", "shutdownBounty"}
FRAME_FIELDS = ("currentGold", "totalGold", "level", "position", "xp", "minionsKilled", "jungleMinionsKilled")
OUT = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "riot"

match, timeline = get_match(MATCH_ID), get_timeline(MATCH_ID)
players = [{"participantId": p["participantId"], "championName": p["championName"], "teamId": p["teamId"],
            "teamPosition": p["teamPosition"],
            "riotIdGameName": "Me" if p["championName"] == ME else f"Player{p['participantId']}",
            "riotIdTagline": "NA1"} for p in match["info"]["participants"]]
frames = [{"timestamp": f["timestamp"],
           "participantFrames": {pid: {k: pf[k] for k in FRAME_FIELDS}
                                 for pid, pf in f["participantFrames"].items()},
           "events": [{k: v for k, v in e.items() if k in EVENT_FIELDS}
                      for e in f["events"] if e["type"] in KEEP_EVENTS]}
          for f in timeline["info"]["frames"]]

OUT.mkdir(parents=True, exist_ok=True)
(OUT / f"{MATCH_ID}_match.json").write_text(json.dumps({"info": {"participants": players}}, indent=1))
(OUT / f"{MATCH_ID}_timeline.json").write_text(json.dumps({"info": {"frames": frames}}, indent=1))

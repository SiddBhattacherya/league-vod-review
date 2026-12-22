"""Turn Riot match + timeline JSON into a flat list of game events: kills, objectives, buildings."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    time_s: float              # game time
    kind: str                  # "kill", "dragon", "baron", "herald", "grubs", "tower", "inhibitor", ...
    team: int                  # team credited with it: 100 (blue) or 200 (red)
    killer: str | None         # champion name; None if a minion/tower/monster got it
    victim: str                # champion for kills, else what died, e.g. "HEXTECH_DRAGON", "top outer tower"
    assists: tuple[str, ...]
    position: tuple[int, int]  # map coordinates, 0 to ~15000


MONSTERS = {"DRAGON": "dragon", "BARON_NASHOR": "baron", "RIFTHERALD": "herald", "HORDE": "grubs"}
BUILDINGS = {"TOWER_BUILDING": "tower", "INHIBITOR_BUILDING": "inhibitor"}
LANES = {"TOP_LANE": "top", "MID_LANE": "mid", "BOT_LANE": "bot"}
TOWERS = {"OUTER_TURRET": "outer tower", "INNER_TURRET": "inner tower", "BASE_TURRET": "inhibitor tower"}


def building_name(e):
    """'top outer tower', 'mid inhibitor', 'nexus tower', ... from a BUILDING_KILL event."""
    if e["buildingType"] == "INHIBITOR_BUILDING":
        return f"{LANES[e['laneType']]} inhibitor"
    if e["towerType"] == "NEXUS_TURRET":
        return "nexus tower"  # the two by the nexus aren't in a lane
    return f"{LANES[e['laneType']]} {TOWERS[e['towerType']]}"


def find_player(match, riot_id):
    """The participant dict for a Riot ID like 'Name#NA1'."""
    name, tag = riot_id.lower().split("#")
    for p in match["info"]["participants"]:
        if p["riotIdGameName"].lower() == name and p["riotIdTagline"].lower() == tag:
            return p
    raise ValueError(f"{riot_id} is not in this match")


def events(match, timeline):
    players = match["info"]["participants"]
    champ = {p["participantId"]: p["championName"] for p in players}
    team = {p["participantId"]: p["teamId"] for p in players}
    out = []
    for frame in timeline["info"]["frames"]:
        for e in frame["events"]:
            t = e["timestamp"] / 1000
            killer = champ.get(e.get("killerId"))  # killerId 0 = minion, tower or execute
            assists = tuple(champ[i] for i in e.get("assistingParticipantIds", []))
            pos = (e["position"]["x"], e["position"]["y"]) if "position" in e else (0, 0)
            if e["type"] == "CHAMPION_KILL":
                victim = e["victimId"]
                out.append(Event(t, "kill", 300 - team[victim], killer, champ[victim], assists, pos))
            elif e["type"] == "ELITE_MONSTER_KILL":
                kind = MONSTERS.get(e["monsterType"], e["monsterType"].lower())
                what = e.get("monsterSubType", e["monsterType"])
                out.append(Event(t, kind, e["killerTeamId"], killer, what, assists, pos))
            elif e["type"] == "BUILDING_KILL":
                kind = BUILDINGS[e["buildingType"]]
                out.append(Event(t, kind, 300 - e["teamId"], killer, building_name(e), assists, pos))
    return out


def deaths(events, champion):
    return [e for e in events if e.kind == "kill" and e.victim == champion]

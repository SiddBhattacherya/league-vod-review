"""Where champions are on Summoner's Rift: map coordinates (0 to ~15000) -> top / mid / bot / jungle / base.

Blue base is the bottom-left corner, red base the top-right. Top lane runs up the left edge and along
the top edge; bot lane along the bottom edge and up the right edge; mid is the diagonal between the bases.
"""


def zone(x, y):
    if (x < 4300 and y < 4300) or (x > 10500 and y > 10500):
        return "base"    # the corner squares holding each team's base
    if x < 2500 or y > 12500:
        return "top"     # near the left or top edge
    if y < 2500 or x > 12500:
        return "bot"     # near the bottom or right edge
    if abs(x - y) < 1500:
        return "mid"     # near the diagonal from base to base
    return "jungle"      # everything else, river included


def positions_at(match, timeline, game_s):
    """{champion: (x, y)} for all 10 players, from the per-minute snapshot nearest to game_s."""
    frame = min(timeline["info"]["frames"], key=lambda f: abs(f["timestamp"] / 1000 - game_s))
    out = {}
    for p in match["info"]["participants"]:
        pos = frame["participantFrames"][str(p["participantId"])]["position"]
        out[p["championName"]] = (pos["x"], pos["y"])
    return out


def zones_at(match, timeline, game_s):
    """{champion: zone} for all 10 players, from the per-minute snapshot nearest to game_s."""
    return {c: zone(*xy) for c, xy in positions_at(match, timeline, game_s).items()}

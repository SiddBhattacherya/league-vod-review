"""Local web server for the review UI: the reports from `analyze`, and the videos they point to."""
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from vodreview import storage
from vodreview.report.summary import seconds, summary
from vodreview.riot.api import get_match, get_timeline
from vodreview.riot.ddragon import item_prices, version_for
from vodreview.riot.items import loadout
from vodreview.settings import settings

LOST_KINDS = ("dragon", "baron", "herald")  # enemy objectives that get a "Lost ..." card

app = FastAPI()


def load_report(match_id):
    try:
        return storage.load_report(match_id)
    except (ValueError, FileNotFoundError):  # not a match id, or never analysed
        raise HTTPException(404, f"no report for {match_id}: run `python -m vodreview analyze` first") from None


@app.get("/api/reports")
def list_reports():
    return storage.list_reports()


@app.get("/api/reports/{match_id}")
def get_report(match_id: str):
    report = load_report(match_id)
    report["summary"] = summary(report)  # worked out on every load, so it follows the code without re-analysing
    # items, level and gold at each death, for you and everyone credited with the kill (from the cached Riot files)
    match, timeline = get_match(match_id), get_timeline(match_id)
    report["ddragon_version"] = version = version_for(match)
    prices = item_prices(version)
    for d in report["deaths"]:
        t = seconds(d["game_time"])
        fighters = [report["player"]["champion"], *[c for c in [d["killer"], *d["assists"]] if c]]
        d["loadouts"] = [loadout(match, timeline, c, t, prices) for c in fighters]
    # and for all 10 players at each objective the enemy took, your team first: should you have fought for it?
    players = match["info"]["participants"]
    my_team = next(p["teamId"] for p in players if p["championName"] == report["player"]["champion"])
    for o in report.get("objective_moments", []):
        if not o["ours"] and o["kind"] in LOST_KINDS:
            t = seconds(o["game_time"])
            o["loadouts"] = [{**loadout(match, timeline, p["championName"], t, prices), "ours": p["teamId"] == my_team}
                             for p in sorted(players, key=lambda p: p["teamId"] != my_team)]
    return report


@app.get("/api/reports/{match_id}/video")
def get_video(match_id: str):
    load_report(match_id)  # 404 if there's no report
    return FileResponse(storage.video_path(match_id), media_type="video/mp4")


# the built review page, at /. Mounted last, so the /api routes above are matched first.
if settings().frontend_dist.exists():
    app.mount("/", StaticFiles(directory=settings().frontend_dist, html=True), name="frontend")

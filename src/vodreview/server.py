"""Local web server for the review UI: the reports from `analyze`, and the videos they point to."""
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from vodreview.report import REPORT_DIR

FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"  # made by `npm run build`

app = FastAPI()


def load_report(match_id):
    path = REPORT_DIR / f"{match_id}.json"
    if not path.exists():
        raise HTTPException(404, f"no report for {match_id}: run `python -m vodreview analyze` first")
    return json.loads(path.read_text())


@app.get("/api/reports")
def list_reports():
    return sorted(p.stem for p in REPORT_DIR.glob("*.json"))


@app.get("/api/reports/{match_id}")
def get_report(match_id: str):
    return load_report(match_id)


@app.get("/api/reports/{match_id}/video")
def get_video(match_id: str):
    return FileResponse(load_report(match_id)["video"], media_type="video/mp4")


# the built review page, at /. Mounted last, so the /api routes above are matched first.
if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")

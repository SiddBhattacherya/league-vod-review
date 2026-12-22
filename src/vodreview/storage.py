"""Where reports and videos are kept. The rest of the code goes through these functions and never opens the files
itself, so moving to online storage later (Cloudflare R2) only changes this file. For now: local disk,
one JSON file per game in data/reports/, and the video wherever the report says it was recorded."""
import json
import re
from pathlib import Path

from vodreview.settings import settings

MATCH_ID = re.compile(r"[A-Z0-9]+_\d+")  # e.g. NA1_5690104142 (platform _ game number)


def _report_path(match_id):
    # a match id becomes part of a file path (and later a storage key): refuse anything else, like "../.env"
    if not MATCH_ID.fullmatch(match_id):
        raise ValueError(f"not a match id: {match_id!r}")
    return settings().data_dir / "reports" / f"{match_id}.json"


def list_reports():
    """The match ids that have a report, sorted."""
    return sorted(p.stem for p in (settings().data_dir / "reports").glob("*.json"))


def has_report(match_id):
    return _report_path(match_id).exists()


def load_report(match_id):
    """The saved report (FileNotFoundError if there is none)."""
    return json.loads(_report_path(match_id).read_text())


def save_report(match_id, report):
    """Save the report, replacing any earlier one; returns where it went (for messages)."""
    path = _report_path(match_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=1))
    return path


def video_path(match_id):
    """The recording the report was made from."""
    return Path(load_report(match_id)["video"])

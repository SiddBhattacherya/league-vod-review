"""Command line: python -m vodreview analyze <video> <match_id> | coach <match_id> | serve"""
import argparse
from pathlib import Path

from vodreview import storage
from vodreview.report.build import analyze
from vodreview.settings import settings


def main():
    parser = argparse.ArgumentParser(prog="vodreview")
    commands = parser.add_subparsers(dest="command", required=True)
    a = commands.add_parser("analyze", help="find your deaths in a recording and collect the context around each")
    a.add_argument("video", type=Path)
    a.add_argument("match_id")
    c = commands.add_parser("coach", help="ask the LLM in .env for coaching on an analysed game")
    c.add_argument("match_id")
    commands.add_parser("serve", help="start the review UI at http://localhost:8000")
    args = parser.parse_args()

    if args.command == "coach":
        from vodreview.coach.coach import coach
        if not storage.has_report(args.match_id):
            parser.error(f"no report for {args.match_id}: run `analyze` first")
        report = storage.load_report(args.match_id)
        print("asking the model, this usually takes 1-2 minutes...", flush=True)
        report["coaching"] = coach(report)
        path = storage.save_report(args.match_id, report)
        n = len(report["coaching"].get("moments", []))
        print(f"coaching for {n} moments -> {path}" if n else f"model answer wasn't JSON, saved as raw text -> {path}")
        return

    if args.command == "serve":
        import uvicorn
        if not settings().frontend_dist.exists():
            print("frontend not built yet: run `npm run build` in frontend/ (API only for now)")
        print("review UI: http://localhost:8000")
        uvicorn.run("vodreview.api.app:app", host="127.0.0.1", port=8000)
        return

    riot_id = settings().riot_id
    if not riot_id:
        parser.error("RIOT_ID missing: add RIOT_ID=Name#TAG to .env")
    report = analyze(args.video, args.match_id, riot_id)

    out = storage.save_report(args.match_id, report)
    print(f"{len(report['deaths'])} deaths -> {out}")


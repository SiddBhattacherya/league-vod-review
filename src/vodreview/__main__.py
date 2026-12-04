"""Command line: python -m vodreview analyze <video> <match_id> | coach <match_id> | serve"""
import argparse
import json
import os
from pathlib import Path

from dotenv import load_dotenv

from vodreview.report import REPORT_DIR, analyze, to_markdown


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
        from vodreview.coach import coach
        path = REPORT_DIR / f"{args.match_id}.json"
        if not path.exists():
            parser.error(f"no report for {args.match_id}: run `analyze` first")
        report = json.loads(path.read_text())
        print("asking the model, this usually takes 1-2 minutes...", flush=True)
        report["coaching"] = coach(report)
        path.write_text(json.dumps(report, indent=1))
        n = len(report["coaching"].get("moments", []))
        print(f"coaching for {n} moments -> {path}" if n else f"model answer wasn't JSON, saved as raw text -> {path}")
        return

    if args.command == "serve":
        import uvicorn
        from vodreview.server import FRONTEND_DIST
        if not FRONTEND_DIST.exists():
            print("frontend not built yet: run `npm run build` in frontend/ (API only for now)")
        print("review UI: http://localhost:8000")
        uvicorn.run("vodreview.server:app", host="127.0.0.1", port=8000)
        return

    load_dotenv()
    riot_id = os.environ.get("RIOT_ID")
    if not riot_id:
        parser.error("RIOT_ID missing: add RIOT_ID=Name#TAG to .env")
    report = analyze(args.video, args.match_id, riot_id)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORT_DIR / args.match_id
    out.with_suffix(".json").write_text(json.dumps(report, indent=1))
    out.with_suffix(".md").write_text(to_markdown(report))
    print(f"{len(report['deaths'])} deaths -> {out}.json, {out}.md")


if __name__ == "__main__":
    main()

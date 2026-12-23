"""Read a synthetic case with human, replayed, or local proposals.
Book: Chapter 10, section 10.2
Run: python lab.py investigate --source manual
"""
import argparse
import json
import os
from pathlib import Path
from shutil import copyfile

from agent import INCIDENT, KINDS, ROWS, investigate
from record import GOAL, local, replay
from tools import query

HERE = Path(__file__).resolve().parent


def manual(context):
    print("Incident:", context["incident"], "| Goal:", context["goal"])
    if context["observations"]:
        print("Previous:", json.dumps(context["observations"][-1]))
    return json.loads(input("Proposal JSON: "))


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    tool = sub.add_parser("inspect-tool")
    tool.add_argument("kind", choices=KINDS)
    run = sub.add_parser("investigate")
    run.add_argument("--source", choices=("manual", "replay", "local"), required=True)
    run.add_argument("--limit", type=int, choices=(1, 2, 3), default=3)
    run.add_argument("--goal", default=GOAL)
    run.add_argument("--case", choices=("success", "failure"), default="success")
    sub.add_parser("save-tools")
    args = parser.parse_args()
    folder = Path(os.environ["OPS_RUN"])
    if args.command == "inspect-tool":
        print(json.dumps(query(args.kind, ROWS, INCIDENT), indent=2))
        return
    if args.command == "save-tools":
        copyfile(HERE / "tools.py", folder / "tools.py")
        print("Saved tools.py")
        return
    if args.source == "manual":
        result = investigate(ROWS, INCIDENT, manual, args.limit, args.goal)
    elif args.source == "replay":
        limit = args.limit
        result = replay(ROWS, limit, args.goal, HERE / f"{args.case}.json")
    else:
        result = local(folder, args.limit, args.goal)
    for step in result["steps"]:
        ids = [row["id"] for row in step.get("observed", [])]
        print("proposal=", step["proposal"], "ids=", ids)
    print("stop=", result["stop"])
    with (folder / "investigations.jsonl").open("a") as stream:
        print(json.dumps(dict(source=args.source, **result)), file=stream)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError, EOFError) as exc:
        raise SystemExit(str(exc))

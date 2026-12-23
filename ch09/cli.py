"""Run the two-night diagnosis lab on local services.
Book: Chapter 9, section 9.1
Run: python ch09/cli.py calibrate
"""
import argparse
import json
import subprocess
from urllib.error import URLError

from cases import ROOT, call, change, compare, current, event, load, open_case, stamp
from evidence import show
from sampling import fetch
from search import run
from sql_demo import experiment


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("calibrate")
    sub.add_parser("evidence")
    case = sub.add_parser("case")
    case.add_argument("action", choices=["open", "close"])
    case.add_argument("night", nargs="?", choices=["amber", "blue"])
    sub.add_parser("compare").add_argument("--order", required=True, choices=["O-17"])
    dep = sub.add_parser("dependency")
    dep.add_argument("action", choices=["probe", "restore"])
    dep.add_argument("--timeout-ms", type=float, default=1000)
    sub.add_parser("rollback")
    for name in ("predict", "recommend", "judge"):
        sub.add_parser(name).add_argument("text")
    search = sub.add_parser("search")
    search.add_argument("index", choices=["indexed", "scan"])
    search.add_argument("network_ms", type=int, choices=range(0, 201), metavar="0..200")
    search.add_argument("--defect", choices=["missing", "changed"])
    args = parser.parse_args()
    if args.cmd == "calibrate":
        return experiment()
    if args.cmd == "search":
        return print(json.dumps(run(args.index, args.network_ms, args.defect)))
    if args.cmd == "case" and args.action == "open":
        if not args.night:
            parser.error("choose amber or blue")
        return open_case(args.night)
    directory = current()
    state = load(directory / "conditions.json")
    if args.cmd == "evidence":
        return show(directory)
    if args.cmd == "case":
        return call(directory, "pair", "down")
    if args.cmd in ("predict", "recommend", "judge"):
        if not args.text.strip():
            parser.error("write your own observation")
        events = [json.loads(line) for line in (directory / "events.jsonl").read_text().splitlines()]
        actions = [entry["action"] for entry in events]
        if args.cmd == "predict" and "target" in actions:
            parser.error("prediction window closed; open a fresh case")
        if args.cmd == "recommend" and ("target" not in actions or "rollback" in actions):
            parser.error("record the comparison and seal advice before rollback")
        if args.cmd == "judge" and "rollback-3" not in actions:
            parser.error("collect all three verification rounds")
        event(directory, args.cmd, args.text)
        references = {entry["action"]: entry["data"]["raw"][1]["request_id"] for entry in events
                      if isinstance(entry["data"], dict) and entry["data"].get("raw")}
        with (ROOT / "judgment.jsonl").open("a") as stream:
            stream.write(json.dumps(dict(time=stamp(), case=directory.name, stage=args.cmd,
                                         text=args.text, evidence=references), ensure_ascii=False) + "\n")
        return print("saved judgment.jsonl", directory.name, args.cmd)
    if args.cmd == "compare":
        return compare(directory, state)
    if args.cmd == "rollback":
        return change(directory, state, "rollback")
    if args.action == "restore":
        return change(directory, state, "restore")
    url = load(directory / "pair.json")["shipping"] + "/quote"
    try:
        data, elapsed = fetch(url, args.timeout_ms / 1000)
    except (TimeoutError, URLError):
        data, elapsed = "unknown: no response before deadline", None
    event(directory, "dependency", dict(url=url, data=data, elapsed_ms=elapsed))
    print("endpoint=", url, "response=", data, "elapsed_ms=", elapsed)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc))

"""Run a selected tracing experiment in the active directory.
Book: Chapter 4, section 4.1
Run: python lab.py logs
"""
import argparse
import asyncio
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path

from observe import fanout, log_pair, nested, provider
from services import trip


def save(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n")


def read_spans(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def correlate(folder, mode):
    source = folder / (mode + "-http.json")
    if not source.exists():
        raise SystemExit("Run http " + mode + " first.")
    data = json.loads(source.read_text())
    w = data["window"]
    matches = [r for r in data["logs"] if r["service"] == w["service"]
               and r["version"] == w["version"] and w["start"] < r["time"] <= w["end"]]
    print("window", w["service"], w["version"], w["start"], w["end"], w["timezone"])
    spans = read_spans(folder / (mode + "-spans.jsonl"))
    for row in matches:
        ids = [s["name"] for s in spans if s["trace_id"] == row["trace_id"]]
        print(row["request_id"], row["event"], row["trace_id"], ids)
    if spans:
        child = next(s for s in spans if s["name"] == "quote")
        start = datetime.fromtimestamp(child["begin_ns"]/1e9, timezone.utc)
        print("quote clock +2s (display simulation):", (start+timedelta(seconds=2)).isoformat())
        print("quote local duration ms:", round((child["end_ns"]-child["begin_ns"])/1e6, 3))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="cmd", required=True)
    logs = cmds.add_parser("logs")
    logs.add_argument("--request")
    cmds.add_parser("trace")
    for name in ["http", "correlate"]:
        cmds.add_parser(name).add_argument("mode", choices=["broken", "linked", "unsampled"])
    tasks = cmds.add_parser("tasks")
    tasks.add_argument("--missing", choices=["address", "inventory", "none"], default="address")
    tasks.add_argument("--swap", action="store_true")
    args = parser.parse_args()
    folder = Path(os.environ["OPS_RUN"])
    if args.cmd == "logs":
        path = folder / "events.jsonl"
        if not path.exists():
            rows = asyncio.run(log_pair())
            path.write_text("".join(json.dumps(row)+"\n" for row in rows))
        for row in read_spans(path):
            if not args.request or row["request_id"] == args.request:
                print(row["time"], row["request_id"], row["event"])
        return
    if args.cmd == "correlate":
        return correlate(folder, args.mode)
    prefix = getattr(args, "mode", args.cmd)
    path = folder / (prefix + "-spans.jsonl")
    with path.open("w") as stream:
        owner = provider(stream, prefix != "unsampled")
        try:
            if args.cmd == "trace":
                nested(owner)
            elif args.cmd == "http":
                rows, result = trip(owner, prefix != "broken")
                save(folder / (prefix+"-http.json"), dict(**result, logs=rows))
                print("HTTP", result["status"], "header", result["received"])
                print("orders", rows[0]["trace_id"], "shipping", result["downstream"])
            else:
                events = asyncio.run(fanout(owner, args.missing, args.swap))
                save(folder / "tasks.json", events)
                for row in events:
                    print(row["task"], row["event"], row["ms"])
        finally:
            owner.shutdown()
    spans = read_spans(path)
    print("exported spans:", len(spans))
    if args.cmd == "trace":
        for row in spans:
            print(row["name"], row["trace_id"], row["span_id"], row["parent"])
            print("  ns", row["begin_ns"], row["end_ns"])


if __name__ == "__main__":
    main()

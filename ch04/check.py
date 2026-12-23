"""Verify timeline evidence and report fields.
Book: Chapter 4, section 4.5
Run: python ch04/check.py work/run-001
"""
import json
from pathlib import Path
import sys


def check(folder):
    report = (folder / "timeline.txt").read_text()
    record = json.loads((folder / "linked-http.json").read_text())
    row = record["logs"][0]
    spans = [json.loads(s) for s in (folder / "linked-spans.jsonl").read_text().splitlines()]
    names = {s["name"]: s for s in spans if s["trace_id"] == row["trace_id"]}
    if names["quote"]["parent"] != names["get-quote"]["span_id"]:
        raise ValueError("Check the shipping parent.")
    for token in [row["request_id"], row["trace_id"], "wait=", "gap=", "next="]:
        if token not in report:
            raise ValueError("Missing report field: " + token)
    events = json.loads((folder / "tasks.json").read_text())
    if not any(e["task"] == "join" and e["event"] == "end" for e in events):
        raise ValueError("Missing join end.")
    for line in ("wait=", "gap=", "next="):
        if not any(s.startswith(line) and s[len(line):].strip() for s in report.splitlines()):
            raise ValueError("Empty report field: " + line)
    print("Timeline files and identifiers matched. Review the three judgments by hand.")


if __name__ == "__main__":
    try:
        check(Path(sys.argv[1]))
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(str(error))

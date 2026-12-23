"""Check the downstream parent in each propagation mode.
Book: Chapter 4, section 4.3
Run: python solutions/ch04/parents.py work/run-001
"""
import json
from pathlib import Path
import sys

for mode in ("broken", "linked"):
    file = Path(sys.argv[1]) / (mode + "-spans.jsonl")
    rows = {s["name"]: s for s in map(json.loads, file.read_text().splitlines())}
    child, caller = rows["quote"], rows["get-quote"]
    linked = caller["trace_id"] == child["trace_id"] and caller["span_id"] == child["parent"]
    print(mode, "linked" if linked else "independent roots")
    assert linked == (mode == "linked")

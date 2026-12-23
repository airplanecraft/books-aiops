"""Measure the known waits and name any missing endpoint.
Book: Chapter 4, section 4.5
Run: python solutions/ch04/waits.py work/run-001
"""
import json
from pathlib import Path
import sys

events = json.loads((Path(sys.argv[1]) / "tasks.json").read_text())
times = {(row["task"], row["event"]): row["ms"] for row in events}
for task in ("inventory", "address", "join"):
    if (task, "end") not in times:
        print(task, "end missing; collect at completion")
        continue
    print(task, "observed ms", round(times[task, "end"] - times[task, "start"], 3))

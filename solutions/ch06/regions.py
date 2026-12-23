"""Check a changed region against the recorded fixture.
Book: Chapter 6, section 6.5
Run: python solutions/ch06/regions.py
"""
import csv
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "ch06"))
from events import correlate

with (root / "ch06/batch.csv").open() as stream:
    rows = list(csv.DictReader(stream))
for row in rows:
    row["second"] = int(row["second"])
    if row["id"] == "Q2":
        row["region"] = "west"
events = correlate(rows, [("worker", "queue")])
for event in events:
    print(*event["raw_ids"])
assert any(set(event["raw_ids"]) == {"Q2", "W1"} for event in events)

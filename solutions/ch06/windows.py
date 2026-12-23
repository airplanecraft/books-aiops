"""Compare a short window with the same topology and input.
Book: Chapter 6, section 6.5
Run: python solutions/ch06/windows.py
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
for window in (3, 30):
    print(window, [g["raw_ids"] for g in correlate(rows, [("worker", "queue")], window)])

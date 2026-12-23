"""Summarize confirmed recovery times and interrupted observation.
Book: Chapter 13, section 13.4
Run: python solutions/ch13/windows.py
"""
from pathlib import Path
import sys
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch13"))
from evaluate import duration

events = [[(1, False), (2, False), (3, True), (4, True), (5, True)],
          [(0, False), (1, True), (2, True)],
          [(2, False), (3, True), (4, True), (5, True)]]


def report():
    values = [duration(event) for event in events]
    print(values, "closed mean", mean(v for v in values if v is not None),
          "open", values.count(None))


report()
events[2][2] = (4, False)
report()

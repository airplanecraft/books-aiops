"""Measure all four search treatments while holding one factor fixed at a time.
Book: Chapter 9, section 9.5
Run: python solutions/ch09/matrix.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch09"))
from search import run

for delay in (40, 0):
    for index in ("scan", "indexed"):
        result = run(index, delay, None)
        assert result["comparable"]
        print(index, delay, result["plan"], result["median_ms"])

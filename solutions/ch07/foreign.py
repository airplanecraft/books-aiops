"""A real ID from the other event cannot substantiate this claim.
Book: Chapter 7, section 7.3
Run: python solutions/ch07/foreign.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch07"))
from material import HERE, material
from triage import verify

case = material(HERE / "snapshot", "queue")
claims = [dict(case["rows"][0], id="C1"), case["rows"][-1]]
print(verify(dict(observations=claims, candidate="unknown", next_check="Inspect Q3"), case))
claims[0] = dict(case["rows"][0], version="v99")
print(verify(dict(observations=claims, candidate="unknown", next_check="Inspect Q3"), case))

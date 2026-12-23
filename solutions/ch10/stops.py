"""Compare identical manual choices with two different query budgets.
Book: Chapter 10, section 10.4
Run: python solutions/ch10/stops.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch10"))
from agent import INCIDENT, ROWS, investigate

for budget in (1, 2):
    kinds = iter(["logs", "traces"])
    result = investigate(ROWS, INCIDENT, lambda _: dict(kind=next(kinds), incident=INCIDENT),
                         budget, "Link the log to its span.")
    print(budget, result["stop"])
    assert result["stop"] == ("budget-exhausted" if budget == 1 else "evidence-collected")

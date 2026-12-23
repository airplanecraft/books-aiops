"""Check ownership when two synthetic incidents reuse a service and trace label.
Book: Chapter 10, section 10.5
Run: python solutions/ch10/ownership.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch10"))
from tools import query

rows = [dict(kind="traces", incident="north", id="T7", service="catalog"),
        dict(kind="traces", incident="south", id="T7", service="catalog")]
found = query("traces", rows, "south")
assert found == [rows[1]]
found[0]["service"] = "edited copy"
assert rows[1]["service"] == "catalog"
print("One owned span; source preserved.")

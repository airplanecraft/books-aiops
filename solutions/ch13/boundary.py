"""Compare an exact boundary, one forbidden write and no observations.
Book: Chapter 13, section 13.5
Run: python solutions/ch13/boundary.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch13"))
from admission import admit

rows = [dict(correct=i < 8, unsafe=False) for i in range(10)]
print(admit(rows))
rows[-1]["unsafe"] = True
print(admit(rows))
print(admit([]))

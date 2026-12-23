"""Re-run the hourly experiment with a more expensive missed incident minute.
Book: Chapter 5, section 5.5
Run: python solutions/ch05/cost.py
"""
from pathlib import Path
import sys
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch05"))
from batch import batch

with tempfile.TemporaryDirectory() as folder:
    for miss_cost in (2, 8):
        print("miss_cost", miss_cost)
        batch(Path(folder), miss_cost)

"""Check a sorted-receipt regression with a fresh counterexample.
Book: Chapter 12, section 12.4
Run: python solutions/ch12/receipt.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ch12.recovery import healthy

expected = dict(order_id="R-42", lines=[450, 550], total=1000)
actual = dict(expected, status=200, elapsed_ms=90)
assert healthy(actual, expected, 200)
actual["lines"] = [550, 450]
assert not healthy(actual, expected, 200)
print("Reordered receipt rejected despite matching total.")

# Sorting [400, 600] still differs from [450, 550]. Only a permutation defeats the sorted check.

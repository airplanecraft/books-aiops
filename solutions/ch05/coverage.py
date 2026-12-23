"""Count one withheld score and the remaining covered positives separately.
Book: Chapter 5, section 5.4
Run: python solutions/ch05/coverage.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch05"))
from detect import counts, ratio

labels = [1, 1, 0, 0]
scores = [5, None, 4, 1]
observed = counts(scores, labels, range(4), 3)
print(observed)
print("coverage", ratio(3, 4), "covered recall", ratio(1, 1))
print("confirmed positive alarms / all known positives", ratio(1, 2))

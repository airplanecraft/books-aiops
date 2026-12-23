"""Compare a count-based allowance at two objectives.
Book: Chapter 2, section 2.2
Run: python solutions/ch02/target.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ch02.sli import budget

if __name__ == "__main__":
    for target in (90, 95):
        allowed, remaining = budget(20, 2, target)
        print(f"target={target} allowed={allowed} remaining={remaining}")

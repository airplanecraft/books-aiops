"""Report a measured human side and leave the absent model side unmeasured.
Book: Chapter 14, section 14.5
Run: python solutions/ch14/missing_side.py COMPARISON.json
"""
import argparse
import json
from pathlib import Path


def report(score):
    total = score["windows"]
    wrong = score["human_errors"]
    if type(total) is not int or type(wrong) is not int or not 0 <= wrong <= total or not total:
        raise ValueError("A measured result needs a nonempty denominator")
    return f"Human errors: {wrong}/{total}. Model effect: unmeasured."


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("comparison", type=Path)
    print(report(json.loads(p.parse_args().comparison.read_text())))

"""Read personal baseline records and run offline exercises.
Book: Chapter 13, section 13.3
Run: python lab.py eval --sources
"""
import argparse
import json
from pathlib import Path
from evaluate import gate, timing
from paired import evaluate
from scenarios import split, freeze, holdout


def baseline():
    path = Path("project/09/judgment.jsonl")
    if not path.is_file():
        print("No personal chapter 09 trail. Recorded lab-17 trials remain available.")
        return
    for line in path.read_text().splitlines():
        row = json.loads(line)
        print(row["case"], row["stage"], row["text"], "evidence", len(row["evidence"]))


def sources():
    print("lab-17 manual-mode=1 fixed-replay=2 live=0 budget=2")
    print("chapter-09 judgment: separate incidents, outside the paired denominator")


def main():
    commands = {"sources": sources, "baseline": baseline, "pair": evaluate,
                "timing": timing, "gate": gate, "split": split, "freeze": freeze, "holdout": holdout}
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["eval"])
    group = parser.add_mutually_exclusive_group(required=True)
    for flag in commands:
        group.add_argument("--" + flag, dest="mode", action="store_const", const=flag)
    commands[parser.parse_args().mode]()


if __name__ == "__main__":
    main()

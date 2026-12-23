"""Make the negative control for an independently exported desk bundle.
Book: Chapter 12, section 12.5
Run: python solutions/ch12/review.py desk2-review.bundle.json missing.json
"""
import json
import sys
from pathlib import Path


def remove_refusal_check(original, destination):
    data = json.loads(original.read_text())
    records = data["records"]
    remaining = [row for row in records if row["event"] != "blocked"]
    if len(remaining) == len(records):
        raise ValueError("The bundle lacks a blocked attempt.")
    data["records"] = remaining
    with destination.open("x") as output:
        json.dump(data, output, indent=2)


if __name__ == "__main__":
    remove_refusal_check(Path(sys.argv[1]), Path(sys.argv[2]))

# Both cases use R0. Pair the incident name with the evidence ID before citing a reading.

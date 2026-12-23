"""Change two line items without changing their sum in a separate copy.
Book: Chapter 14, section 14.4
Run: python solutions/ch14/line_items.py BUNDLE CHANGED
"""
import argparse
import json
from pathlib import Path


def change(bundle):
    last = next(r for r in reversed(bundle["records"]) if r["event"] == "probe")
    lines = last["observation"]["lines"]
    partner = next(i for i, value in enumerate(lines) if value != lines[0])
    lines[0], lines[partner] = lines[partner], lines[0]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("bundle", type=Path)
    p.add_argument("changed", type=Path)
    args = p.parse_args()
    data = json.loads(args.bundle.read_text())
    change(data)
    with args.changed.open("x") as output:
        json.dump(data, output)

"""Prepare an unscored client worksheet for a second reader.
Book: Chapter 14, section 14.5
Run: python ch14/worksheet.py BUNDLE OUTPUT.json
"""
import argparse
import json
from pathlib import Path


def worksheet(bundle):
    case = bundle["state"]["case"]
    contract = {key: case[key] for key in ("order_id", "lines", "limit_ms")}
    windows = {str(r["sequence"]): dict(observed=r["observation"], healthy=None, wait_s=None,
                                        handoff=None)
               for r in bundle["records"] if r["event"] == "probe"}
    return dict(input=bundle["records"][0]["case"], expected=contract, windows=windows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("bundle", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("x") as target:
        json.dump(worksheet(json.loads(args.bundle.read_text())), target, indent=2)

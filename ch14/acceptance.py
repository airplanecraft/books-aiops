"""Replay one synthetic handoff in a clean room and challenge the result.
Book: Chapter 14, section 14.4
Run: python ch14/acceptance.py TRANSFER BUNDLE
"""
import argparse
import copy
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def variations(bundle):
    records = bundle["records"]
    if bundle["state"]["case"]["incident"] != "stock":
        raise ValueError("Use the inventory handoff.")
    for label in ("missing record", "missing approval", "wrong detail", "practice origin"):
        changed = copy.deepcopy(bundle)
        rows = changed["records"]
        if label == "missing record":
            del rows[1]
        elif label == "missing approval":
            rows[:] = [r for r in rows if r["event"] != "approve"]
            for i, row in enumerate(rows):
                row["sequence"] = i
        elif label == "wrong detail":
            probe = next(r for r in reversed(rows) if r["event"] == "probe")
            probe["observation"]["lines"] = probe["observation"]["lines"][::-1]
            if probe["observation"]["lines"] == records[probe["sequence"]]["observation"]["lines"]:
                raise ValueError("Need distinguishable line items.")
        else:
            rows[0]["origin"]["type"] = "practice"
        yield label, changed


def run(transfer, bundle_path):
    bundle = json.loads(bundle_path.read_text())
    with tempfile.TemporaryDirectory(prefix="stock-review-") as temp:
        second = Path(temp)
        for name in ("check.py", "references.json", "build.json"):
            shutil.copyfile(transfer / name, second / name)
        for label, candidate in [("original", bundle), *variations(bundle)]:
            path = second / "submission.json"
            path.write_text(json.dumps(candidate))
            result = subprocess.run([sys.executable, "check.py", path.name], cwd=second,
                                    text=True, capture_output=True, check=False)
            message = result.stdout.strip() if not result.returncode else result.stderr.strip()
            print(f"{label}: {message}")
            expected = (result.returncode == 0 if label == "original"
                        else result.returncode != 0 and message.startswith("Rejected:"))
            if not expected:
                raise ValueError(f"Unexpected verdict for {label}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("transfer", type=Path)
    parser.add_argument("bundle", type=Path)
    args = parser.parse_args()
    try:
        run(args.transfer, args.bundle)
    except (ValueError, OSError, KeyError, StopIteration) as error:
        raise SystemExit(str(error)) from None

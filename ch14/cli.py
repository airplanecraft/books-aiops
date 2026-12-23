"""Save verified stock evidence and the human comparison in the chapter run.
Book: Chapter 14, section 14.5
Run: python lab.py handoff TRANSFER BUNDLE SHEET REPORT
"""
import argparse
import json
import os
import shutil
from pathlib import Path
from acceptance import run
from baseline import compare
from receipt import record

parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument("action", choices=["handoff"])
for key in ("transfer", "bundle", "sheet", "report"):
    parser.add_argument(key, type=Path)
args = parser.parse_args()
target = Path(os.environ["OPS_RUN"])
(target / "receipt.json").unlink(missing_ok=True)
(target / "saved.txt").unlink(missing_ok=True)
run(args.transfer, args.bundle)
score = compare(json.loads(args.bundle.read_text()), json.loads(args.sheet.read_text()))
if not args.report.read_text().strip():
    parser.error("Supply the written review")
for path, name in [(args.bundle, "stock.bundle.json"), (args.sheet, "human.json"),
                   (args.report, "handoff.md")]:
    shutil.copyfile(path, target / name)
(target / "comparison.json").write_text(json.dumps(score, indent=2))
record(target)
print(json.dumps(score))

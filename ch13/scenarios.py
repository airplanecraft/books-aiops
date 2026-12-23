"""Separate development families from sealed synthetic admission checks.
Book: Chapter 13, section 13.2
Run: python lab.py eval --split
"""
import json
import os
from hashlib import sha256
from pathlib import Path
from admission import admit


def fingerprint():
    return sha256(Path(__file__).with_name("admission.py").read_bytes()).hexdigest()


def split():
    print("development stale-route: A01 A02; missing-review: B01")
    print("holdout H01 H02: separate generation family; scoring key withheld")


def freeze():
    target = Path(os.environ["OPS_RUN"]) / "candidate.json"
    target.write_text(json.dumps({"sha256": fingerprint()}))
    print("frozen", fingerprint()[:12])


def holdout():
    target = Path(os.environ["OPS_RUN"]) / "candidate.json"
    if not target.is_file() or json.loads(target.read_text())["sha256"] != fingerprint():
        raise SystemExit("Freeze the tested candidate before opening the holdout.")
    key = json.loads(Path(__file__).with_name("scoring.json").read_text())
    for case in key:
        actual = admit(case["rows"])
        print(case["id"], "admitted=", actual, "expected=", case["admitted"])
        if actual != case["admitted"]:
            raise SystemExit("Candidate failed the held-out policy.")

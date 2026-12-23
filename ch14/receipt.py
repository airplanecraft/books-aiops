"""Check that the four files still match the last successful handoff.
Book: Chapter 14, section 14.5
Run: python lab.py finish
"""
from pathlib import Path
from hashlib import sha256
import json

FILES = ("stock.bundle.json", "human.json", "handoff.md", "comparison.json")


def current(root: Path) -> dict[str, str]:
    return {name: sha256((root / name).read_bytes()).hexdigest() for name in FILES}


def record(root: Path) -> None:
    (root / "receipt.json").write_text(json.dumps(current(root), indent=2))


def complete(root: Path) -> bool:
    try:
        return json.loads((root / "receipt.json").read_text()) == current(root)
    except (OSError, ValueError):
        return False

"""Keep exercises isolated in local folders.
Book: Chapter 1, section 1.3
Run: python lab.py status
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

WORK = Path("work")
ACTIVE = WORK / "active.txt"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def locate(name: str) -> Path:
    require(bool(re.fullmatch(r"run-[0-9]{3,}", name)), "Use an ID such as run-001.")
    folder = WORK / name
    require((folder / "chapter.txt").is_file(), "Unknown run. Check work/ or use start 02.")
    return folder


def current() -> Path:
    require(ACTIVE.is_file(), "No active run. Try python lab.py first O-17")
    return locate(ACTIVE.read_text().strip())


def make_run(chapter: str) -> Path:
    WORK.mkdir(exist_ok=True)
    number = 1
    while (WORK / f"run-{number:03}").exists():
        number += 1
    folder = WORK / f"run-{number:03}"
    folder.mkdir()
    (folder / "chapter.txt").write_text(chapter)
    return folder


def status(folder: Path) -> None:
    print("Run:", folder.name)
    print("Chapter:", (folder / "chapter.txt").read_text().strip())
    print("Directory:", folder.as_posix())


def import_records(source: Path) -> None:
    files = ["requests.jsonl", "decision.txt"]
    for name in files:
        require((source / name).is_file(), f"Missing {name} in {source.as_posix()}")
    decision = (source / files[1]).read_text(encoding="utf-8-sig").strip()
    require(bool(decision), "Write your decision in decision.txt first.")
    text = (source / files[0]).read_text(encoding="utf-8")
    try:
        rows = [json.loads(line) for line in text.splitlines()]
        require(len(rows) == 2, "Expected exactly two requests.")
        for row, mode in zip(rows, ["normal", "slow"]):
            require(row["scenario"] == mode and row["order_id"] == rows[0]["order_id"]
                    and row["total"] == sum(row["items"]) and row["status"] == 200
                    and row["latency_ms"] >= 0 and row["threshold_ms"] > 0
                    and row["request_id"] == f'{row["order_id"]}-{mode}', "Check input rows.")
    except (ValueError, KeyError, TypeError):
        raise SystemExit("Invalid request file. Repeat chapter 1 or start 02.") from None
    folder = make_run("02")
    for name in files:
        shutil.copyfile(source / name, folder / name)
    (folder / "source.txt").write_text(source.name)
    ACTIVE.write_text(folder.name)
    print("Imported: 2 requests from", source.name)
    status(folder)


def invoke(folder: Path, *args: str) -> None:
    environment = dict(os.environ, OPS_RUN=str(folder.resolve()), PYTHONPATH=str(Path.cwd()))
    result = subprocess.run([sys.executable, *args], env=environment)
    if result.returncode:
        raise SystemExit(result.returncode)

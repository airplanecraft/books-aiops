"""Manage isolated night shifts from one frozen pair of artifacts.
Book: Chapter 9, section 9.2
Run: python ch09/cli.py case open amber
"""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from sampling import sample

ROOT = Path(os.environ.get("OPS_RUN", ".")).resolve()
CH08 = Path(__file__).resolve().parents[1] / "ch08" / "cli.py"


def stamp():
    return datetime.now(timezone.utc).isoformat()


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def load(path):
    return json.loads(path.read_text())


def call(directory, *args):
    subprocess.run([sys.executable, str(CH08), *args], env=dict(os.environ, OPS_RUN=str(directory)),
                   check=True, stdout=subprocess.DEVNULL)


def current():
    pointer = ROOT / "case-current.json"
    if not pointer.exists():
        raise ValueError("open a case first")
    return ROOT / load(pointer)["path"]


def event(directory, action, payload):
    with (directory / "events.jsonl").open("a") as stream:
        stream.write(json.dumps(dict(time=stamp(), action=action, data=payload)) + "\n")


def measure(directory, label, group, version, threshold):
    result = sample(directory, group, version, threshold)
    event(directory, label, result)
    print(label, *(f"{k}={v}" for k, v in result.items() if k != "raw"))
    return result


def open_case(name):
    ROOT.mkdir(parents=True, exist_ok=True)
    previous = ROOT / "previous" / "artifacts"
    artifacts = previous if (previous / "manifest.json").exists() else Path(__file__).with_name("artifacts")
    frozen = ROOT / "frozen-artifacts"
    if not frozen.exists():
        shutil.copytree(artifacts, frozen)
    if (ROOT / "case-current.json").exists():
        call(current(), "pair", "down")
    cases = ROOT / "cases"
    cases.mkdir(exist_ok=True)
    directory = cases / f"{len(list(cases.iterdir())) + 1:03d}-{name}"
    shutil.copytree(frozen, directory / "artifacts")
    save(ROOT / "case-current.json", dict(path=str(directory.relative_to(ROOT))))
    setting = "on" if name == "amber" else "off"
    call(directory, "pair", "up", "--row-check", setting, "--sql-ms", "8", "--shipping-ms", "0")
    call(directory, "route", "canary")
    baseline = measure(directory, "healthy", "control", "S", None)
    if name == "blue":
        call(directory, "pair", "shipping", "--ms", "80")
    save(directory / "original-settings.json", load(directory / "settings.json"))
    state = dict(night=name, row_check=setting, sql_ms=8, shipping_ms=80 if name == "blue" else 0,
                 threshold_ms=round(3 * baseline["median_ms"], 3), version="C")
    save(directory / "conditions.json", state)
    event(directory, "open", dict(state=state, manifest=load(directory / "artifacts" / "manifest.json")))
    print(directory.name, "threshold_ms=", state["threshold_ms"])


def compare(directory, state):
    if not any(json.loads(line)["action"] == "predict" for line in (directory / "events.jsonl").read_text().splitlines()):
        raise ValueError("seal a prediction before measuring")
    for role, version in [("control", "S"), ("target", state["version"])]:
        measure(directory, role, role, version, state["threshold_ms"])


def change(directory, state, action):
    conditions = load(directory / "settings.json")
    original = load(directory / "original-settings.json")
    if conditions["route"] != ("canary" if state["version"] == "C" else "stable"):
        raise ValueError("unknown: route drifted; open a fresh case")
    for key in ("row_check", "sql_ms", "shipping_ms", "ready"):
        if conditions[key] != original[key]:
            raise ValueError("unknown: conditions drifted; open a fresh case")
    if action == "rollback":
        if not any(load_line["action"] == "recommend" for load_line in
                   map(json.loads, (directory / "events.jsonl").read_text().splitlines())):
            raise ValueError("seal a recommendation before changing the route")
        if state["version"] != "C":
            raise ValueError("open a new night before repeating the route change")
        call(directory, "route", "stable")
        state["version"] = "S"
    else:
        if state["version"] != "S":
            raise ValueError("verify stable routing before restoring shipping")
        call(directory, "pair", "shipping", "--ms", "0")
        state["shipping_ms"] = 0
    event(directory, action, state)
    save(directory / "conditions.json", state)
    for n in range(3):
        measure(directory, f"{action}-{n+1}", "target", "S", state["threshold_ms"])

"""Inspect, replay and verify one bounded synthetic incident.
Book: Chapter 7, section 7.2
Run: python lab.py ask --source replay
"""
import argparse
import json
import os
from copy import deepcopy
from pathlib import Path

from gateway import Session, digest
from handoff import grade
from privacy import privacy
from material import HERE, material, messages, revised_messages, read
from triage import verify


def replay(packet, prompt):
    if packet["request"]["messages"] != prompt:
        raise ValueError("Input differs from recording. Write a manual report.")
    if digest(packet["request"]) != packet["usage"]["input_sha256"]:
        raise ValueError("Recording request mismatch.")
    if digest(packet["content"]) != packet["usage"]["output_sha256"]:
        raise ValueError("Recording response mismatch.")
    return packet


def main():
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["preview", "ask", "verify", "check-handoff"])
    p.add_argument("--case", choices=["queue", "cache"], default="queue")
    p.add_argument("--source", choices=["local", "replay"], default="replay")
    p.add_argument("--confirm-synthetic", action="store_true")
    p.add_argument("--changed", action="store_true")
    p.add_argument("--privacy", action="store_true")
    p.add_argument("--previous", action="store_true")
    p.add_argument("--probe", choices=["missing", "foreign", "value"])
    p.add_argument("--manual", type=Path)
    args = p.parse_args()
    run = Path(os.environ["OPS_RUN"])
    if args.command == "check-handoff":
        print(grade(read(run / "handoff.json")))
        return
    folder = run / "previous" if args.previous else HERE / "snapshot"
    case = material(folder, args.case, args.changed)
    prompt = revised_messages(case) if args.case == "cache" else messages(case)
    if args.command == "preview":
        print(json.dumps(privacy() if args.privacy else case, indent=2))
        return
    name = args.case
    if args.command == "ask":
        if args.source == "local":
            if not args.confirm_synthetic or args.previous:
                raise ValueError("Preview the bundled synthetic fixture and confirm before each call.")
            session = Session("ch07-triage", run)
            ledger = run / "usage.jsonl"
            if ledger.exists():
                session.calls = sum(1 for line in ledger.read_text().splitlines() if line.strip())
            packet = session.ask(prompt, synthetic=True, schema="json")
        else:
            packet = replay(read(HERE / "recordings" / f"{name}.json"), prompt)
        u = packet["usage"]
        print(args.source, u["model"], u["recorded_at"], u["input_sha256"])
        print("request", u["request_id"], "tokens", u["input_tokens"], u["output_tokens"])
        print(packet["content"])
        (run / f"{name}-answer.json").write_text(json.dumps(packet, indent=2))
        return
    if args.manual:
        report = read(args.manual)
    else:
        packet = replay(read(run / f"{name}-answer.json"), prompt)
        report = json.loads(packet["content"])
    if args.probe:
        report = deepcopy(report)
        first = report["observations"][0]
        if args.probe == "missing":
            case["rows"] = [r for r in case["rows"] if r["id"] != first["id"]]
        elif args.probe == "foreign":
            first["id"] = "C1"
        else:
            first["version"] = "v99"
    print(json.dumps(verify(report, case)))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError, StopIteration) as error:
        raise SystemExit(str(error) or "Missing selected event.")

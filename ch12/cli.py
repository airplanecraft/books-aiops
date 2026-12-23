"""Operate a synthetic checkout recovery desk.
Book: Chapter 12, section 12.2
Run: python lab.py verify --windows 3
"""
import argparse
import json
import os
from pathlib import Path
from recovery import healthy

EXPECTED = dict(order_id="R-42", lines=[450, 550], total=1000)


def window(state, mode):
    sample = dict(EXPECTED, status=200, elapsed_ms={"edge": 200, "slow": 260}.get(mode, 90))
    if mode == "stale":
        sample["lines"] = [400, 600]
    if mode == "missing":
        sample = None
    passed = healthy(sample, EXPECTED, 200)
    state["streak"] = state["streak"] + 1 if passed else 0
    record(state, f'observation {sample} good={passed} streak={state["streak"]}')
    if state["streak"] == 3:
        record(state, "recovery three consecutive good windows")


def record(state, text):
    message = f'{len(state["events"]) + 1:02} {text}'
    state["events"].append(message)
    print(message)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("probe").add_argument("--sample", choices=["stale", "live"], default="stale")
    verify = sub.add_parser("verify")
    verify.add_argument("--windows", type=int, choices=range(1, 21), default=3)
    verify.add_argument("--replay", choices=["interruptions"])
    for name in ("handoff", "dependency-ack", "timeline"):
        sub.add_parser(name)
    args = p.parse_args()
    path = Path(os.environ["OPS_RUN"]) / "response.json"
    state = json.loads(path.read_text()) if path.exists() else dict(events=[], fixed=False, streak=0)
    mode = "good" if state["fixed"] else "slow"
    if args.cmd == "probe":
        window(state, "stale" if args.sample == "stale" else mode)
    elif args.cmd == "verify":
        if args.replay:
            if args.windows != 9:
                p.error("use --windows 9 for the nine-window replay")
            scratch = dict(events=[], streak=0)
            for sample in ("good", "good", "stale", "good", "missing", "edge", "good", "good", "good"):
                window(scratch, sample)
            return
        for _ in range(args.windows):
            window(state, mode)
    elif args.cmd == "handoff":
        if not any("elapsed_ms': 260" in row for row in state["events"]):
            p.error("probe --sample live before handing off")
        record(state, "inference receipt matches, dependency delay suspected")
        record(state, "decision keep route S; request dependency-owner review for R-42")
        state["pending"] = True
    elif args.cmd == "dependency-ack":
        if not state.get("pending") or state["fixed"]:
            p.error("pending handoff required")
        record(state, "action simulated dependency-owner removed 170 ms wait; route S")
        state.update(fixed=True, streak=0)
    else:
        print(*state["events"], sep="\n")
        return
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2))
    tmp.replace(path)


if __name__ == "__main__":
    main()

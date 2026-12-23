"""Run the local traffic-switch exercise.
Book: Chapter 11, section 11.1
Run: python lab.py plan --dry-run
"""
import argparse
import importlib.util
import json
import os
import shutil
import sys
import time
from pathlib import Path
from store import apply, connect, decide, event, propose, state, writer


def load_policy(folder):
    path = folder / "policy.py"
    if not path.exists():
        shutil.copyfile(Path(__file__).with_name("policy.py"), path)
    spec = importlib.util.spec_from_file_location("personal_policy", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.allowed


def main():
    p = argparse.ArgumentParser()
    subs = p.add_subparsers(dest="cmd", required=True)
    for cmd in ("status", "history", "export-control", "release", "evidence"):
        subs.add_parser(cmd)
    setup = subs.add_parser("readiness")
    setup.add_argument("value", choices=["up", "down"])
    plan = subs.add_parser("plan")
    group = plan.add_mutually_exclusive_group()
    group.add_argument("--target", default="S")
    group.add_argument("--request", type=Path)
    plan.add_argument("--ttl", type=int, default=600)
    plan.add_argument("--dry-run", action="store_true")
    for cmd in ("approve", "reject", "apply"):
        action = subs.add_parser(cmd)
        action.add_argument("id")
        if cmd == "apply":
            action.add_argument("--target")
            action.add_argument("--lose-response", action="store_true")
    args = p.parse_args()
    folder = Path(os.environ["OPS_RUN"])
    allow = load_policy(folder)
    db = connect(folder / "control.sqlite")
    clock = lambda: int(time.time())
    if args.cmd == "plan":
        if args.request:
            request = json.loads(args.request.read_text())
            if set(request) != {"target"} or not isinstance(request["target"], str):
                raise ValueError("expected one target string")
            args.target = request["target"]
        body = propose(db, args.target, args.ttl, clock, args.dry_run)
        print("scope=local-route", json.dumps(body), "preview" if args.dry_run else "pending", "writes", state(db)["writes"])
    elif args.cmd in ("approve", "reject"):
        print(decide(db, args.id, args.cmd), args.id)
    elif args.cmd == "apply":
        result = apply(db, args.id, allow, clock, args.target)
        if args.lose_response and result == "applied":
            sys.exit("simulated response lost after commit")
        print(result, args.id, "writes", state(db)["writes"])
        if result.startswith("denied"):
            sys.exit(2)
    elif args.cmd in ("release", "readiness"):
        with writer(db):
            if args.cmd == "release":
                db.execute("UPDATE route SET generation=generation+1, version=version||'.1'")
            else:
                db.execute("UPDATE route SET ready=?", (int(args.value == "up"),))
            event(db, args.cmd, "-", json.dumps(state(db)))
        print(json.dumps(state(db)))
    elif args.cmd == "status":
        print(json.dumps(state(db)))
        for row in db.execute("SELECT body,status FROM plans ORDER BY number"):
            print(json.loads(row["body"])["id"], row["status"])
    elif args.cmd == "evidence":
        print("source=local control.sqlite route snapshot")
        print(json.dumps(state(db)))
        print("Human suggestion: consider S if independent incident evidence supports switching.")
    else:
        rows = [dict(row) for row in db.execute("SELECT * FROM events ORDER BY seq")]
        if args.cmd == "history":
            for row in rows:
                print(row["seq"], row["kind"], row["plan"], row["detail"])
        else:
            path = folder / "approval-ledger.json"
            path.write_text(json.dumps(dict(route=state(db), events=rows), indent=2))
            print(path.name, "events", len(rows), "writes", state(db)["writes"])
    db.close()


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        sys.exit(str(error))

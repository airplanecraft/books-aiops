"""Inspect a private synthetic incident using packaged student modules.
Book: Chapter 12, section 12.5
Run: python opspilot.pyz status
"""
import argparse
import json
import sqlite3
import sys
from pathlib import Path
from zipfile import ZipFile
from session import event, expected, history, sample, save, start, state
from signals import inspect_case
from control import change
from recovery import healthy


def arguments():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="incident.sqlite")
    menu = parser.add_subparsers(dest="action", required=True)
    for name in ("doctor", "status", "history", "probe", "export", "restore-dependency"):
        menu.add_parser(name)
    menu.add_parser("import").add_argument("file")
    menu.add_parser("detect").add_argument("--method", choices=["mad", "forest"], default="mad")
    menu.add_parser("correlate").add_argument("--group", choices=["service", "service,region"],
                                             default="service,region")
    search = menu.add_parser("investigate")
    search.add_argument("--source", choices=["manual"], required=True)
    search.add_argument("--tools", default="metrics,logs,traces")
    menu.add_parser("plan").add_argument("--dry-run", action="store_true")
    for name in ("approve", "reject", "apply"):
        menu.add_parser(name).add_argument("plan")
    menu.add_parser("verify").add_argument("--windows", type=int, default=3)
    menu.add_parser("eval").add_argument("--pair", action="store_true", required=True)
    return parser.parse_args()


def run(db, args, origin):
    db.execute("BEGIN IMMEDIATE")
    if args.action == "import":
        start(db, args.file, origin)
        return
    values = state(db)
    case = values["case"]
    records = history(db)
    if records[0]["origin"] != origin:
        raise ValueError("Use a fresh database for a new build.")
    if args.action == "status":
        print(case["incident"], values["route"], "writes", values["writes"],
              "generation", values["generation"], "version", values["version"],
              "ready", values["ready"], "allowed_target", "S", origin)
    elif args.action == "history":
        for row in records:
            print(row)
    elif args.action in ("plan", "approve", "reject", "apply"):
        change(db, args)
    elif args.action == "restore-dependency":
        if values["route"] != "S" or values["restored"]:
            raise ValueError("Check the stable route and dependency history.")
        values["restored"] = True
        save(db, values)
        event(db, "dependency", actor="simulated-owner")
        print("Simulated owner cleared the injected wait.")
    elif args.action in ("probe", "verify"):
        rounds = 1 if args.action == "probe" else args.windows
        if not 1 <= rounds <= 20:
            raise ValueError("Choose 1 to 20 simulated windows.")
        for _ in range(rounds):
            observation = sample(values)
            ok = healthy(observation, expected(case), case["limit_ms"])
            event(db, "probe", observation=observation, good=ok)
            print(observation, "healthy", ok)
    elif args.action == "export":
        target = Path(args.db).with_suffix(".bundle.json")
        target.write_text(json.dumps(dict(records=records, state=values), indent=2))
        print(target)
    else:
        inspect_case(db, case, args)


def main():
    args = arguments()
    with ZipFile(sys.argv[0]) as archive:
        origin = json.loads(archive.read("origin.json"))
    if args.action == "doctor":
        import sklearn
        import opentelemetry.sdk
        import prometheus_client
        print(sys.executable, sklearn.__version__, origin)
    elif args.action == "eval":
        from paired import evaluate
        evaluate()
    else:
        if args.action != "import" and not Path(args.db).is_file():
            raise ValueError("Import a case first.")
        with sqlite3.connect(args.db, timeout=2) as connection:
            run(connection, args, origin)


try:
    main()
except (sqlite3.Error, ValueError, OSError, KeyError) as error:
    raise SystemExit(str(error)) from None

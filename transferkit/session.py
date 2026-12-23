"""Keep an isolated case and an ordered event history.
Book: Chapter 12, section 12.5
Run: python opspilot.pyz status
"""
from pathlib import Path
import json
import time
from hashlib import sha256


def digest(value: object) -> str:
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def clock() -> int:
    return int(time.time())


def event(db, name: str, **data) -> None:
    sequence = db.execute("SELECT COUNT(*) FROM ledger").fetchone()[0]
    body = json.dumps(dict(event=name, at=clock(), sequence=sequence, **data))
    db.execute("INSERT INTO ledger(body) VALUES (?)", (body,))


def history(db) -> list[dict]:
    return [json.loads(row[0]) for row in db.execute("SELECT body FROM ledger ORDER BY rowid")]


def state(db) -> dict:
    return json.loads(db.execute("SELECT body FROM current").fetchone()[0])


def save(db, values: dict) -> None:
    db.execute("UPDATE current SET body=?", (json.dumps(values),))


def start(db, file: str, origin: dict) -> None:
    case = json.loads(Path(file).read_text())
    if set(case) != {"incident", "service", "unit", "samples", "alerts", "observations",
                    "stable", "candidate", "ready", "limit_ms", "order_id", "lines", "version"}:
        raise ValueError("Unexpected input contract")
    if case["unit"] not in ("ms", "s") or len(case["samples"]) < 241:
        raise ValueError("Check units and history")
    if any(row["incident"] != case["incident"] for row in case["observations"]):
        raise ValueError("Wrong incident")
    if len({r["id"] for r in case["observations"]}) != len(case["observations"]):
        raise ValueError("Repeated observation")
    db.execute("CREATE TABLE current (body TEXT)")
    db.execute("CREATE TABLE ledger (body TEXT)")
    db.execute("CREATE TABLE plans (id TEXT PRIMARY KEY,body TEXT,status TEXT)")
    values = dict(case=case, generation=1, route="C", ready=case["ready"],
                  version=case["version"], writes=0, restored=False)
    db.execute("INSERT INTO current VALUES (?)", (json.dumps(values),))
    event(db, "import", case=digest(case), origin=origin)
    print(case["incident"], case["service"], case["unit"], "C", case["version"])


def sample(values: dict) -> dict:
    case = values["case"]
    profile = case["stable" if values["route"] == "S" else "candidate"]
    latency = profile["app_ms"] + (0 if values["restored"] else profile["dependency_ms"])
    return dict(status=profile["status"], order_id=case["order_id"], lines=profile["lines"],
                total=sum(profile["lines"]), elapsed_ms=latency)


def expected(case: dict) -> dict:
    return dict(order_id=case["order_id"], lines=case["lines"], total=sum(case["lines"]))

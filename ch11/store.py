"""Keep the route and its action receipt in one SQLite transaction.
Book: Chapter 11, section 11.3
Run: python lab.py status
"""
import hashlib
import json
import sqlite3
from contextlib import contextmanager


def connect(path):
    db = sqlite3.connect(path, isolation_level=None, timeout=8)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS route(route, generation, version, ready, writes);
        CREATE UNIQUE INDEX IF NOT EXISTS singleton ON route((1));
        INSERT OR IGNORE INTO route VALUES ('C',1,'v2',1,0);
        CREATE TABLE IF NOT EXISTS plans(number INTEGER PRIMARY KEY, body, status, binding);
        CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, kind, plan, detail);
    """)
    return db


@contextmanager
def writer(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        db.rollback()
        raise
    else:
        db.commit()


def state(db):
    row = dict(db.execute("SELECT * FROM route").fetchone())
    row["ready"] = bool(row["ready"])
    return row


def digest(plan):
    return hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()


def event(db, kind, pid, detail):
    db.execute("INSERT INTO events(kind,plan,detail) VALUES(?,?,?)", (kind, pid, detail))


def propose(db, target, ttl, clock, dry=False):
    with writer(db):
        current = state(db)
        n = db.execute("SELECT coalesce(max(number),0)+1 FROM plans").fetchone()[0]
        plan = dict(id=f"P{n:03d}", source=current["route"], target=target,
                    generation=current["generation"], version=current["version"], expires=clock()+ttl)
        if not dry:
            db.execute("INSERT INTO plans VALUES(?,?,?,?)", (n, json.dumps(plan), "pending", ""))
            event(db, "plan", plan["id"], digest(plan))
        return plan


def lookup(db, pid):
    row = db.execute("SELECT * FROM plans WHERE json_extract(body,'$.id')=?", (pid,)).fetchone()
    if row is None:
        raise ValueError("unknown plan")
    return row, json.loads(row["body"])


def decide(db, pid, decision):
    with writer(db):
        row, plan = lookup(db, pid)
        if row["status"] != "pending":
            raise ValueError("decision closed")
        binding = digest(plan)
        db.execute("UPDATE plans SET status=?, binding=? WHERE number=?",
                   (decision, binding, row["number"]))
        event(db, decision, pid, binding)
        return decision


def apply(db, pid, allow, clock, target=None):
    with writer(db):
        # region: locked-read
        row, plan = lookup(db, pid)
        now = clock()
        if target is not None:
            plan["target"] = target
        current = state(db)
        # endregion
        if row["status"] not in ("approve", "done"):
            result = "denied: no approval"
        elif digest(plan) != row["binding"]:
            result = "denied: content changed"
        elif row["status"] == "done":
            result = "receipt: already applied"
        elif not allow(plan, current, now):
            result = "denied: execution conditions"
        else:
            db.execute("UPDATE route SET route=?, generation=generation+1, writes=writes+1",
                       (plan["target"],))
            db.execute("UPDATE plans SET status='done' WHERE number=?", (row["number"],))
            result = "applied"
        event(db, result, pid, f"now={now} writes={state(db)['writes']}")
        return result

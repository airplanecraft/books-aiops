"""Compare timed approvals and two competing SQLite writers.
Book: Chapter 11, section 11.3
Run: python ch11/demo.py
"""
import os
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from store import apply, connect, decide, propose, state
from cli import load_policy


def boundaries(directory, allow):
    for now in (109, 110, 111):
        db = connect(directory / f"time-{now}.sqlite")
        pid = propose(db, "S", 10, lambda: 100)["id"]
        decide(db, pid, "approve")
        result = apply(db, pid, allow, lambda: now)
        print(f"expires=110 now={now} {result} writes={state(db)['writes']}")
        db.close()


def race(path, allow):
    db = connect(path)
    ids = [propose(db, "S", 10, lambda: 100)["id"] for _ in range(2)]
    for pid in ids:
        decide(db, pid, "approve")
    gate = threading.Barrier(2)
    def worker(pid):
        other = connect(path)
        try:
            gate.wait(timeout=5)
            return apply(other, pid, allow, lambda: 101)
        finally:
            other.close()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = sorted(pool.map(worker, ids))
    writes = state(db)["writes"]
    db.close()
    return results, writes


if __name__ == "__main__":
    with TemporaryDirectory() as tmp:
        directory = Path(tmp)
        allow = load_policy(Path(os.environ.get("OPS_RUN", tmp)))
        boundaries(directory, allow)
        results, writes = race(directory / "race.sqlite", allow)
        print("two writers:", " | ".join(results), "writes", writes)

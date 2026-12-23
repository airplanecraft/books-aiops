"""Exercise 2: deny a queue switch while its standby is not ready.
Book: Chapter 11, section 11.5
Run: python solutions/ch11/queue.py
"""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch11"))
from store import apply, connect, decide, propose, state
from policy import allowed

with TemporaryDirectory() as tmp:
    db = connect(Path(tmp) / "queue.sqlite")
    db.execute("UPDATE route SET ready=0")
    plan = propose(db, "S", 10, lambda: 100)
    decide(db, plan["id"], "approve")
    print(apply(db, plan["id"], allowed, lambda: 101))
    assert state(db)["writes"] == 0
    db.execute("UPDATE route SET ready=1")
    new = propose(db, "S", 10, lambda: 102)
    decide(db, new["id"], "approve")
    print(apply(db, new["id"], allowed, lambda: 103))
    assert state(db)["writes"] == 1
    db.close()

# The policy requires the boolean True. An integer 1 is not a readiness observation.

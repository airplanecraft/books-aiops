"""Exercise the reader's policy against independent route databases.
Book: Chapter 11, section 11.5
Run: python lab.py test
"""
import os
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch11"))
from cli import load_policy
from demo import race
from store import apply, connect, decide, propose, state


class Control(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.allow = load_policy(Path(os.environ.get("OPS_RUN", temp.name)))
        self.db = connect(self.root / "local.sqlite")
        self.addCleanup(self.db.close)

    def plan(self, decision=None, target="S"):
        plan = propose(self.db, target, 10, lambda: 100)
        if decision:
            decide(self.db, plan["id"], decision)
        return plan

    def execute(self, plan, now=109, target=None):
        return apply(self.db, plan["id"], self.allow, lambda: now, target)

    def test_deadline(self):
        plan = self.plan("approve")
        for now in [110, 111]:
            self.assertTrue(self.execute(plan, now).startswith("denied"))
            self.assertEqual(state(self.db)["writes"], 0)
        self.assertEqual(self.execute(plan), "applied")

    def test_replay(self):
        plan = self.plan("approve")
        self.assertEqual(self.execute(plan), "applied")
        self.assertIn("already applied", self.execute(plan, 200))
        self.assertIn("content changed", self.execute(plan, 200, "C"))
        self.assertEqual(state(self.db)["writes"], 1)

    def test_review(self):
        dry = propose(self.db, "S", 10, lambda: 100, dry=True)
        with self.assertRaises(ValueError):
            self.execute(dry)
        old = self.plan("reject", target="C")
        self.assertIn("no approval", self.execute(old))
        with self.assertRaises(ValueError):
            decide(self.db, old["id"], "approve")
        new = self.plan()
        self.assertNotEqual(new["id"], old["id"])
        self.assertIn("no approval", self.execute(new))
        self.assertEqual(state(self.db)["writes"], 0)
        decide(self.db, new["id"], "approve")
        self.assertEqual(self.execute(new), "applied")

    def test_conditions(self):
        plan = self.plan("approve")
        current = state(self.db)
        for key, value in [("ready", False), ("ready", 1), ("generation", 2),
                           ("version", "v3"), ("route", "S")]:
            self.assertFalse(self.allow(plan, dict(current, **{key: value}), 100), key)
        for key, value in [("target", "D"), ("source", "S"), ("version", "v9")]:
            self.assertFalse(self.allow(dict(plan, **{key: value}), current, 100), key)
        self.db.execute("UPDATE route SET ready=0")
        self.assertIn("denied", self.execute(plan))
        self.assertEqual(state(self.db)["writes"], 0)

    def test_race(self):
        self.assertEqual(race(self.root / "race.sqlite", self.allow),
                         (["applied", "denied: execution conditions"], 1))

    def test_solutions(self):
        root = Path(__file__).resolve().parents[1]
        for script, expected in [("solutions/ch11/expiry.py", "now=110 denied"),
                                 ("solutions/ch11/queue.py", "denied: execution conditions")]:
            output = subprocess.check_output([sys.executable, str(root / script)], text=True)
            self.assertIn(expected, output)


    def test_expiration_while_waiting_for_writer(self):
        plan = self.plan("approve")
        waiting = threading.Event()
        connected = threading.Event()
        start = threading.Event()
        now = [109]

        def run():
            other = connect(self.root / "local.sqlite")
            other.set_trace_callback(lambda sql: waiting.set() if sql == "BEGIN IMMEDIATE" else None)
            connected.set()
            try:
                if not start.wait(5):
                    raise TimeoutError("no start")
                return apply(other, plan["id"], self.allow, lambda: now[0])
            finally:
                other.close()

        with ThreadPoolExecutor(max_workers=1) as pool:
            task = pool.submit(run)
            self.assertTrue(connected.wait(5))
            self.db.execute("BEGIN IMMEDIATE")
            try:
                start.set()
                self.assertTrue(waiting.wait(5))
                now[0] = 110
            finally:
                self.db.commit()
            self.assertIn("denied", task.result(timeout=5))
        self.assertEqual(state(self.db)["writes"], 0)

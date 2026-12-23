"""Exercise sampling, propagation and missing events.
Book: Chapter 4, section 4.3
Run: python -m unittest discover -s tests -p 'test_ch04*.py'
"""
import asyncio
from io import StringIO
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch04"))
from observe import fanout, log_pair, provider
from services import trip


class TracingTest(unittest.TestCase):
    def test_propagation_and_sampling(self):
        for connected, sampled in ((False, True), (True, True), (True, False)):
            with self.subTest(connected=connected, sampled=sampled):
                stream = StringIO()
                owner = provider(stream, sampled)
                try:
                    rows, result = trip(owner, connected)
                finally:
                    owner.shutdown()
                self.assertEqual(result["status"], 200)
                self.assertEqual(bool(result["received"]), connected)
                self.assertEqual(rows[0]["trace_id"] == result["downstream"], connected)
                spans = {s["name"]: s for s in map(json.loads, stream.getvalue().splitlines())}
                self.assertEqual(len(spans), 3 if sampled else 0)
                if sampled:
                    expected = spans["get-quote"]["span_id"] if connected else None
                    self.assertEqual(spans["quote"]["parent"], expected)

    def test_raw_events(self):
        rows = asyncio.run(log_pair())
        self.assertEqual([r["event"] for r in rows if r["request_id"] == "r-A"],
                         ["accepted", "replied"])
        owner = provider(StringIO())
        try:
            rows = asyncio.run(fanout(owner, "inventory", True))
        finally:
            owner.shutdown()
        self.assertFalse(any(r["task"] == "inventory" and r["event"] == "end" for r in rows))
        self.assertEqual(rows[-1]["task"], "join")

    def test_solutions(self):
        root = Path(__file__).resolve().parents[1]
        recording = root / "ch04" / "recording"
        for solution, expected in [("solutions/ch04/parents.py", "linked linked"),
                                   ("solutions/ch04/waits.py", "address end missing")]:
            output = subprocess.check_output([sys.executable, root / solution, recording], text=True)
            self.assertIn(expected, output)

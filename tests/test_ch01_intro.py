"""Verify the chapter's orders, reference answers and saved evidence.
Book: Chapter 1, section 1.5
Run: python -m unittest discover -s tests -p test_ch01_intro.py
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class FirstOrderTests(unittest.TestCase):
    def test_order_evidence(self) -> None:
        for order, items, triggered in [
            ("O-17", list(range(1, 9)), True),
            ("O-42", [4, 7, 9], True),
            ("O-83", [2, 5, 6, 10], False),
        ]:
            with self.subTest(order=order), tempfile.TemporaryDirectory() as run:
                subprocess.run([sys.executable, "ch01/intro.py", order], cwd=ROOT,
                               env={**os.environ, "OPS_RUN": run}, check=True,
                               capture_output=True)
                lines = (Path(run) / "requests.jsonl").read_text().splitlines()
                normal, slow = map(json.loads, lines)
                for record in (normal, slow):
                    self.assertEqual(record["order_id"], order)
                    self.assertEqual(record["items"], items)
                    self.assertEqual(record["total"], sum(items))
                    self.assertEqual(record["status"], 200)
                self.assertNotEqual(normal["request_id"], slow["request_id"])
                self.assertLess(normal["latency_ms"], normal["threshold_ms"])
                self.assertEqual(slow["latency_ms"] >= slow["threshold_ms"], triggered)

    def test_solutions(self) -> None:
        for file, expected in [
            ("solutions/ch01/boundary.py", ["100 >= 99: True", "100 >= 100: True", "100 >= 101: False"]),
            ("solutions/ch01/inventory.py", ["Content correct: False", "Latency alert: False"]),
        ]:
            result = subprocess.run(
                [sys.executable, file], cwd=ROOT,
                capture_output=True, text=True, check=True)
            self.assertEqual(result.stdout.splitlines()[:len(expected)], expected)

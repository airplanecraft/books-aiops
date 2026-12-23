"""Check textbook calculations and runnable solutions.
Book: Chapter 2, section 2.4
Run: python lab.py test
"""
import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from ch02.sli import percentile95, budget

ROOT = Path(__file__).resolve().parents[1]


class ReliabilityTest(unittest.TestCase):
    def test_rank(self) -> None:
        self.assertEqual(percentile95(list(range(20, 0, -1))), 19)
        self.assertEqual(percentile95([7, 7]), 7)
        self.assertIsNone(percentile95([]))

    def test_queue_and_order_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            row = dict(order_id="A", request_id="A-slow", scenario="slow", status=200,
                       total=1, items=[1], latency_ms=100, threshold_ms=100)
            (folder / "requests.jsonl").write_text(json.dumps(row) + "\n")
            environment = dict(os.environ, OPS_RUN=name)
            for action in ("load", "sli"):
                output = subprocess.check_output([sys.executable, ROOT / "ch02/sli.py", action],
                                                 env=environment, text=True)
                if action == "load":
                    self.assertIn("100 100 BAD", output)
            with (folder / "budget.csv").open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([r["remaining"] for r in rows], ["0", "-9", "-9"])
            self.assertEqual([r["p95_ms"] for r in rows], ["60", "240", "240"])

    def test_budget(self) -> None:
        self.assertEqual(budget(10, 2, 95), (0, -2))

    def test_target_solution(self) -> None:
        text = subprocess.check_output([sys.executable, ROOT / "solutions/ch02/target.py"], text=True)
        self.assertIn("target=95 allowed=1 remaining=-1", text)

    def test_upload_solution(self) -> None:
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "uploads.csv"
            path.write_text("at_s,size_mib,status,latency_ms\n0,4,200,100\n60,5,503,3\n")
            subprocess.run([sys.executable, ROOT / "solutions/ch02/upload.py", path], check=True)
            with path.with_name("upload-budget.csv").open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([r["remaining"] for r in rows], ["0", "0", "NA", "NA", "NA", "NA"])

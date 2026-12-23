"""Check replay binding, event membership, field values and the handoff.
Book: Chapter 7, section 7.3
Run: python -m unittest discover -s tests -p test_ch07_triage.py
"""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch07"))
from material import HERE, material, messages, revised_messages, read
from cli import replay
from handoff import grade
from triage import verify


class TriageTest(unittest.TestCase):
    def setUp(self):
        self.case = material(HERE / "snapshot", "queue")
        self.report = dict(observations=self.case["rows"][:2], candidate="unknown", next_check="Compare.")

    def test_foreign_and_missing(self):
        self.report["observations"] = [dict(self.case["rows"][0], id="C1"), self.case["rows"][1]]
        self.assertEqual(verify(self.report, self.case)["verified"], ["Q2"])
        self.case["rows"] = []
        self.assertEqual(len(verify(self.report, self.case)["rejected"]), 2)

    def test_field_and_window(self):
        self.report["observations"][0] = dict(self.report["observations"][0], version="v1")
        self.case["window"] = [0, 1]
        self.assertEqual(verify(self.report, self.case)["verified"], [])

    def test_bad_structure(self):
        with self.assertRaises(ValueError):
            verify({"observations": []}, self.case)

    def test_recordings(self):
        for name in ("queue", "cache"):
            case = material(HERE / "snapshot", name)
            prompt = messages(case) if name == "queue" else revised_messages(case)
            packet = replay(read(HERE / "recordings" / f"{name}.json"), prompt)
            if name == "queue":
                self.assertEqual(verify(json.loads(packet["content"]), case)["verified"], ["Q1"])
            else:
                with self.assertRaises(ValueError):
                    verify(json.loads(packet["content"]), case)
            with self.assertRaises(ValueError):
                replay(packet, [])

    def test_handoff_if_present(self):
        path = Path(os.environ.get("OPS_RUN", ".")) / "handoff.json"
        if path.exists():
            grade(read(path))

    def test_foreign_solution(self):
        root = HERE.parent
        output = subprocess.check_output([sys.executable, "solutions/ch07/foreign.py"], cwd=root, text=True)
        self.assertIn("outside selected evidence", output)
        self.assertIn("field mismatch", output)

    def test_impact_solution(self):
        root = HERE.parent
        output = subprocess.check_output([sys.executable, "solutions/ch07/impact.py"], cwd=root, text=True)
        self.assertIn("('P1', 'incident-lead')", output)
        self.assertIn("('P3', 'cache-oncall')", output)

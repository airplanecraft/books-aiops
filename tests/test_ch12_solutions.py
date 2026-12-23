"""Run both recovery exercise solutions with isolated files.
Book: Chapter 12, section 12.5
Run: python -m unittest discover -s tests -p test_ch12_solutions.py
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class SolutionsTest(unittest.TestCase):
    def test_receipt(self):
        result = subprocess.check_output([sys.executable, "solutions/ch12/receipt.py"], text=True)
        self.assertIn("Reordered receipt rejected", result)

    def test_review(self):
        with tempfile.TemporaryDirectory() as temp:
            original = Path(temp) / "original.json"
            copy = original.with_name("missing.json")
            rows = [{"event": event} for event in ["reject", "blocked", "plan"]]
            original.write_text(json.dumps({"records": rows}))
            subprocess.run([sys.executable, "solutions/ch12/review.py", original, copy], check=True)
            self.assertEqual(json.loads(original.read_text())["records"], rows)
            self.assertEqual(json.loads(copy.read_text())["records"], [rows[0], rows[2]])

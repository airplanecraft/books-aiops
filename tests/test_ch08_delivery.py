"""Verify the saved line contract with independent changes.
Book: Chapter 8, section 8.5
Run: python lab.py test
"""
import copy
import hashlib
import json
import os
import runpy
import unittest
from pathlib import Path


class DeliveryTests(unittest.TestCase):
    def test_personal_contract(self):
        folder = Path(os.environ["OPS_RUN"])
        check = runpy.run_path(str(folder / "contract.py"))["check"]
        order = dict(order_id="O-17", status=200, total=36,
                     lines=[{"line": i, "amount": i} for i in range(1, 9)])
        check(order)
        for field, change in (("status", 404), ("order_id", "O-18"), ("total", 37)):
            with self.subTest(field=field), self.assertRaises(AssertionError):
                check({**order, field: change})
        wrong = copy.deepcopy(order)
        wrong["lines"][0]["amount"], wrong["lines"][1]["amount"] = 2, 1
        with self.assertRaises(AssertionError):
            check(wrong)

    def test_archives(self):
        folder = Path(os.environ["OPS_RUN"]) / "artifacts"
        manifest = json.loads((folder / "manifest.json").read_text())
        for role in ("S", "C"):
            actual = hashlib.sha256((folder / (role + ".pyz")).read_bytes()).hexdigest()
            self.assertEqual(actual, manifest[role]["artifact"])
        self.assertNotEqual(manifest["C"]["commit"], manifest["S"]["commit"])

    def test_reference_answers(self):
        import subprocess
        import sys
        root = Path(__file__).resolve().parents[1]
        for path, message in [("solutions/ch08/detail.py", "different line amounts: rejected"),
                              ("solutions/ch08/search.py", "Refused: search S index unavailable")]:
            output = subprocess.check_output([sys.executable, str(root / path)], text=True)
            self.assertIn(message, output)

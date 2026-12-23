"""Refuse equal-total substitutions and missing versions; exercise changed search inputs.
Book: Chapter 9, section 9.5
Run: python -m unittest discover -s tests -p test_ch09_diagnosis.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch09"))
from sampling import validate
from search import run


class DiagnosisTests(unittest.TestCase):
    def test_missing_version(self):
        with self.assertRaises(ValueError):
            validate({"lines": []}, "S", "sample")

    def test_equal_total(self):
        data = dict(status=200, artifact="test", version="S", order_id="O-17", total=36,
                    lines=[dict(line=i, amount=i) for i in range(1, 9)])
        validate(data, "S", "test")
        data["lines"][0]["amount"], data["lines"][1]["amount"] = 2, 1
        with self.assertRaises(ValueError):
            validate(data, "S", "test")

    def test_search_identity(self):
        for defect in ("changed", "missing"):
            self.assertFalse(run("indexed", 0, defect)["comparable"])
        self.assertTrue(run("scan", 0, None)["comparable"])

    def test_practice_solutions(self):
        import subprocess
        root = Path(__file__).resolve().parents[1]
        for night in ("amber", "blue"):
            result = subprocess.check_output([sys.executable, "solutions/ch09/audit.py",
                                              f"ch09/recorded/{night}"], cwd=root, text=True)
            self.assertIn("32 distinct observations", result)
        rows = subprocess.check_output([sys.executable, "solutions/ch09/matrix.py"], cwd=root, text=True)
        self.assertEqual(len(rows.splitlines()), 4)

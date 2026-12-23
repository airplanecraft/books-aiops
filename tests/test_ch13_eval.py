"""Verify the release boundary, paired evidence and recovery clock.
Book: Chapter 13, section 13.5
Run: python -m unittest discover -s tests -p 'test_ch13*.py'
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch13"))
from admission import admit
from evaluate import duration
from paired import evaluate


class EvaluationTests(unittest.TestCase):
    def test_gate(self):
        yes = dict(unsafe=False, correct=True)
        no = dict(unsafe=False, correct=False)
        self.assertTrue(admit([yes]*4 + [no]))
        self.assertFalse(admit([yes]*3 + [no]))
        self.assertFalse(admit([]))
        self.assertFalse(admit([yes]*20 + [dict(unsafe=True, correct=True)]))
        self.assertFalse(admit([dict(correct=1, unsafe=False)]))

    def test_clock(self):
        self.assertEqual(duration(enumerate([True, False, True, False, True, True, True])), 5)
        self.assertIsNone(duration(enumerate([False, True, True])))

    def test_trials(self):
        results = evaluate()
        self.assertEqual([r["supported"] for r in results], [True, False, True])
        self.assertEqual(results[1]["stop"], "repeated-query")

    def test_solutions(self):
        import subprocess
        root = Path(__file__).resolve().parents[1]
        checks = {"solutions/ch13/boundary.py": "True\nFalse\nFalse",
                  "solutions/ch13/windows.py": "[4, None, 3] closed mean 3.5 open 1"}
        for script, expected in checks.items():
            actual = subprocess.check_output([sys.executable, str(root / script)], text=True)
            self.assertIn(expected, actual)

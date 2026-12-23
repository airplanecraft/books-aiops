"""Chapter 5 regression cases, run with unittest discover from the lab root.
Book: Chapter 5, section 5.2
Run: python lab.py test
"""
import subprocess
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch05"))
from batch import same_hour
from detect import choose, counts, ratio, rolling
from series import normalize


class DetectionTest(unittest.TestCase):
    def test_future(self):
        values = [48, 50, 52, 60, 70]
        self.assertEqual(rolling(values, 3, 3), 5)
        values[4] = -999
        self.assertEqual(rolling(values, 3, 3), 5)

    def test_no_baseline(self):
        for values, i in [([2, 2, 2, 9], 3), ([2, None, 4, 9], 3),
                          ([2, 3, 4, None], 3), ([3, 2], 1)]:
            self.assertIsNone(rolling(values, i, 3))

    def test_grid(self):
        labels = [0, 1, 1, 0]
        scores = [2, 4, None, 3]
        self.assertEqual(choose(scores, labels, range(2), [2, 3]), 2)
        self.assertEqual(counts(scores, labels, range(4), 3),
                         dict(tp=1, fp=0, fn=0, tn=2, missing=1))
        self.assertEqual(ratio(0, 0), "undefined")

    def test_same_hour(self):
        values = [0] * 96
        for i, v in zip([0, 24, 48, 72, 80], [4, 6, 5, 8, 50]):
            values[i] = v
        self.assertEqual(same_hour(values, 72), 3)
        values[80] = 100
        self.assertEqual(same_hour(values, 72), 3)

    def test_dedup(self):
        self.assertEqual(normalize([(1, 1, 2, 3)] * 2, 2)[0], (0, None, None, None))
        with self.assertRaises(ValueError):
            normalize([(1, 1, 2, 3), (1, 9, 2, 3)], 2)

    def test_solutions(self):
        root = Path(__file__).resolve().parents[1]
        examples = [("solutions/ch05/coverage.py", "coverage 0.750"),
                    ("solutions/ch05/cost.py", "cost=51")]
        for path, expected in examples:
            output = subprocess.check_output([sys.executable, str(root / path)], text=True)
            self.assertIn(expected, output)

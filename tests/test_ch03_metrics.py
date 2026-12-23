"""Test exposure, exercise solutions and a personal metrics implementation.
Book: Chapter 3, section 3.1
Run: python -m unittest discover -s tests -p test_ch03_metrics.py
"""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ch03"))
from instrumentation import record, registry
from search import pooled


class MonitorTest(unittest.TestCase):
    def test_both_requests_are_observed_once(self):
        def read(name, **labels):
            return registry.get_sample_value(name, labels)
        before = read("ops_requests_total", result="error")
        count = read("ops_request_duration_seconds_count")
        record("error", 0.01)
        self.assertEqual(read("ops_requests_total", result="error"), before + 1)
        self.assertEqual(read("ops_request_duration_seconds_count"), count + 1)

    def test_empty_and_weighted(self):
        self.assertIsNone(pooled([(0, 0)]))
        self.assertAlmostEqual(pooled([(2, 100), (1, 2)]), 3 / 102)

    def test_solutions(self):
        for path, expected in [("solutions/ch03/weight.py", "pooled=25.00%"),
                               ("solutions/ch03/failure.py", "Failures: 2")]:
            script = ROOT / path
            output = subprocess.check_output([sys.executable, str(script)], text=True)
            self.assertIn(expected, output)

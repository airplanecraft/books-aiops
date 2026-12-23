"""Exercise episode boundaries and candidate partitions.
Book: Chapter 6, section 6.5
Run: python -m unittest discover -s tests -p test_ch06_events.py
"""
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch06"))
from events import anomaly_windows, compatible, correlate, episodes


class EventsTest(unittest.TestCase):
    def test_recovery_opens_new_episode(self):
        rows = [{"labels": {"region": "east"}, "second": n, "id": str(n), "state": state}
                for n, state in enumerate(("firing", "resolved", "firing"))]
        self.assertEqual([g["raw_ids"] for g in episodes(rows)], [["0", "1"], ["2"]])

    def test_no_temporal_chain(self):
        rows = [dict(id=str(t), second=t, region="east", version="v1", service="q")
                for t in [60, 30, 0]]
        self.assertEqual([g["raw_ids"] for g in correlate(rows, [])], [["0", "30"], ["60"]])

    def test_no_cross_region_or_version(self):
        row = dict(id="a", second=0, region="east", version="v1", service="q")
        for key in ("region", "version", "service"):
            self.assertFalse(compatible(row, {**row, key: "other"}, set()))
        with self.assertRaises(ValueError):
            correlate([row, row], [])

    def test_window_gaps(self):
        rows = [dict(minute=t, service="q", region="east", method="forest_three", status="alert")
                for t in [3, 4, 6]]
        self.assertEqual(anomaly_windows(rows), [
            ["detections.csv:2", "detections.csv:3"], ["detections.csv:4"]])

    def test_reference_answers(self):
        root = Path(__file__).resolve().parents[1]
        for name, expected in [("solutions/ch06/regions.py", "Q2 W1"),
                               ("solutions/ch06/windows.py", "['Q3']")]:
            output = subprocess.check_output([sys.executable, name], cwd=root, text=True)
            self.assertIn(expected, output)

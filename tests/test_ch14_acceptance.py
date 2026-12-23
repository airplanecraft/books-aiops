"""Check the stock worksheet contract and isolated counterexample generation.
Book: Chapter 14, section 14.4
Run: python -m unittest discover -s tests -p test_ch14*.py
"""
import unittest
from ch14.acceptance import variations
from ch14.baseline import compare
from ch14.worksheet import worksheet


def example():
    return {"state": {"case": {"incident": "stock", "order_id": "X", "lines": [2, 3],
                               "limit_ms": 20}},
            "records": [{"sequence": 0, "case": "input", "event": "import",
                         "origin": {"type": "personal"}},
                        {"sequence": 1, "event": "approve"},
                        {"sequence": 2, "event": "probe", "good": True,
                         "observation": {"lines": [2, 3]}}]}


class HandoffTests(unittest.TestCase):
    def test_wrong_detail_retains_total_and_original(self):
        original = example()
        copies = dict(variations(original))
        rows = copies["wrong detail"]["records"]
        self.assertEqual(rows[-1]["observation"]["lines"], [3, 2])
        self.assertEqual(original["records"][-1]["observation"]["lines"], [2, 3])
        self.assertEqual(len(copies), 4)

    def test_missing_verdict_is_not_a_zero_score(self):
        original = example()
        sheet = worksheet(original)
        self.assertNotIn("good", sheet["windows"]["2"])
        with self.assertRaises(ValueError):
            compare(original, sheet)
        sheet["windows"]["2"].update(healthy=False, wait_s=4, handoff=True)
        self.assertEqual(compare(original, sheet)["human_errors"], 1)
        sheet["input"] = "other"
        with self.assertRaises(ValueError):
            compare(original, sheet)

    def test_exercise_solutions(self):
        import json
        import runpy
        from pathlib import Path
        from tempfile import TemporaryDirectory

        root = Path(__file__).resolve().parents[1]
        change = runpy.run_path(str(root / "solutions/ch14/line_items.py"))["change"]
        report = runpy.run_path(str(root / "solutions/ch14/missing_side.py"))["report"]
        with TemporaryDirectory() as temp:
            original = Path(temp) / "bundle.json"
            original.write_text(json.dumps(example()))
            changed = json.loads(original.read_text())
            change(changed)
            self.assertNotEqual(changed, json.loads(original.read_text()))
            self.assertEqual(sum(changed["records"][-1]["observation"]["lines"]), 5)
        self.assertEqual(report(dict(windows=3, human_errors=1)),
                         "Human errors: 1/3. Model effect: unmeasured.")
        with self.assertRaises(ValueError):
            report(dict(windows=0, human_errors=0))

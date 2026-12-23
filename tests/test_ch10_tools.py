"""Check ownership, replay binding, and all investigation exits.
Book: Chapter 10, section 10.5
Run: python -m unittest discover -s tests -p test_ch10_tools.py
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
CHAPTER = Path(__file__).resolve().parents[1] / "ch10"
sys.path.insert(0, str(CHAPTER))
from agent import INCIDENT, ROWS, execute, investigate
from record import GOAL, replay
from tools import query


class ToolTests(unittest.TestCase):
    def test_ownership(self):
        self.assertEqual([r["id"] for r in query("traces", ROWS, INCIDENT)], ["T1"])
        self.assertEqual(query("logs", ROWS, "lab-18"), [])
        self.assertEqual(query("traces", ROWS, "lab-18")[0]["service"], "billing")
        for row in [{}, dict(kind="logs", incident="", id="X")]:
            with self.assertRaises(ValueError):
                query("logs", [row], INCIDENT)

    def test_permissions(self):
        good = dict(kind="logs", incident=INCIDENT)
        for proposal in [dict(good, path="other"), dict(good, write=True),
                         dict(good, kind="close"), dict(good, incident="lab-18")]:
            with self.assertRaises(ValueError):
                execute(proposal, ROWS, INCIDENT, set())
        self.assertEqual(execute(good, ROWS, INCIDENT, set())[0]["id"], "L1")

    def test_stops(self):
        for kinds, budget, rows, reason in [
            (["logs","traces"], 3, ROWS, "evidence-collected"),
            (["metrics"], 1, ROWS, "budget-exhausted"),
            (["logs","logs"], 3, ROWS, "repeated-query"),
            (["logs"], 3, [], "empty-observation")]:
            it = iter(kinds)
            result = investigate(rows, INCIDENT, lambda _: dict(kind=next(it), incident=INCIDENT),
                                 budget, GOAL)
            self.assertEqual(result["stop"], reason)

    def test_recordings(self):
        for label, budget, reason in [("success",3,"evidence-collected"),("failure",3,"repeated-query")]:
            path = CHAPTER / f"{label}.json"
            self.assertEqual(replay(ROWS, budget, GOAL, path)["stop"], reason)
            with self.assertRaisesRegex(ValueError, "input-mismatch"):
                replay(ROWS, budget, "Another question", path)
            with self.assertRaisesRegex(ValueError, "fixture-mismatch"):
                replay(ROWS[:-1], budget, GOAL, path)
            data = json.loads(path.read_text())
            data["outcome"]["steps"][0]["observed"] = []
            with TemporaryDirectory() as folder:
                changed = Path(folder) / "changed.json"
                changed.write_text(json.dumps(data))
                with self.assertRaisesRegex(ValueError, "observation-mismatch"):
                    replay(ROWS, budget, GOAL, changed)


    def test_solutions(self):
        for file in ["solutions/ch10/ownership.py", "solutions/ch10/stops.py"]:
            subprocess.run([sys.executable, file], cwd=CHAPTER.parent, check=True,
                           capture_output=True, text=True)

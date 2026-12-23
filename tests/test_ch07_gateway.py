"""Check the local inference boundary without contacting a model.
Book: Chapter 7, section 7.4
Run: python -m unittest discover -s tests -p test_ch07_gateway.py
"""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from gateway import Session


class BudgetTest(unittest.TestCase):
    def test_no_calls_on_replay(self) -> None:
        with tempfile.TemporaryDirectory() as name, patch("gateway.exchange") as call:
            session = Session("test", Path(name))
            with self.assertRaises(ValueError):
                session.ask([], synthetic=False)
            with patch.dict(os.environ, OFFLINE="1"), self.assertRaises(ValueError):
                session.ask([], synthetic=True)
            call.assert_not_called()

    def test_failures_count(self) -> None:
        with tempfile.TemporaryDirectory() as name, patch.dict(os.environ, OFFLINE="0"):
            folder = Path(name)
            session = Session("test", folder)
            with patch("gateway.exchange", return_value={"models": []}) as call:
                for _ in range(3):
                    with self.assertRaisesRegex(RuntimeError, "not installed"):
                        session.ask([], synthetic=True)
                with self.assertRaisesRegex(RuntimeError, "budget"):
                    session.ask([], synthetic=True)
                self.assertEqual(call.call_count, 3)
            lines = (folder / "usage.jsonl").read_text().splitlines()
            self.assertEqual([json.loads(s)["attempt"] for s in lines], [1, 2, 3])

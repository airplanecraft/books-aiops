"""Prevent accidental completion of a missing or changed handoff.
Book: Chapter 14, section 14.5
Run: python lab.py test
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from ch14.receipt import FILES, record, complete


class ReceiptTest(unittest.TestCase):
    def test_missing_or_changed(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertFalse(complete(root))
            for name in FILES:
                (root / name).write_text(name)
            self.assertFalse(complete(root))
            record(root)
            self.assertTrue(complete(root))
            (root / FILES[0]).write_text("changed")
            self.assertFalse(complete(root))
            (root / FILES[0]).unlink()
            self.assertFalse(complete(root))

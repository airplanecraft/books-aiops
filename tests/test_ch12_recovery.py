"""Pin the receipt and latency contract for a checkout probe.
Book: Chapter 12, section 12.4
Run: python -m unittest discover -s tests -p test_ch12_recovery.py
"""
import unittest

from ch12.recovery import healthy


class RecoveryTest(unittest.TestCase):
    def test_receipt_and_deadline(self):
        expected = dict(order_id="R-42", lines=[450, 550], total=1000)
        sample = dict(expected, status=200, elapsed_ms=199)
        self.assertTrue(healthy(sample, expected, 200))
        for change in ({"lines": [400, 600]}, {"elapsed_ms": 200},
                       {"order_id": "R-41"}, {"total": 900}, {"status": 503}):
            with self.subTest(change=change):
                self.assertFalse(healthy(dict(sample, **change), expected, 200))

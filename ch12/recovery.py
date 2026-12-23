"""Check a checkout response against an independently supplied receipt.
Book: Chapter 12, section 12.1
Run: python lab.py probe
"""
from math import isfinite


def number(value):
    return type(value) in (float, int) and isfinite(value)


def healthy(observed, expected, limit):
    if not isinstance(observed, dict) or not isinstance(expected, dict):
        return False
    expected_lines = expected.get("lines")
    lines = observed.get("lines")
    if not isinstance(lines, list) or not isinstance(expected_lines, list):
        return False
    if not lines or not all(number(cost) for cost in lines + expected_lines):
        return False
    elapsed = observed.get("elapsed_ms")
    return (
        observed.get("status") == 200
        and bool(expected.get("order_id"))
        and observed.get("order_id") == expected["order_id"]
        and lines == expected_lines
        and number(observed.get("total"))
        and number(expected.get("total"))
        and observed["total"] == expected["total"] == sum(lines)
        and number(limit) and number(elapsed) and 0 <= elapsed < limit
    )

"""Exercise 1: validate both sides of the deadline on separate databases.
Book: Chapter 11, section 11.3
Run: python solutions/ch11/expiry.py
"""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch11"))
from demo import boundaries
from policy import allowed

with TemporaryDirectory() as directory:
    boundaries(Path(directory), allowed)

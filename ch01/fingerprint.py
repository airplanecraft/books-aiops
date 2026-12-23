"""Read the current request file and print a fingerprint for comparison.
Book: Chapter 1, section 1.4
Run: python ch01/fingerprint.py
"""
from hashlib import sha256
from pathlib import Path

directory = Path("work")
pointer = directory / "active.txt"
if not pointer.is_file():
    raise SystemExit("Run python lab.py first O-42 first.")
records = directory / pointer.read_text().strip() / "requests.jsonl"
if not records.is_file():
    raise SystemExit("Select a chapter 1 run with the first command.")
print(records.as_posix(), sha256(records.read_bytes()).hexdigest())

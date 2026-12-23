"""Change the traffic mix while preserving each worker's error count.
Book: Chapter 3, section 3.5
Run: python solutions/ch03/weight.py
"""
from pathlib import Path
from subprocess import run
from sys import executable

if __name__ == "__main__":
    script = Path(__file__).resolve().parents[2] / "ch03/search.py"
    run([executable, str(script), "--west-ok", "8", "--east-ok", "1"], check=True)

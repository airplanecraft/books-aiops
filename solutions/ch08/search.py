"""Investigate search deployment drift in an independent scratch directory.
Book: Chapter 8, section 8.5
Run: python solutions/ch08/search.py
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def investigate():
    cli = Path(__file__).resolve().parents[2] / "ch08/cli.py"
    with tempfile.TemporaryDirectory() as temp:
        env = dict(os.environ, OPS_RUN=temp)
        for action, code in [("open", 0), ("rollback", 1), ("align", 0),
                             ("rollback", 1), ("reload", 0), ("rollback", 0)]:
            result = subprocess.run([sys.executable, str(cli), "search", action],
                                    env=env, capture_output=True, text=True)
            assert result.returncode == code
            print(action, (result.stdout + result.stderr).strip())
        assert "served S" in result.stdout and "shipping-guide" in result.stdout


if __name__ == "__main__":
    investigate()

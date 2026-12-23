"""Check a local practice file against the pinned Prometheus image.
Book: Chapter 6, section 6.1
Run: python ch06/check_rules.py
"""
from pathlib import Path
import subprocess

folder = Path(__file__).resolve().parent
if not (folder / "my-rules.yml").is_file():
    raise SystemExit("Save your practice file as ch06/my-rules.yml first.")
subprocess.run([
    "docker", "run", "--rm", "--network", "none",
    "-v", f"{folder}:/rules:ro", "--entrypoint", "/bin/promtool",
    "prom/prometheus:v3.5.0", "check", "rules", "/rules/my-rules.yml",
], check=True)

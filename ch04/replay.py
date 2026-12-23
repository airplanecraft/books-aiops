"""Copy the packaged offline recording to a fresh run.
Book: Chapter 4, section 4.1
Run: python ch04/replay.py work/run-001
"""
from pathlib import Path
import shutil
import sys

folder = Path(sys.argv[1])
if not folder.is_dir() or (folder / "chapter.txt").read_text().strip() != "04":
    raise SystemExit("Select the active chapter 04 directory.")
source = Path(__file__).with_name("recording")
if any((folder / p.name).exists() for p in source.iterdir()):
    raise SystemExit("Start a fresh run for replay; existing recordings are preserved.")
for path in source.iterdir():
    shutil.copyfile(path, folder / path.name)
print("Copied the packaged recording. No HTTP request was sent.")

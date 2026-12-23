"""Compute upload objectives by size.
Book: Chapter 2, section 2.5
Run: python solutions/ch02/upload.py work/RUN/uploads.csv"""
import argparse
import csv
from pathlib import Path


def report(rows: list[dict[str, str]], start: int, end: int) -> list[list]:
    window = [r for r in rows if start <= int(r["at_s"]) < end]
    results = []
    for name, group, deadline in (
        ("success", window, None),
        ("small", [r for r in window if int(r["size_mib"]) <= 4], 100),
        ("large", [r for r in window if int(r["size_mib"]) > 4], 200),
    ):
        good = sum(r["status"] == "200" and
                   (deadline is None or int(r["latency_ms"]) <= deadline) for r in group)
        total = len(group)
        target = 80
        remaining = total * (100 - target) // 100 - (total - good)
        results.append([start, end, name, good, total, target, remaining if total else "NA"])
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=Path)
    parser.add_argument("--window", nargs=2, type=int, default=(0, 60))
    args = parser.parse_args()
    window_start, window_end = args.window
    if window_start >= window_end:
        parser.error("The start must precede the end.")
    path = args.csv
    with path.open(newline="", encoding="utf-8") as stream:
        data = list(csv.DictReader(stream))
    with path.with_name("upload-budget.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["start_s", "end_s", "group", "good", "total", "target_pct", "remaining"])
        for start, end in [(window_start, window_end), (120, 180)]:
            writer.writerows(report(data, start, end))

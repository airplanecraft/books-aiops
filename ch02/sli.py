"""Deterministic, offline queue simulation. All times are simulated.
Book: Chapter 2, section 2.4
Run: python lab.py load, then python lab.py sli
"""
import argparse
import csv
import json
import os
from math import ceil
from pathlib import Path


def save(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def read(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


# region: rank
def percentile95(values: list[int]) -> int | None:
    if not values:
        return None
    ordered = sorted(values)
    rank = ceil(95 * len(ordered) / 100)
    return ordered[rank - 1]
# endregion


def budget(total: int, bad: int, target: int) -> tuple[int, int]:
    allowed = total * (100 - target) // 100
    return allowed, allowed - bad


def load(run: Path) -> None:
    for line in (run / "requests.jsonl").read_text().splitlines():
        row = json.loads(line)
        good = (row["status"] == 200 and row["total"] == sum(row["items"])
                and row["latency_ms"] < row["threshold_ms"])
        print(row["order_id"], row["request_id"], row["scenario"], row["status"],
              row["latency_ms"], row["threshold_ms"], "GOOD" if good else "BAD")
    rows = []
    for band, count, spacing in [("quiet", 10, 100), ("busy", 20, 50)]:
        free = 0
        for index in range(count):
            arrival = index * spacing
            start = max(arrival, free)
            free = start + 60
            rows.append(dict(band=band, arrival_ms=arrival, wait_ms=start-arrival,
                             latency_ms=free-arrival, status=503 if index == 3 else 200))
    save(run / "load.csv", rows)
    uploads = []
    for at, size, status, elapsed in [(0,1,200,30),(4,2,200,40),(10,4,200,100),
            (20,4,503,20),(30,5,200,100),(40,6,200,201),(59,9,200,300),(60,3,200,15)]:
        uploads.append(dict(at_s=at, size_mib=size, status=status, latency_ms=elapsed))
    save(run / "uploads.csv", uploads)
    print("load.csv: 30 requests; uploads.csv: 8 attempts")


def summarize(run: Path) -> None:
    if not (run / "load.csv").exists():
        raise SystemExit("Run load first.")
    rows = read(run / "load.csv")
    report = []
    for band in ("quiet", "busy", "all"):
        group = [r for r in rows if band == "all" or r["band"] == band]
        times = [int(r["latency_ms"]) for r in group]
        errors = sum(r["status"] != "200" for r in group)
        slow = sum(r["status"] == "200" and int(r["latency_ms"]) > 150 for r in group)
        allowed, left = budget(len(group), errors + slow, 90)
        report.append(dict(band=band, requests=len(group), errors=errors, slow_ok=slow,
                           max_wait_ms=max(int(r["wait_ms"]) for r in group),
                           p95_ms=percentile95(times), allowed=allowed, remaining=left))
    save(run / "budget.csv", report)
    print((run / "budget.csv").read_text().rstrip())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["load", "sli"])
    args = parser.parse_args()
    (load if args.action == "load" else summarize)(Path(os.environ["OPS_RUN"]))

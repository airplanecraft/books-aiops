"""Compare exact request times and recorded Prometheus observations.
Book: Chapter 3, section 3.3
Run: python ch03/window.py
"""
import csv
import json
from datetime import datetime, timezone
from math import ceil
from pathlib import Path


def main() -> None:
    source = Path(__file__).resolve().parents[1] / "fixtures/monitor"
    snapshot = json.loads((source / "queries.json").read_text())
    end = snapshot["time"]
    start = end - 30
    with (source / "traffic.csv").open(newline="") as stream:
        traffic = list(csv.DictReader(stream))
    selected = [row for row in traffic if start < float(row["completed_at"]) <= end]
    times = sorted(float(row["work_seconds"]) for row in selected)
    rank = ceil(0.95 * len(times))
    print("Source: packaged Compose recording; service=orders; version=unreported")
    print("Window (UTC):", datetime.fromtimestamp(start, timezone.utc).isoformat(),
          "to", datetime.fromtimestamp(end, timezone.utc).isoformat())
    if not times:
        raise SystemExit("No completed requests in this window.")
    print(f"request_rows={len(times)} rank={rank} exact_ms={1000*times[rank-1]:.3f}")
    for query in snapshot["queries"]:
        if query["query"].startswith("histogram_quantile("):
            point = query["result"][0]["value"][1]
            print(f"classic_bucket_estimate_ms={float(point)*1000:.3f}")
        if query["query"] == "ops_request_duration_seconds_count[30s]":
            for series in query["result"]:
                instance = series["metric"]["instance"].split(":")[0]
                samples = series["values"]
                left, right = samples[0][0], samples[-1][0]
                matched = sum(left < float(row["completed_at"]) <= right
                              for row in traffic if row["instance"] == instance)
                delta = int(float(samples[-1][1]) - float(samples[0][1]))
                print(f"{instance}: scrape_points={len(samples)} counter_gain={delta} matched_rows={matched}")
                print(f"  first_scrape={left} last_scrape={right}")


if __name__ == "__main__":
    main()

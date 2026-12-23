"""Send two different workloads to the local Compose services.
Book: Chapter 3, section 3.3
Run: python lab.py traffic
"""
import csv
import os
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def request(port: int, result: str) -> tuple[int, str]:
    url = f"http://127.0.0.1:{port}/work?result={result}"
    try:
        response = urlopen(url, timeout=3)
    except HTTPError as error:
        if error.code != 503 or result != "error":
            raise
        response = error
    with response:
        return response.status, response.headers["X-Work-Seconds"]


def main() -> None:
    output = Path(os.environ.get("OPS_RUN", ".")) / "traffic.csv"
    start = time.monotonic()
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["completed_at", "instance", "status", "work_seconds"])
        for batch in range(12):
            for name, port, successes in [("fast", 18011, 9), ("slow", 18012, 1)]:
                for outcome in ["ok"] * successes + ["error"]:
                    status, elapsed = request(port, outcome)
                    writer.writerow([time.time(), name, status, elapsed])
            stream.flush()
            time.sleep(max(0, start + (batch + 1) * 5 - time.monotonic()))
    print("Sent 144 requests. See", output.name)


if __name__ == "__main__":
    try:
        main()
    except URLError as error:
        raise SystemExit(f"Check the Compose services: {error}")

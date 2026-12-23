"""Expose and inspect order-service metrics.
Book: Chapter 3, section 3.1
Run: python ch03/metrics.py serve
"""
import argparse
import os
from collections import Counter as Tally
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from time import perf_counter, sleep
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import urlopen

from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from prometheus_client.parser import text_string_to_metric_families

from instrumentation import record, registry


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = urlsplit(self.path)
        if path.path == "/metrics":
            status, body, kind = 200, generate_latest(registry), CONTENT_TYPE_LATEST
        elif path.path == "/work":
            result = parse_qs(path.query).get("result", ["ok"])[0]
            if result not in ("ok", "error"):
                self.send_error(400, "Expected ok or error")
                return
            start = perf_counter()
            sleep(0.003 if result == "ok" else 0.018)
            elapsed = perf_counter() - start
            record(result, elapsed)
            status = 200 if result == "ok" else 503
            body, kind = (result + "\n").encode(), "text/plain"
        else:
            self.send_error(404)
            return
        self.send_response(status)
        if path.path == "/work":
            self.send_header("X-Work-Seconds", str(elapsed))
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def inspect(raw: str) -> None:
    counts = {}
    for family in text_string_to_metric_families(raw):
        for sample in family.samples:
            if sample.name == "ops_requests_total":
                counts[sample.labels["result"]] = int(sample.value)
            if sample.name == "ops_request_duration_seconds_bucket":
                print(f"bucket_le={sample.labels['le']} cumulative={int(sample.value)}")
    if counts.keys() != {"ok", "error"}:
        raise ValueError("Snapshot must contain both request counters.")
    print(f"ok={counts['ok']} error={counts['error']} total={sum(counts.values())}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("serve", "load", "metrics", "offline"))
    action = parser.parse_args().action
    host = os.getenv("METRICS_HOST", "127.0.0.1")
    port = int(os.getenv("METRICS_PORT", 8010))
    url = f"http://{host}:{port}"
    snapshot = Path(os.environ.get("OPS_RUN", ".")) / "metrics.prom"
    if action == "serve":
        with HTTPServer((host, port), Handler) as server:
            print(f"Metrics: {url}/metrics", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                return
    elif action == "load":
        statuses = Tally()
        for result in ["ok"] * 8 + ["error"] * 2:
            try:
                with urlopen(f"{url}/work?result={result}", timeout=3) as response:
                    statuses[response.status] += 1
            except HTTPError as err:
                if err.code != 503 or result != "error":
                    raise
                statuses[err.code] += 1
        print(f"sent={sum(statuses.values())} HTTP_200={statuses[200]} HTTP_503={statuses[503]}")
    else:
        if action == "metrics":
            with urlopen(url + "/metrics", timeout=3) as response:
                raw = response.read()
            snapshot.parent.mkdir(parents=True, exist_ok=True)
            snapshot.write_bytes(raw)
        elif not snapshot.exists():
            from shutil import copyfile
            source = Path(__file__).resolve().parents[1] / "fixtures/monitor/metrics.prom"
            snapshot.parent.mkdir(parents=True, exist_ok=True)
            copyfile(source, snapshot)
        raw = snapshot.read_text(encoding="utf-8")
        if action == "metrics":
            print(raw, end="")
        inspect(raw)


if __name__ == "__main__":
    try:
        main()
    except (URLError, OSError, ValueError) as exc:
        raise SystemExit(f"Metrics lab: {exc}")

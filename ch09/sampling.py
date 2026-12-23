"""Validate every order and retain all client measurements.
Book: Chapter 9, section 9.2
Run: python ch09/cli.py compare --order O-17
"""
import hashlib
import json
import statistics
import time
import urllib.request


def fetch(url, timeout=3):
    start = time.perf_counter()
    with urllib.request.urlopen(url, timeout=timeout) as response:
        data = json.load(response)
    return data, round(1000 * (time.perf_counter() - start), 3)


def validate(data, version, artifact):
    rows = [(r["line"], r["amount"]) for r in data["lines"]]
    if (data.get("version") != version or data.get("artifact") != artifact
            or data.get("status") != 200 or data.get("order_id") != "O-17"
            or rows != [(n, n) for n in range(1, 9)] or data.get("total") != 36):
        raise ValueError("unknown: version, artifact or business content mismatch")


def sample(directory, group, version, threshold=None):
    digest = hashlib.sha256((directory / "artifacts" / f"{version}.pyz").read_bytes()).hexdigest()
    manifest = json.loads((directory / "artifacts" / "manifest.json").read_text())[version]
    if manifest["artifact"] != digest:
        raise ValueError("unknown: frozen artifact mismatch")
    router = json.loads((directory / "pair.json").read_text())["router"]
    observed = []
    identifiers = set()
    for index in range(8):
        sequence = 4 * (index + 1) if group == "target" else 4 * index + 1
        data, elapsed = fetch(f"{router}/order?sequence={sequence}")
        validate(data, version, digest)
        if data.get("commit") != manifest["commit"]:
            raise ValueError("unknown: commit mismatch")
        if not data.get("request_id") or data["request_id"] in identifiers:
            raise ValueError("unknown: missing or reused request identity")
        identifiers.add(data["request_id"])
        observed.append(dict(data, elapsed_ms=elapsed, sequence=sequence, warmup=index == 0))
    values = [row["elapsed_ms"] for row in observed[1:]]
    median = round(statistics.median(values), 3)
    verdict = "baseline"
    if threshold is not None:
        verdict = "alarm" if min(values) >= threshold else "below" if max(values) < threshold else "unknown"
    return dict(version=version, reads=observed[-1]["sql_count"],
                median_ms=median, threshold_ms=threshold, verdict=verdict, raw=observed)

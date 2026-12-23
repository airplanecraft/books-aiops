"""Count errors without adding a new label.
Book: Chapter 3, section 3.1
Run: python solutions/ch03/failure.py
"""
from prometheus_client import CollectorRegistry, Counter, Histogram

# region: failure
registry = CollectorRegistry()
requests = Counter("ops_requests", "Completed work requests.",
                   ["result"], registry=registry)
failures = Counter("ops_failed_requests", "Failed work requests.",
                   registry=registry)
duration = Histogram("ops_request_duration_seconds", "Work time before reply.",
                     buckets=(0.005, 0.01, 0.025, 0.05, 0.1), registry=registry)
for outcome in ("ok", "error"):
    requests.labels(result=outcome)


def record(result: str, elapsed: float) -> None:
    requests.labels(result=result).inc()
    duration.observe(elapsed)
    if result == "error":
        failures.inc()
# endregion


if __name__ == "__main__":
    for outcome, expected in zip(("ok", "error", "error", "ok"), (0, 1, 2, 2)):
        record(outcome, 0.01)
        count = registry.get_sample_value("ops_failed_requests_total")
        original = registry.get_sample_value("ops_requests_total", {"result": "error"})
        assert count == original == expected, (outcome, count, original)
        print(outcome, int(count), int(original))
    print("Failures:", int(registry.get_sample_value("ops_failed_requests_total")))

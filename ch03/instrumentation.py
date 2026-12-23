"""Record completed work and its duration.
Book: Chapter 3, section 3.1
Run: python ch03/metrics.py serve
"""
from prometheus_client import CollectorRegistry, Counter, Histogram

# region: instruments
registry = CollectorRegistry()
requests = Counter("ops_requests", "Completed work requests.",
                   ["result"], registry=registry)
duration = Histogram("ops_request_duration_seconds", "Work time before reply.",
                     buckets=(0.005, 0.01, 0.025, 0.05, 0.1), registry=registry)
for outcome in ("ok", "error"):
    requests.labels(result=outcome)
# endregion


# region: record
def record(result: str, elapsed: float) -> None:
    requests.labels(result=result).inc()
    duration.observe(elapsed)
# endregion

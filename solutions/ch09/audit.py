"""Check repetitions, candidate-to-stable replay and immutable business data.
Book: Chapter 9, section 9.4
Run: python solutions/ch09/audit.py PATH_TO_CASE
"""
import json
import sys
from pathlib import Path

directory = Path(sys.argv[1])
events = [json.loads(line) for line in (directory / "events.jsonl").read_text().splitlines()]
target = next(e["data"]["raw"] for e in events if e["action"] == "target")
rolls = [e["data"]["raw"] for e in events if e["action"].startswith("rollback-")]
assert len(rolls) == 3
expected_lines = [{"line": i, "amount": i} for i in range(1, 9)]
ids = set()
for rows, version in [(target, "C"), *((r, "S") for r in rolls)]:
    assert len(rows) == 8
    for index, row in enumerate(rows, 1):
        assert row["sequence"] == 4 * index and row["version"] == version
        assert row["lines"] == expected_lines and row["status"] == 200
        assert row["order_id"] == "O-17" and row["total"] == 36
        assert row["request_id"] not in ids
        ids.add(row["request_id"])
print("Validated", len(ids), "distinct observations across the route change.")

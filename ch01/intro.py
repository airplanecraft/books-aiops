"""Process two synthetic order responses and save their evidence.
Book: Chapter 1, section 1.3
Run: python ch01/intro.py O-17
"""
import argparse
import json
import os
from pathlib import Path

# Times are synthetic client-clock inputs in milliseconds.
ORDERS = {
    "O-17": ([1, 2, 3, 4, 5, 6, 7, 8], 30, 140, 100),
    "O-42": ([4, 7, 9], 28, 100, 100),
    "O-83": ([2, 5, 6, 10], 32, 110, 120),
}


# region: make-response
def make_response(order_id: str, scenario: str) -> dict:
    items, normal_ms, slow_ms, threshold_ms = ORDERS[order_id]
    elapsed = normal_ms if scenario == "normal" else slow_ms
    return {
        "order_id": order_id,
        "request_id": f"{order_id}-{scenario}",
        "latency_ms": elapsed,
        "threshold_ms": threshold_ms,
        "status": 200,
        "total": sum(items),
        "items": items,
        "scenario": scenario,
    }
# endregion


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("order_id", choices=ORDERS)
    order_id = parser.parse_args().order_id
    run = Path(os.environ.get("OPS_RUN", "work/standalone"))
    run.mkdir(parents=True, exist_ok=True)
    records = [make_response(order_id, mode) for mode in ("normal", "slow")]
    with (run / "requests.jsonl").open("w", encoding="utf-8") as output:
        for record in records:
            print(json.dumps(record), file=output)
            print(f"{record['request_id']} status={record['status']} "
                  f"items={record['items']} total={record['total']}")
            print(f"  latency_ms={record['latency_ms']} "
                  f"threshold_ms={record['threshold_ms']}")
    print("Source: synthetic order fixture; two requests saved.")


if __name__ == "__main__":
    main()

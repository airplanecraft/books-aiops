"""Read the timeline and one complete client observation without changing the case.
Book: Chapter 9, section 9.2
Run: python ch09/cli.py evidence
"""
import json


def show(directory):
    manifest = json.loads((directory / "artifacts" / "manifest.json").read_text())
    for version, record in manifest.items():
        print(version, record["commit"], record["artifact"])
    print("original", (directory / "original-settings.json").read_text().strip())
    for line in (directory / "events.jsonl").read_text().splitlines():
        event = json.loads(line)
        data = event["data"]
        print(event["time"], event["action"])
        if isinstance(data, dict) and data.get("raw"):
            row = data["raw"][1]
            print(row["sequence"], row["request_id"], row["version"], row["order_id"],
                  [(item["line"], item["amount"]) for item in row["lines"]],
                  row["total"], row["sql_count"], row["shipping_elapsed_ms"], row["elapsed_ms"])

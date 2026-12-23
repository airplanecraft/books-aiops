"""Run the chapter's rule replay and correlation exercises.
Book: Chapter 6, section 6.5
Run: python ch06/cli.py correlate
"""
import argparse
import csv
import json
import os
from pathlib import Path
from events import anomaly_windows, correlate, episodes
from replay import replay

here = Path(__file__).resolve().parent


def table(path: Path) -> list[dict]:
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def grade(events: list[dict], confirmed: list[list[str]]) -> dict:
    mixed = 0
    hidden = 0
    for group in events:
        matches = sum(bool(set(ids).intersection(group["raw_ids"])) for ids in confirmed)
        mixed += int(matches > 1)
        hidden += max(0, matches - 1)
    return {"mixed_groups": mixed, "hidden_in_groups": hidden}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["alerts", "offline", "correlate", "episodes"])
    parser.add_argument("subject", nargs="?", choices=["alerts"])
    parser.add_argument("--mode", choices=["time", "topology"])
    parser.add_argument("--window", type=int)
    parser.add_argument("--recording", type=Path, default=here / "recordings")
    parser.add_argument("--input", type=Path)
    args = parser.parse_args()
    run = Path(os.environ["OPS_RUN"])
    if args.command in ("alerts", "offline"):
        result = replay(args.recording)
        (run / "notifications.txt").write_text(result + "\n")
        print(result)
        return
    if args.command == "episodes":
        rows = table(here / "history.csv")
        for row in rows:
            row.update(second=int(row["second"]), labels={"region": row["region"], "alertname": "Lag"})
        path = args.input or run / "previous" / "detections.csv"
        if not path.exists() and not args.input:
            path = here / "detections.csv"
        result = {"source": str(path), "windows": anomaly_windows(table(path)),
                  "episodes": episodes(rows)}
        (run / "episodes.json").write_text(json.dumps(result, indent=2))
        print(json.dumps(result, indent=2))
        return
    rule = json.loads((here / "rule.json").read_text())
    if args.mode:
        rule["mode"] = args.mode
    if args.window is not None:
        rule["window"] = args.window
    source = args.input or here / "batch.csv"
    rows = table(source)
    for row in rows:
        row["second"] = int(row["second"])
    events = correlate(rows, **rule)
    (run / "events.json").write_text(json.dumps(events, indent=2))
    (run / "correlation-rule.json").write_text(json.dumps(rule, indent=2))
    (run / "alert-rows.json").write_text(json.dumps(rows, indent=2))
    for event in events:
        print(event["event_id"], *event["raw_ids"])
    print(f"raw={len(rows)} candidates={len(events)}")
    if source == here / "batch.csv":
        print(json.dumps(grade(events, json.loads((here / "confirmed.json").read_text()))))


if __name__ == "__main__":
    main()

"""Summarize recorded evaluation timestamps and webhook arrivals.
Book: Chapter 6, section 6.3
Run: python ch06/cli.py offline alerts
"""
import json
from pathlib import Path


def replay(directory: Path) -> str:
    full = json.loads((directory / "full.json").read_text())
    split = json.loads((directory / "split.json").read_text())
    lines = []
    previous = None
    for row in full["timeline"]:
        states = row["state"], row["slow"]
        if states != previous:
            lines.append(f'{row["at"]} {row["state"]} / {row["slow"]}')
        previous = states
    previous_count = 0
    for phase in ("before", "during", "after", "split"):
        snapshot = split[phase] if phase == "split" else full[phase]
        if phase == "split":
            previous_count = 0
        lines.append(f'[{phase}] snapshot={snapshot["at"]}')
        for entry in snapshot["deliveries"][previous_count:]:
            names = [a["labels"]["alertname"] for a in entry["payload"]["alerts"]]
            lines.append(f'{entry["received"]} {entry["payload"]["status"]} {",".join(names)}')
        previous_count = len(snapshot["deliveries"])
        for item in snapshot["alerts"]:
            status = item["status"]
            if status["inhibitedBy"] or status["silencedBy"]:
                lines.append(f'{item["labels"]["alertname"]} inhibited={len(status["inhibitedBy"])}'
                             f' silenced={len(status["silencedBy"])}')
    lines.append("silence=" + full["silence"]["status"]["state"])
    return "\n".join(lines)

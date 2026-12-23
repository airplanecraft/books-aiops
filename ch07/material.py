"""Prepare field-limited synthetic case material.
Book: Chapter 7, section 7.1
Run: python lab.py preview
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ("id", "service", "second", "version", "region")
CACHE = [{"id": "K4", "service": "cache", "second": 4, "version": "v3", "region": "west"},
         {"id": "K8", "service": "cache", "second": 8, "version": "v3", "region": "west"}]
IMPACT = {"id": "I8", "second": 8, "affected_users": 18, "regions": ["west"],
          "all_orders_blocked": False}


def read(path):
    return json.loads(path.read_text())


def material(folder, case, changed=False):
    if case == "cache":
        return {"event": "cache-drill", "window": [4, 8], "rows": CACHE, "impact": IMPACT}
    events, rows = [read(folder / name) for name in ("events.json", "alert-rows.json")]
    event = next(item for item in events if item["event_id"] == "E001")
    start = event["first_second"]
    selected = []
    for row in rows:
        if row["id"] in event["raw_ids"] and start <= row["second"] <= start + 7:
            selected.append({key: row[key] for key in FIELDS})
    if changed:
        selected = [row for row in selected if row["id"] != "Q3"]
    return {"event": "E001", "window": [start, start + 7], "rows": selected}


def messages(case):
    return [{"role": "system", "content":
             "Triage only synthetic exercise data. Return a JSON object. observations must be "
             "an array of complete row objects copied EXACTLY from rows (id,service,second,version,region). "
             "candidate must be 'unknown' if cause is unsupported. next_check must be a short "
             "action for a human. Do not make changes or infer causality from timing."},
            {"role": "user", "content": json.dumps(case, sort_keys=True)}]


def revised_messages(case):
    return [{"role": "system", "content":
             'Return only JSON with keys observations, candidate, next_check. '
             'Copy the first and last evidence rows unchanged into observations. '
             'If cause is unknown, write "unknown". Give one human follow-up in next_check.'},
            {"role": "user", "content": json.dumps(case, sort_keys=True)}]

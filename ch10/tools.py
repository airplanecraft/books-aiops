"""Query one kind of evidence from one incident.
Book: Chapter 10, section 10.1
Run: python lab.py investigate --source manual
"""
from copy import deepcopy

KINDS = ("metrics", "logs", "traces")


# region: query
def query(kind, rows, incident):
    if kind not in KINDS:
        raise ValueError("Unknown evidence kind.")
    if not isinstance(incident, str) or not incident.strip():
        raise ValueError("Missing incident identifier.")
    if not isinstance(rows, list):
        raise ValueError("Expected a list of evidence rows.")
    matches = []
    for row in rows:
        if not isinstance(row, dict) or row.get("kind") not in KINDS:
            raise ValueError("Invalid evidence row.")
        for key in ("incident", "id"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f"Invalid evidence field: {key}")
        if row["incident"] == incident and row["kind"] == kind:
            matches.append(deepcopy(row))
    return matches
# endregion

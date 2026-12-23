"""Check the reader's manual handoff against the cache exercise.
Book: Chapter 7, section 7.5
Run: python lab.py check-handoff
"""
from material import CACHE, IMPACT


def grade(report):
    correct = {"severity": "P2", "owner": "cache-oncall", "cause": "unknown",
               "impact_id": IMPACT["id"], "affected_users": IMPACT["affected_users"]}
    for field, expected in correct.items():
        if report.get(field) != expected or type(report[field]) is not type(expected):
            raise ValueError(f"Review {field} against the impact card and response table.")
    if report.get("evidence_id") not in {row["id"] for row in CACHE}:
        raise ValueError("Use a cache evidence ID.")
    if not isinstance(report.get("counterevidence"), str) or not report["counterevidence"].strip():
        raise ValueError("Explain what weakens your alternative interpretation.")
    return "Handoff fields passed. Review the written counterevidence with a reader."

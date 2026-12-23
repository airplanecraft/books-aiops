"""Demonstrate redaction before selecting model fields.
Book: Chapter 7, section 7.1
Run: python lab.py preview --privacy
"""
from material import FIELDS, HERE, read


def privacy():
    sample = read(HERE / "synthetic-log.json")
    masked = {**sample, "operator": "[PERSON]", "credential": "[REMOVED]"}
    return {"synthetic_input": sample, "local_review": masked,
            "allowed_fields": {key: masked[key] for key in FIELDS}}

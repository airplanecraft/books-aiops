"""Verify each observation separately against the selected event.
Book: Chapter 7, section 7.3
Run: python lab.py verify
"""
# region: verify
def verify(report: dict, case: dict) -> dict:
    if not isinstance(report, dict):
        raise ValueError("Expected an object with an observations array.")
    if not isinstance(report.get("observations"), list):
        raise ValueError("Expected an object with an observations array.")
    for field in ("candidate", "next_check"):
        if not isinstance(report.get(field), str) or not report[field].strip():
            raise ValueError(f"Missing text: {field}")
    by_id = {row["id"]: row for row in case["rows"]}
    kept, rejected = [], []
    for claim in report["observations"]:
        key = claim.get("id") if isinstance(claim, dict) else None
        row = by_id.get(key) if isinstance(key, str) else None
        if row is None:
            rejected.append([key, "outside selected evidence"])
        elif claim != row or type(claim.get("second")) is not int:
            rejected.append([key, "field mismatch"])
        elif not case["window"][0] <= row["second"] <= case["window"][1]:
            rejected.append([key, "outside time window"])
        else:
            kept.append(key)
    return {"verified": kept, "rejected": rejected, "cause": "unverified"}
# endregion

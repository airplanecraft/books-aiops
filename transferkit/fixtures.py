"""Generate synthetic case inputs with a documented measurement unit.
Book: Chapter 12, section 12.5
Run: python opspilot.pyz status
"""
from pathlib import Path
import json


def exercise(name: str, service: str, unit: str, delay: int) -> dict:
    scale = 1000 if unit == "s" else 1
    samples = [(12 + i % 7) / scale for i in range(240)] + [(84 + delay) / scale]
    lines = [1, 2, 3, 4]
    common = dict(lines=lines, status=200, dependency_ms=delay)
    alerts = [dict(id=f"A{i}", second=i, region=r, service=service, version="v2")
              for i, r in enumerate(["east", "east", "west"])]
    rows = [
        ("metrics", "candidate_ms", 84 + delay),
        ("metrics", "stable_ms", 13 + delay),
        ("logs", "candidate_reads", 5),
        ("logs", "stable_reads", 1),
        ("traces", "shared_wait_ms", delay),
    ]
    observations = [dict(kind=k, id=f"R{i}", incident=name, field=f, value=v)
                    for i, (k, f, v) in enumerate(rows)]
    return dict(incident=name, service=service, unit=unit, samples=samples, alerts=alerts,
                observations=observations, stable=dict(app_ms=13, **common),
                candidate=dict(app_ms=84, **common), version="v2", ready=True,
                order_id="T-17", lines=lines, limit_ms=50)


def write_inputs(target: Path) -> None:
    cases = [exercise("desk", "orders", "ms", 0), exercise("desk2", "catalog", "ms", 0),
             exercise("stock", "inventory", "s", 70)]
    for case in cases:
        (target / (case["incident"] + ".json")).write_text(json.dumps(case, indent=2))
    references = {case["incident"]: case for case in cases}
    (target / "references.json").write_text(json.dumps(references, indent=2))

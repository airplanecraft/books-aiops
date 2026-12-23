"""Run the personal detector, grouping rule and read-only tools.
Book: Chapter 12, section 12.5
Run: python opspilot.pyz status
"""
from session import event
from detect import rolling, forest_scores
from events import correlate
from tools import query
from sli import percentile95


def inspect_case(db, case: dict, args) -> None:
    if args.action == "detect":
        scale = {"ms": 1, "s": 1000}[case["unit"]]
        values = [round(v * scale, 6) if v is not None else None for v in case["samples"]]
        if args.method == "mad":
            score = rolling(values, len(values)-1)
            threshold = 4
        else:
            scores, _ = forest_scores([[v] for v in values], [0])
            score, threshold = scores[-1], 0.65
        result = "review" if score is None else ("alert" if score > threshold else "normal")
        print(args.method, "p95_ms", percentile95([v for v in values if v is not None]),
              "score", score, "threshold", threshold, result)
        event(db, "detect", method=args.method, score=score, threshold=threshold, result=result)
    if args.action == "correlate":
        rows = [dict(row) for row in case["alerts"]]
        if args.group == "service":
            for row in rows:
                row["region"] = "*"
        groups = correlate(rows, [], window=30, mode="topology")
        print(args.group, groups)
        event(db, "correlate", group=args.group, groups=groups)
    if args.action == "investigate":
        for kind in args.tools.split(","):
            if kind not in ("metrics", "logs", "traces"):
                raise ValueError("Unsupported tool")
            records = query(kind, case["observations"], case["incident"])
            print(kind, records)
            event(db, "query", source=args.source, kind=kind, ids=[r["id"] for r in records])
            if not records:
                print("No observations. Escalate.")
                break

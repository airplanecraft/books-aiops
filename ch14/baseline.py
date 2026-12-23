"""Score a sealed human checklist on the same observed windows.
Book: Chapter 14, section 14.5
Run: python ch14/baseline.py BUNDLE SHEET.json
"""
import argparse
import json
from pathlib import Path


def compare(bundle, sheet):
    probes = {r["sequence"]: r for r in bundle["records"] if r["event"] == "probe"}
    if sheet["input"] != bundle["records"][0]["case"]:
        raise ValueError("Different input")
    if not probes or set(sheet["windows"]) != {str(i) for i in probes}:
        raise ValueError("Score every observed window exactly once")
    case = bundle["state"]["case"]
    contract = {key: case[key] for key in ("order_id", "lines", "limit_ms")}
    if sheet.get("expected") != contract:
        raise ValueError("Changed client contract")
    wrong = waits = handoffs = 0
    for number, probe in probes.items():
        row = sheet["windows"][str(number)]
        if row.get("observed") != probe["observation"]:
            raise ValueError("Changed client reply")
        if type(row["healthy"]) is not bool or type(row["handoff"]) is not bool:
            raise ValueError("Use true or false for decisions")
        seconds = row["wait_s"]
        if type(seconds) is not int or seconds < 0:
            raise ValueError("Use measured whole seconds for waiting")
        wrong += row["healthy"] != probe["good"]
        waits += seconds
        handoffs += row["handoff"]
    return dict(windows=len(probes), human_errors=wrong, wait_s=waits, handoffs=handoffs,
                model_effect="unmeasured")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("bundle", type=Path)
    parser.add_argument("sheet", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(json.loads(args.bundle.read_text()), json.loads(args.sheet.read_text()))))

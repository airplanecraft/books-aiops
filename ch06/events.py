"""Convert raw observations into traceable episodes and candidate events.
Book: Chapter 6, section 6.4
Run: python ch06/cli.py correlate
"""
from collections import defaultdict


# region: episodes
def episodes(rows: list[dict]) -> list[dict]:
    opened = {}
    result = []
    for row in sorted(rows, key=lambda item: item["second"]):
        key = tuple(sorted(row["labels"].items()))
        if key not in opened:
            event = {"first_second": row["second"], "raw_ids": [], "states": []}
            result.append(event)
            opened[key] = event
        event = opened[key]
        event["raw_ids"].append(row["id"])
        event["states"].append(row["state"])
        if row["state"] == "resolved":
            del opened[key]
    return result
# endregion


# region: compatible
def compatible(first: dict, other: dict, edges: set) -> bool:
    if any(first[key] != other[key] for key in ("region", "version")):
        return False
    pair = (first["service"], other["service"])
    return pair[0] == pair[1] or pair in edges or pair[::-1] in edges
# endregion


def correlate(rows: list[dict], edges, window: int = 30, mode: str = "topology") -> list[dict]:
    if mode not in ("topology", "time") or window < 0:
        raise ValueError("Choose topology or time and a nonnegative window.")
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Raw IDs must be unique.")
    groups = []
    links = {tuple(edge) for edge in edges}
    for row in sorted(rows, key=lambda item: (item["second"], item["id"])):
        for group in groups:
            if row["second"] - group[0]["second"] > window:
                continue
            if mode == "time" or all(compatible(member, row, links) for member in group):
                group.append(row)
                break
        else:
            groups.append([row])
    return [{"event_id": f"E{index:03}", "first_second": group[0]["second"],
             "raw_ids": [item["id"] for item in group]}
            for index, group in enumerate(groups, 1)]


def anomaly_windows(rows: list[dict]) -> list[list[str]]:
    points = defaultdict(list)
    for number, row in enumerate(rows, 2):
        if row["method"] == "forest_three" and row["status"] == "alert":
            points[(row["service"], row["region"])].append((int(row["minute"]), number))
    result = []
    for key in sorted(points):
        prior = None
        for minute, number in sorted(points[key]):
            if prior is None or minute != prior + 1:
                result.append([])
            result[-1].append(f"detections.csv:{number}")
            prior = minute
    return result

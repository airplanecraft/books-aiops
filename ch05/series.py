"""Generate a reproducible minute series and separate incident annotations.
Book: Chapter 5, section 5.1
Run: python lab.py series
"""
import csv
from random import Random

FIELDS = ("minute", "latency_ms", "error_rate", "requests_per_min")


def write_csv(path, fields, rows):
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(rows)


# region: normalize
def normalize(rows, length):
    samples = {}
    for minute, *values in rows:
        if minute in samples and samples[minute] != values:
            raise ValueError(f"Conflicting records at minute {minute}")
        samples[minute] = values
    return [(i, *samples.get(i, [None] * 3)) for i in range(length)]
# endregion


def prepare(folder):
    rng = Random(1729)
    raw, events = [], []
    for i in range(720):
        busy = i % 120 >= 70
        slow = 330 <= i < 342 or 510 <= i < 526
        failing = 426 <= i < 434 or 649 <= i < 663
        load = rng.gauss(200 if busy else 60, 5)
        latency = rng.gauss(90 if busy else 50, 4) + 35 * slow
        errors = rng.uniform(0, .01) + .08 * failing
        raw.append((i, latency, errors, load))
        events.append((i, int(slow or failing)))
    raw.pop(45)
    raw.append(raw[7])
    rng.shuffle(raw)
    write_csv(folder / "received.csv", FIELDS, raw)
    write_csv(folder / "series.csv", FIELDS, normalize(raw, 720))
    write_csv(folder / "annotations.csv", ("minute", "incident"), events)
    print("received=720 unique=719 duplicate=1 gap=45")
    print("train=[0,240) validation=[240,480) test=[480,720)")


def read_series(folder):
    path = folder / "series.csv"
    if not path.exists():
        raise SystemExit("Missing series.csv. Run: python lab.py series")
    with path.open() as stream:
        return [tuple(float(row[k]) if row[k] else None for k in FIELDS[1:])
                for row in csv.DictReader(stream)]


def read_labels(folder):
    with (folder / "annotations.csv").open() as stream:
        return [int(row["incident"]) for row in csv.DictReader(stream)]

"""Daily batch cycle with a later baseline shift.
Book: Chapter 5, section 5.5
Run: python lab.py detect batch
"""
from random import Random
from statistics import median
from detect import choose, counts, rolling
from series import write_csv


# region: same-hour
def same_hour(values, hour, days=3):
    if hour < 24 * days:
        return None
    history = [values[hour - 24 * d] for d in range(1, days + 1)]
    if None in history or values[hour] is None:
        return None
    return values[hour] - median(history)
# endregion


def batch(folder, miss_cost, reveal=True):
    rng = Random(943)
    values, labels = [], []
    for h in range(288):
        peak = h % 24 in (2, 3, 4)
        incident = 147 <= h < 150 or 220 <= h < 223 or 251 <= h < 255
        drift = h >= 258
        values.append(round(50 + 40 * peak + 27 * incident + 12 * drift + rng.uniform(-3, 3), 1))
        labels.append(int(incident))
    write_csv(folder / "batch.csv", ["hour", "duration_ms"], enumerate(values))
    if not reveal:
        print("Blind input: batch.csv, 288 hours. Test begins at hour 192.")
        return
    write_csv(folder / "batch-labels.csv", ["hour", "incident"], enumerate(labels))
    for name, scores, grid in [
        ("short", [rolling(values, i, 6) for i in range(len(values))], range(2, 16)),
        ("hour", [same_hour(values, i) for i in range(len(values))], range(4, 31)),
        ("fixed", values, range(55, 121, 5)),
    ]:
        threshold = choose(scores, labels, range(96, 192), grid, miss_cost)
        c = counts(scores, labels, range(192, 288), threshold)
        print(f"{name} cut={threshold} TP={c['tp']} FP={c['fp']} FN={c['fn']} "
              f"missing={c['missing']} cost={c['fp'] + miss_cost*c['fn']}")
    for h in (242, 260, 284):
        print(f"hour={h} value={values[h]} same_hour_delta={same_hour(values,h):.1f}")

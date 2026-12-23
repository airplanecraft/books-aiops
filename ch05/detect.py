"""Causal detectors and chronological threshold selection.
Book: Chapter 5, section 5.2
Run: python lab.py detect demo
"""
from statistics import median


# region: rolling
def rolling(values, minute, width=30):
    if minute < width or values[minute] is None:
        return None
    history = values[minute-width:minute]
    if None in history:
        return None
    center = median(history)
    spread = median(abs(x - center) for x in history)
    if spread == 0:
        return None
    return (values[minute] - center) / spread
# endregion


# region: forest
def forest_scores(rows, columns):
    from sklearn.ensemble import IsolationForest
    samples = [[row[j] for j in columns] for row in rows]
    train = [sample for sample in samples[:240] if None not in sample]
    model = IsolationForest(random_state=17).fit(train)
    valid = [i for i, sample in enumerate(samples) if None not in sample]
    scores = [None] * len(rows)
    for i, raw in zip(valid, model.score_samples([samples[i] for i in valid])):
        scores[i] = -float(raw)
    return scores, model
# endregion


def counts(scores, labels, indices, threshold):
    result = dict(tp=0, fp=0, fn=0, tn=0, missing=0)
    for i in indices:
        if scores[i] is None:
            result["missing"] += 1
        elif scores[i] > threshold:
            result["tp" if labels[i] else "fp"] += 1
        else:
            result["fn" if labels[i] else "tn"] += 1
    return result


# region: choose
def choose(scores, labels, validation, grid, miss_cost=2):
    def cost(threshold):
        c = counts(scores, labels, validation, threshold)
        return c["fp"] + miss_cost * c["fn"]
    return min(grid, key=cost)
# endregion


def ratio(numerator, denominator):
    return f"{numerator/denominator:.3f}" if denominator else "undefined"

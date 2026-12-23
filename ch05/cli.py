"""Run from the lab root with python lab.py series or python lab.py detect compare.
Book: Chapter 5, section 5.4
Run: python lab.py detect compare
"""
import argparse
import os
from pathlib import Path
from batch import batch
from detect import choose, counts, forest_scores, ratio, rolling
from series import prepare, read_labels, read_series, write_csv

VALID, TEST = range(240, 480), range(480, 720)
GRID = [i / 100 for i in range(40, 81)]


def describe(rows, labels):
    scores, model = forest_scores(rows, (0, 1, 2))
    cut = choose(scores, labels, VALID, GRID)
    fp = next(i for i in VALID if scores[i] > cut and not labels[i])
    normal = min(VALID, key=lambda i: scores[i])
    print(f"trees={len(model.estimators_)} train_complete={model.max_samples_} cut={cut}")
    for i in (normal, fp):
        depths = [tree.decision_path([rows[i]]).nnz - 1 for tree in model.estimators_[:3]]
        print(f"minute={i} raw={-scores[i]:.4f} score={scores[i]:.4f} "
              f"first_tree_depths={depths} label={labels[i]}")


def compare(folder, rows, labels):
    values = [r[0] for r in rows]
    emitted = []
    methods = [
        ("fixed", values, range(60, 131, 5)),
        ("rolling", [rolling(values, i) for i in range(len(values))], range(2, 11)),
        ("forest_one", forest_scores(rows, (0,))[0], GRID),
        ("forest_three", forest_scores(rows, (0, 1, 2))[0], GRID),
    ]
    print("method cut TP FP FN TN missing precision recall coverage")
    for name, scores, grid in methods:
        cut = choose(scores, labels, VALID, grid)
        c = counts(scores, labels, TEST, cut)
        tp, fp, fn, tn, missing = c.values()
        print(name, cut, tp, fp, fn, tn, missing, ratio(tp,tp+fp), ratio(tp,tp+fn),
              ratio(len(TEST)-missing,len(TEST)))
        for i in TEST:
            score = scores[i]
            status = "review" if score is None else ("alert" if score > cut else "normal")
            emitted.append((i, "orders", "west", name, score, cut, status))
    write_csv(folder / "detections.csv", ("minute", "service", "region", "method", "score",
                                        "threshold", "status"), emitted)
    for cut in (4, 3):
        print("rolling cut=", cut, "validation", counts(methods[1][1], labels, VALID, cut))


def main():
    parser = argparse.ArgumentParser()
    verbs = parser.add_subparsers(dest="command", required=True)
    verbs.add_parser("series")
    d = verbs.add_parser("detect")
    d.add_argument("mode", choices=["demo", "forest", "compare", "batch", "preview"])
    d.add_argument("--miss-cost", type=int, default=2)
    args = parser.parse_args()
    folder = Path(os.environ["OPS_RUN"])
    if args.command == "series":
        prepare(folder)
    elif args.mode == "demo":
        values = [48, 50, 52, 60, 88]
        print("past=48,50,52 current=60 width=3 score=", rolling(values, 3, 3))
        values[-1] = -999
        print("changed future score=", rolling(values, 3, 3))
        print("flat=", rolling([50, 50, 50, 60], 3, 3))
    elif args.mode in ("batch", "preview"):
        batch(folder, args.miss_cost, reveal=args.mode == "batch")
    else:
        rows, labels = read_series(folder), read_labels(folder)
        if args.mode == "forest":
            describe(rows, labels)
        else:
            compare(folder, rows, labels)


if __name__ == "__main__":
    main()

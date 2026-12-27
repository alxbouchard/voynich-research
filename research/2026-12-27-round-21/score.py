"""Round 21. Offline scoring of codicological controls. Python >=3.9.

python3 -B score.py --check   # byte-for-byte check against released outputs
python3 -B score.py --write   # regenerate derived tables
python3 -B score.py           # summary only
"""
import argparse
from collections import Counter
import csv
from fractions import Fraction
from io import StringIO
from itertools import combinations, groupby
import json
from random import Random

from readings import HERE, cambridge, english, florence, simple, veterinary

REPS = 9999
SEED = 21077


def diff(a, b):
    return None if a is None or b is None else int(a != b)


def differences(xs):
    return [diff(a, b) for a, b in zip(xs, xs[1:])]


def groups(truth):
    """Indices of adjacent comparisons in each uninterrupted run by kind."""
    out = [[], []]
    for kind, g in groupby(enumerate(truth), key=lambda it: it[1]):
        if kind is not None:
            out[kind].append([i for i, _ in g])
    return out


def counts(predictions, runs):
    return tuple(sum(all(predictions[i] == kind for i in g) for g in gs)
                 for kind, gs in enumerate(runs))


def numerator(hits, runs):
    # Fixed common denominator across the observed result and every null placement.
    return hits[0] * len(runs[1]) + hits[1] * len(runs[0])


def balanced(predictions, runs):
    if not all(runs):
        return None
    return Fraction(numerator(counts(predictions, runs), runs),
                    2 * len(runs[0]) * len(runs[1]))


def blocks(marks):
    """Lengths of consecutive runs. Each abstention is one mobile null block."""
    out = []
    for k, g in groupby(marks):
        n = len(list(g))
        out.extend([None] * n if k is None else [n])
    return out


def shuffled_differences(lengths):
    out = []
    for i, n in enumerate(lengths):
        if i:
            out.append(None if n is None or lengths[i - 1] is None else 1)
        if n:
            out.extend([0] * (n - 1))
    return out


def reference(marks, runs):
    lengths = blocks(marks)
    observed = differences(marks)
    assert shuffled_differences(lengths) == observed
    if not all(runs) or len(lengths) < 2:
        return None
    cutoff = numerator(counts(observed, runs), runs)

    def at_least(variant):
        prediction = shuffled_differences(variant)
        return numerator(counts(prediction, runs), runs) >= cutoff

    ties = sum(at_least(lengths[j:] + lengths[:j]) for j in range(1, len(lengths)))
    rng = Random(SEED)
    exceed = 0
    for _ in range(REPS):
        copy = lengths[:]
        rng.shuffle(copy)
        exceed += at_least(copy)
    return {"blocks": len(lengths), "rotation_ge": ties, "rotations": len(lengths) - 1,
            "rotation_fraction": ties / (len(lengths) - 1),
            "shuffle_ge": exceed, "shuffles": REPS, "shuffle_corrected": (exceed + 1) / (REPS + 1)}


def divide(num, den):
    return num / den if den else None


def pair_counts(marks, targets):
    """Positive = sharing a target. A missing prediction cannot erase a true pair."""
    tab = Counter()
    errors = []
    for i, j in combinations(range(len(marks)), 2):
        pred = diff(marks[i], marks[j])
        truth = diff(targets[i], targets[j])
        tab[truth, pred] += 1
        if truth is not None and truth != pred and (truth == 0 or pred == 0):
            errors.append((i, j, "abstain" if pred is None else "split" if pred else "merge"))
    ok = tab[0, 0]
    positive = ok + tab[0, 1] + tab[0, None]
    proposed = ok + tab[1, 0]
    return {"verifiable": sum(v for (t, p), v in tab.items() if t is not None),
            "same": positive, "predicted_same": proposed, "matched": ok,
            "false_merge": tab[1, 0], "false_split": tab[0, 1], "miss_abstain": tab[0, None],
            "unknown_target": sum(v for (t, p), v in tab.items() if t is None),
            "precision": divide(ok, proposed), "recall": divide(ok, positive)}, errors


def score_series(items, *, ordered=True, resample=True):
    n = len(items)
    # Predictor deliberately receives only the single vector of transcribed marks.
    marks = [simple(x.raw) for x in items]
    pred = differences(marks)
    targets = [x.target for x in items]
    truth = differences(targets)
    k = len(set(targets) - {None})
    valid = n - targets.count(None)
    attempted = n - marks.count(None)
    pairs, errors = pair_counts(marks, targets)
    measures = {"entries": n, "destinations": k, "known": valid, "simple": attempted,
                "abstentions": n - attempted, "pairs": pairs}
    enough = {"targets_90": 10*valid >= 9*n, "marks_90": 10*attempted >= 9*n}
    rules = {"precision": pairs["predicted_same"] > 0 and 5*pairs["matched"] >= 4*pairs["predicted_same"],
             "recall": pairs["same"] > 0 and 5*pairs["matched"] >= 4*pairs["same"]}
    if ordered:
        runs = groups(truth)
        hits = counts(pred, runs)
        s = balanced(pred, runs)
        regular = balanced(differences([i * k // n for i in range(n)]), runs)
        every = balanced([1] * (n - 1), runs)
        gain = None if s is None else s - max(regular, every)
        matrix = Counter(zip(truth, pred))
        measurable = n - 1 - truth.count(None)
        measures["adjacent"] = {
            "verifiable": measurable, "unscored": n - 1 - measurable,
            "changes": truth.count(1), "changes_found": matrix[1, 1],
            "changes_invented": matrix[0, 1], "changes_missed": matrix[1, 0],
            "abstain_change": matrix[1, None], "abstain_same": matrix[0, None],
            "same_found": matrix[0, 0], "same_runs": [hits[0], len(runs[0])],
            "change_runs": [hits[1], len(runs[1])],
            "multi_change_runs": sum(len(g) > 1 for g in runs[1]),
            "multi_change_hits": sum(len(g) > 1 and all(pred[i] == 1 for i in g) for g in runs[1]),
        }
        for label, value in (("score", s), ("regular", regular), ("all_change", every), ("gain", gain)):
            measures[label] = None if value is None else float(value)
        enough.update(intervals=measurable >= 20, same_runs=len(runs[0]) >= 6,
                      change_runs=len(runs[1]) >= 6)
        rules.update(score=s is not None and s >= Fraction(4, 5),
                     gain=gain is not None and gain >= Fraction(3, 20))
        if resample:
            null = measures["null"] = reference(marks, runs)
            rules.update(rotations=bool(null) and 10*null["rotation_ge"] <= null["rotations"],
                         shuffles=bool(null) and 20*(null["shuffle_ge"] + 1) <= REPS + 1)
    else:
        enough.update(entries=n >= 20, pairs=pairs["same"] >= 6)
    measures["minimum_missing"] = [key for key, ok in enough.items() if not ok]
    measures["criteria_missed"] = [key for key, ok in rules.items() if not ok]
    if ordered and not resample:
        decision = "descriptive"
    elif not all(enough.values()):
        decision = "insufficient"
    else:
        decision = "pass" if all(rules.values()) else "fail"
    measures["decision"] = decision
    return measures, errors


def series():
    yield "W7022", veterinary("w7022"), True, True
    yield "W7022_chapter", veterinary("w7022", use_chapters=True), True, True
    yield "W213", english("w213"), True, True
    yield "W1825", english("w1825"), True, True
    yield "W702", veterinary("w702"), False, False
    yield "Florence", florence(), True, True
    yield "Florence_crop", florence(blind=True), True, True
    yield "W213_openings", english("w213", window="spreads"), True, True
    for book in ("w213", "w1825"):
        yield book.upper()+"_first", english(book, how="first"), True, True
        # Post-protocol conservatism check, no new decision from this subset.
        yield book.upper()+"_exact", english(book, how="exact"), True, False


def as_csv(rows):
    stream = StringIO(newline="")
    csv.writer(stream, lineterminator="\n").writerows(rows)
    return stream.getvalue()


def evaluate():
    detail = [["series", "entry", "mark", "key", "target", "match", "pred_to_next", "true_to_next",
               "run_kind", "run_id", "entire_run_correct"]]
    discrepancies = [["series", "entry_a", "entry_b", "error", "mark_a", "mark_b", "target_a", "target_b"]]
    summary = {"Trinity": cambridge()}
    for name, items, ordered, resample in series():
        summary[name], errors = score_series(items, ordered=ordered, resample=resample)
        guess = differences([simple(x.raw) for x in items]) if ordered else []
        real = differences([x.target for x in items]) if ordered else []
        annotations = {}
        for kind, gs in enumerate(groups(real)):
            for j, g in enumerate(gs, 1):
                for i in g:
                    annotations[i] = ["change" if kind else "same", j, int(all(guess[h] == kind for h in g))]
        for i, item in enumerate(items):
            tail = [guess[i], real[i]] if i < len(real) else ["", ""]
            detail.append([name, *item, *tail, *annotations.get(i, ["", "", ""])])
        for i, j, kind in errors:
            a, b = items[i], items[j]
            discrepancies.append([name, a.ref, b.ref, kind, a.raw, b.raw, a.target, b.target])
    outputs = {"results.json": json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
               "predictions.csv": as_csv(detail), "pair_errors.csv": as_csv(discrepancies)}
    return summary, outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--write", action="store_true")
    action.add_argument("--check", action="store_true")
    args = parser.parse_args()
    summary, outputs = evaluate()
    print("series,entries,known,simple,correct_pairs,proposed,true_pairs,score,decision")
    for name, s in summary.items():
        if name == "Trinity":
            continue
        p = s["pairs"]
        print(name, s["entries"], s["known"], s["simple"], p["matched"], p["predicted_same"],
              p["same"], round(s["score"], 5) if s.get("score") is not None else "", s["decision"], sep=",")
    for file, body in outputs.items():
        path = HERE / file
        if args.write:
            path.write_bytes(body.encode("utf-8"))
        if args.check and path.read_bytes() != body.encode("utf-8"):
            raise SystemExit("Mismatch: " + file)
    if args.check:
        print("All three released outputs match.")


if __name__ == "__main__":
    main()

"""Predict transitions without opening reference labels. Indices n and cut start at 1."""
import argparse
from collections import Counter
from functools import lru_cache
from pathlib import Path
from statistics import median

from common import CAL, OUT, groups, read_brush, read_pen, require, table


def jumps(signal):
    triplet = [median(signal[i:i+3]) for i in range(len(signal)-2)]
    for i in range(6, len(signal)-2):
        a, b, c = triplet[i-6], triplet[i-3], triplet[i]
        yield i, round(c-b-max(0., .04-(a-b)), 6), a, b, c


def edges(sequence, direction):
    """Each cut precedes sequence[cut-1] in page order, even on reversal."""
    reverse = direction == "reverse"
    data = sequence[::-1] if reverse else sequence
    for i, score, a, b, c in jumps([r["depth"] for r in data]):
        j = len(sequence)-i if reverse else i
        u, v = sequence[j-1:j+1]
        linebreak = u["row"] != v["row"]
        x = v["left"] if linebreak else (u["right"]+v["left"])/2
        window = data[i-6:i+3]
        yield dict(series=v["series"], part=v["part"], direction=direction, cut=j+1,
                   row=v["row"], x=float(x), pitch=v["pitch"], score=score, A=a, B=b, C=c,
                   wrap=int(linebreak), cross=int(window[0]["row"] != window[-1]["row"]),
                   occupancy=round(sum(w["used"] for w in window)/sum(w["pixels"] for w in window), 6))


def conflict(a, b):
    return (a["part"] == b["part"] and (abs(a["cut"]-b["cut"]) < 6
            or (a["row"] == b["row"] and abs(a["x"]-b["x"]) <= 2*a["pitch"])))


def peaks(candidates):
    chosen = []
    for a in sorted(candidates, key=lambda b: (-b["score"], b["part"], b["cut"])):
        if all(not conflict(a, b) for b in chosen):
            chosen.append(a)
            if len(chosen) == 2:
                break
    return chosen


def pen_predictions(profiles):
    out = []
    for name, rr in groups(profiles, "series").items():
        if name == CAL:
            continue
        batches = groups([r for r in rr if r["keep"]], "part")
        for direction in ("forward", "reverse"):
            allcuts = []
            for block in batches.values():
                require([r["n"] for r in block] == list(range(1, len(block)+1)), name)
                allcuts.extend(edges(block, direction))
            byscore = sorted(allcuts, key=lambda r: (-r["score"], r["part"], r["cut"]))
            winners = peaks(allcuts)
            for j, r in enumerate(byscore):
                out.append(dict(**r, rank=j+1, pick=winners.index(r)+1 if r in winners else 0))
    return out


def wins_ranks(scores):
    """Doubled midrank minus one: wins against all other scores, counting a tie as 1."""
    return tuple(sum((a > b) - (a < b) for b in scores)+len(scores)-1 for a in scores)


def brush_predictions(cells):
    result = []
    for key, rr in groups(cells, "source", "column").items():
        require([r["index"] for r in rr] == list(range(1, len(rr)+1)), str(key))
        for method in ("forward", "interior", "reverse", "width", "certain"):
            entries = []
            for i in range(1, len(rr)):
                if method in ("interior", "reverse") and i+1 == len(rr):
                    continue
                a, b = rr[i], rr[i+1] if method == "reverse" else rr[i-1]
                uncertain = int(a["unsure"] or b["unsure"])
                if method == "certain" and uncertain:
                    continue
                field = "thickness" if method == "width" else "depth"
                entries.append(dict(source=key[0], column=key[1], index=i+1, method=method,
                                    score=round(a[field]-b[field], 6), uncertain=uncertain))
            ranks = wins_ranks([r["score"] for r in entries])
            for r, rank in zip(entries, ranks):
                result.append(dict(**r, rank2=rank))
    return result


def gain2(rank2, labels, offset=0):
    """Twice area-under-ROC numerator in one column. Labels are zero-based."""
    m = len(labels)
    return sum(rank2[(i+offset) % len(rank2)] for i in labels) - m*(m-1)


def combine(histograms):
    hist = Counter({0: 1})
    for col in histograms:
        tmp = Counter()
        for v, a in hist.items():
            for w, b in col.items():
                tmp[v+w] += a*b
        hist = tmp
    return hist


def tail(observed, hist):
    total = sum(hist.values())
    count = sum(c for v, c in hist.items() if v >= observed)
    return count, total


@lru_cache(maxsize=8)
def one_per_column(lengths):
    """No ties assumed. All singleton cyclic shifts visit every possible rank."""
    return combine(Counter(range(0, 2*n, 2)) for n in lengths)


def predict(root=OUT, check=False, mode="full"):
    if mode in ("full", "pen"):
        table(root/"frontieres.tsv", pen_predictions(read_pen(root)), check)
    if mode in ("full", "brush"):
        table(root/"classements.tsv", brush_predictions(read_brush(root)), check)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, default=OUT)
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--mode", choices=("pen", "brush", "full"), default="full")
    a = cli.parse_args()
    predict(a.output, a.check, a.mode)

"""Join the already recorded brush predictions and the artist's marks."""
import argparse
from collections import Counter
from pathlib import Path

from common import IN, KEYS, OUT, groups, hashfile, read_brush, require, rows, table
from rank import combine, gain2, tail, wins_ranks

METHODS = ("forward", "interior", "reverse", "width", "certain")


def identify(boxes, refs):
    cols = groups(boxes, "source", "column")
    events, used = [], set()
    for r in refs:
        k = r["source"], r["column"]
        y = r["y"]

        def distance(b):
            gap = max(b["top"]-y, 0, y-b["bottom"])
            return (int(not b["top"] <= y < b["bottom"]), gap, abs((b["bottom"]+b["top"])/2-y), b["index"])

        box = min(cols[k], key=distance)
        outside, gap, offset, i = distance(box)
        state = r["status"]
        require(state in ("reload", "start", "uncertain"), str(r))
        if i == 1:
            role = "initial"
        elif state != "reload":
            role = "excluded"
        elif (*k, i) in used:
            role = "duplicate"
        else:
            role = "target"
            used.add((*k, i))
        events.append(dict(source=k[0], column=k[1], x=r["x"], y=y, status=state,
                           index=i, outside=outside, gap=gap, center_offset=offset,
                           unsure=box["unsure"], role=role))
    return events


def mark_predictions(predictions, events):
    def index(r):
        return r["source"], r["column"], r["index"]

    targets = {index(r) for r in events if r["role"] == "target"}
    exclude = {index(r) for r in events if r["role"] == "excluded"} - targets
    return [dict(**r, marked=int(index(r) in targets)) for r in predictions if index(r) not in exclude]


def distributions(records):
    indep, together = [], []
    pairs = wins = marked = 0
    for work in groups(records, "source").values():
        joint = [0]*100
        for col in groups(work, "column").values():
            rr = sorted(col, key=lambda r: r["index"])
            ranks = wins_ranks([r["score"] for r in rr])
            mask = [i for i, r in enumerate(rr) if r["marked"]]
            n, m = len(rr), len(mask)
            pairs += m*(n-m)
            marked += m
            gains = [gain2(ranks, mask, offset) for offset in range(n)]
            wins += gains[0]
            indep.append(Counter(gains))
            joint = [g+gains[i*n//100] for i, g in enumerate(joint)]
        together.append(Counter(joint))
    return marked, pairs, wins, combine(indep), combine(together)


def report(method, label, data):
    m, pairs, wins, h1, h2 = distributions(data)
    a, n = tail(wins, h1)
    b, k = tail(wins, h2)
    return dict(method=method, sample=label, candidates=len(data), targets=m, pairs=pairs,
                wins2=wins, fraction=round(wins/(2*pairs), 8) if pairs else "NA",
                extreme=a, total=n, p=round(a/n, 9) if pairs else "NA",
                common_extreme=b, common_total=k, p_common=round(b/k, 9) if pairs else "NA")


def calculate(marked):
    result = []
    for method in METHODS:
        rr = [r for r in marked if r["method"] == method]
        sources = groups(rr, "source")
        for label, labels in sources.items():
            result.append(report(method, label, labels))
            for c, data in groups(labels, "column").items():
                result.append(report(method, f"{label}.{c}", data))
        result.append(report(method, "all", rr))
    return result


def decision(result):
    totals = {r["method"]: r for r in result if r["sample"] == "all"}
    f, inside, rev, width = [totals[k] for k in METHODS[:4]]
    per = [r for r in result if r["method"] == "forward" and r["sample"].isdigit()]
    require(inside["pairs"] == rev["pairs"], "non-comparable directional pairs")
    return dict(all_three=(len(per) == 3 and all(r["wins2"] > r["pairs"] for r in per)),
                exact=(f["pairs"] > 0 and f["extreme"]*40 <= f["total"]),
                direction=(inside["pairs"] > 0 and inside["wins2"] > rev["wins2"]),
                beats_width=(f["wins2"]*width["pairs"] > width["wins2"]*f["pairs"]))


def run(root=OUT, check=False):
    key = IN/"brushkey.tsv"
    require(hashfile(key) == KEYS[key.name], "brush answer key changed")
    refs = rows(key, ("column",), ("x", "y"))
    events = identify(read_brush(root), refs)
    predictions = rows(root/"classements.tsv", ("column", "index", "rank2", "uncertain"), ("score",))
    marked = mark_predictions(predictions, events)
    result = calculate(marked)
    table(root/"reperes.tsv", events, check)
    table(root/"comparaisons.tsv", result, check)
    return decision(result)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, default=OUT)
    cli.add_argument("--check", action="store_true")
    a = cli.parse_args()
    print(run(a.output, a.check))

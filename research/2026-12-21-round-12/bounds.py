"""Retrospective capacity audit. Cannot change any decision in score.py.

One witness ranking and one cycle certificate per cell make each maximum
checkable by direct counting, independently of the subset recurrence.
"""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, permutations, product
from pathlib import Path


def records(f):
    with f.open(encoding="ascii", newline="") as stream:
        yield from csv.DictReader(stream)


def write(f, rows):
    with f.open("x", encoding="ascii", newline="") as stream:
        w = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def optimum(c, letters):
    # Remove the highest ranked letter. Compare the rest among themselves.
    # Units are half points throughout. All orders only on observed letters.
    tab = [(0, "")]
    for mask in range(1, 1 << len(letters)):
        present = [(i, a) for i, a in enumerate(letters) if mask & (1 << i)]
        choices = []
        for i, a in present:
            score, rest = tab[mask ^ (1 << i)]
            gain = c[a, a] + 2 * sum(c[a, b] for j, b in present if j != i)
            choices.append((score + gain, a + rest))
        tab.append(max(choices))
    return tab[-1]


def bound(c):
    letters = sorted({a for pair in c for a in pair})
    n = sum(c.values())
    eq = sum(c[a, a] for a in letters)
    loss = sum(min(c[a, b], c[b, a]) for a, b in combinations(letters, 2))
    # Allow arbitrary (even cyclic) preferences between distinct letters.
    loose = 2 * n - eq - 2 * loss
    best, order = optimum(c, letters)
    # A directed triangle forces any ranking to go against >= 1 majority.
    # One such triangle suffices for every nonzero gap in the observed data.
    cycle = next((a+b+d for a, b, d in permutations(letters, 3)
                  if c[a,b] > c[b,a] and c[b,d] > c[d,b] and c[d,a] > c[a,d]), "")
    upper = loose - 2 * int(bool(cycle))
    direct = eq + 2 * sum(c[a, b] for a, b in combinations(order, 2))
    if sorted(order) != letters or best != upper or upper != direct:
        raise ValueError("A tighter certificate is needed for these inputs")
    return dict(n=n, identical=eq, minority=loss, unconstrained_halfpoints=loose,
                cycle=cycle, witness_high_first=order, ordered_halfpoints=best,
                ordered_fraction=str(F(best, 2*n)), ordered_score=round(best/(2*n), 9))


def run(folder, out):
    out.mkdir(exist_ok=False)
    dist = defaultdict(Counter)
    for row in records(folder/"observed/pairs.csv"):
        if row["target"] not in ("M","T"):
            continue
        cols = ("left", "right") if row["start_side"] == "L" else ("right", "left")
        dist[row["edition"], row["group"], row["target"]][tuple(row[k] for k in cols)] += 1
    grid, detail, summary = [], [], []
    for ed, tag in product(("ZL","IT"), ("L","right")):
        relaxed = strict = F(0)
        for q in ("M","T"):
            c = dist[ed, tag, q]
            cap = bound(c)
            base = dict(edition=ed, group=tag, target=q)
            grid.append({**base, **cap})
            for a, b in sorted(c):
                if c[a, b]:
                    detail.append(dict(**base, start_initial=a, interior_initial=b, n=c[a,b]))
            strict += F(cap["ordered_fraction"])/2
            relaxed += F(cap["unconstrained_halfpoints"], 4*cap["n"])
        summary.append(dict(edition=ed, group=tag, pairwise_exact=str(relaxed),
                            pairwise=round(float(relaxed),9), ordered_exact=str(strict),
                            ordered=round(float(strict),9), reaches_cut=int(strict >= F(675,1000))))
    write(out/"cells.csv", grid)
    write(out/"orientations.csv", detail)
    write(out/"maximum.csv", summary)

    # Only compare collision rates in fresh runs with unchanged lists.
    # Loss variants reselect the sites, so are explicitly out of scope here.
    checks = defaultdict(list)
    for r in records(folder/"fresh.csv"):
        if r["arm"].startswith("loss_"):
            continue
        for ed in ("ZL", "IT"):
            if r["support"] != "1" or [r[ed+"L"+q+"_n"] for q in "MT"] != ["56","39"]:
                raise ValueError("unexpected support")
            checks[ed,r["arm"]].append(sum(int(r[ed+"L"+q+"_same"]) for q in "MT"))
    rates = []
    for (ed, arm), values in sorted(checks.items()):
        actual = sum(r["identical"] for r in grid if r["edition"] == ed and r["group"] == "L")
        rates.append(dict(edition=ed, arm=arm, runs=len(values), n=95, observed=actual,
                          mean_same=round(sum(values)/len(values),3), min_same=min(values),
                          max_same=max(values), at_least_observed=sum(k>=actual for k in values)))
    write(out/"collision_check.csv", rates)
    print("Checked maxima by recurrence and direct cycle certificates for", len(grid), "cells.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("python3 -I -B bounds.py RESULTS NEW_FOLDER")
    run(*(Path(v) for v in sys.argv[1:]))

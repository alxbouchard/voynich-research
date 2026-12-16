"""Pre-key checks with known offsets and simulated label locations."""
import argparse
from collections import Counter
from pathlib import Path
from random import Random

from common import CAL, IN, OUT, groups, require, rows, table
from rank import gain2, jumps, one_per_column, tail, wins_ranks


def injections(profiles):
    require({r["series"] for r in profiles} == {CAL}, "calibration source")
    parts = groups([r for r in profiles if r["keep"]], "part")
    results = []
    for amplitude in (0., .25, .5, .75):
        error = Counter()
        for block in parts.values():
            series = [r["depth"] for r in block]
            for start in range(0, len(series)-31, 4):
                base = series[start:start+32]
                for cut in range(8, 25):
                    data = base.copy()
                    for j in range(1, 9):
                        data[cut-9+j] = round(base[cut-9+j] * (1-amplitude*j/8), 6)
                    guess = max(jumps(data), key=lambda pair: pair[1])[0]
                    error[abs(cut-guess)] += 1
        n = sum(error.values())
        ok = sum(error[i] for i in (0, 1, 2))
        results.append(dict(task="pen", amplitude=amplitude, count=n, hit=ok, rate=round(ok/n, 6)))
    return results


def artificial_works(boxes, trials=4096, seed=161):
    lengths = tuple(len(rr)-1 for rr in groups(boxes, "source", "column").values())
    require(len(lengths) == 8 and sum(lengths) == 77, "box geometry")
    rng = Random(seed)
    nullhist = one_per_column(lengths)
    outcomes = Counter()
    for _ in range(trials):
        observed = [0, 0]
        for n in lengths:
            signal = [rng.uniform(.4, .8) for _ in range(n+1)]
            label = rng.randrange(n)
            for inject in (0, 1):
                if inject:
                    signal[label:label+2] = [.15, .90]
                scores = [x-y for x, y in zip(signal[1:], signal)]
                require(len(set(scores)) == n, "tie invalidates singleton calibration shortcut")
                observed[inject] += gain2(wins_ranks(scores), (label,))
        for inject, value in enumerate(observed):
            a, b = tail(value, nullhist)
            outcomes[inject] += int(40*a <= b)
    return [dict(task="brush", amplitude=label, count=trials, hit=outcomes[i],
                 rate=round(outcomes[i]/trials, 6)) for i, label in enumerate(("absent", "present"))]


def run(root=OUT, check=False):
    records = rows(root / "calibrage.tsv", ("keep", "part"), ("depth",))
    res = injections(records) + artificial_works(rows(IN / "jcells.tsv"))
    table(root/"controles.tsv", res, check)
    c, s, a, b = (res[k] for k in (0, 3, 4, 5))
    return dict(pen=(s["count"] >= 100 and s["hit"]*5 >= s["count"]*4
                     and c["hit"]*5 <= c["count"]*2),
                brush=(b["hit"]*10 >= 9*b["count"] and a["hit"]*20 <= a["count"]))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, default=OUT)
    cli.add_argument("--check", action="store_true")
    a = cli.parse_args()
    print(run(a.output, a.check))

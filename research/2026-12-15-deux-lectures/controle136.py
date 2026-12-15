"""Before looking at crossings, play against known hidden cuts and matched noise."""
from bisect import bisect_right
from itertools import accumulate
from math import comb
from random import Random
from table136 import OUT, extended, factors, form, iv, law, predict, strict, verify_small


def drawer(d):
    values, weights = zip(*sorted(d.items()))
    cdf = list(accumulate(weights))
    return lambda rng: values[bisect_right(cdf, rng.randrange(cdf[-1]))]


def trial(draw, rng, uniform, weights):
    positive, negative = [], []
    attempts = 0
    while len(positive) < 200:
        attempts += 1
        a = form(*(f(rng) for f in draw))
        b = form(*(f(rng) for f in draw))
        w = a + b
        if strict(w) or not extended.fullmatch(w):
            continue
        valid, mode, center, greedy = predict(w, weights)
        assert len(a) in valid
        for sample, key in [(positive, len(a)), (negative, uniform.choice(valid))]:
            sample.append((len(valid), mode, center, greedy, key))
    return attempts, positive, negative


def score(sample):
    count = len(sample)
    hits = sum(m == k for _, m, _, _, k in sample)
    aa = [row for row in sample if row[0] > 1]
    n = len(aa)
    wins = sum(m == k != c for _, m, c, _, k in aa)
    losses = sum(m != k == c for _, m, c, _, k in aa)
    diff = wins + losses
    tail = sum(comb(diff, i) for i in range(wins, diff + 1))
    p = tail / 2 ** diff
    ok = (5*hits >= 4*count and n >= 20 and 20*(wins-losses) >= n and 40*tail <= 2**diff)
    return dict(total=count, hits=hits, abstain=sum(m == 0 for _, m, _, _, _ in sample),
                middle=sum(c == k for _, _, c, _, k in sample),
                regex=sum(g == k for _, _, _, g, k in sample), ambiguous=n,
                hits_ambiguous=sum(m == k for _, m, _, _, k in aa),
                wins=wins, losses=losses, p=p, passed=int(ok))


def main():
    n = verify_small()
    weights, _ = law()
    draws = list(map(drawer, factors()))
    rows = []
    for rep in range(50):
        attempts, pos, neg = trial(draws, Random(136000 + rep), Random(136050 + rep), weights)
        for case, sample in [('two_turns', pos), ('random_valid_cut', neg)]:
            rows.append(dict(case=case, repetition=rep, proposals=attempts, **score(sample)))
    iv.write_csv(OUT / 'calibration.csv', rows)
    print(n, 'exhaustive small cases')
    for typ in ('two_turns', 'random_valid_cut'):
        sel = [r for r in rows if r['case'] == typ]
        print(typ, {k: sum(r[k] for r in sel) for k in sel[0] if k not in ('case', 'repetition', 'p')})


if __name__ == '__main__':
    main()

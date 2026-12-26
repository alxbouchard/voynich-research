"""Second calculation on the four *constructed* tables only.

Use exact positions in thousandths, integer costs, permutation by pair indexes
and bit masks of the errors. No imports from the first implementation.
"""
from collections import Counter
from itertools import product

N = 16


def second(classes, enabled):
    # All pairs in a row are separated by >=190 units, within-pair distance 10.
    # Both the direction and the length are constant across all 32 positions.
    # Geometry divides the sum by 4. Extra cost is Hamming / 5.
    # Multiplying the comparison by 4000 gives Manhattan + 800 * Hamming.
    pos = [(x + offset, y) for y in (250, 750)
           for x in (170, 370, 570, 770) for offset in (0, 10)]
    train = (classes * 8)[:N]
    test = ''.join(train[i ^ 1] for i in range(N))
    codes = {'H': 0, 'R': 25, 'B': 22, 'A': 15}

    def cost(i, j, use):
        x, y = pos[i]
        u, v = pos[j]
        return (abs(x + 2 - u) + abs(y-v)
                + 800 * use * bin(codes[test[i]] ^ codes[train[j]]).count("1"))

    def sequences(s):
        return [''.join(s[i ^ f[i//2]] for i in range(N))
                for f in product((0, 1), repeat=8)]

    def masks(seq):
        return {k: sum(1 << i for i, s in enumerate(seq) if s == k) for k in classes}

    def hits(a, b):
        return sum(bin(a[c] & b[c]).count("1") for c in classes)

    def vote(data, order):
        top = [data[x] for x in order]
        return max(top, key=top.count)

    near = [[[j for _, j in sorted((cost(i, j, use), j)
                                   for j in range(N))[:3]]
             for i in range(N)] for use in (False, enabled)]
    truth = list(map(masks, sequences(test)))
    hist = Counter()
    seen = None
    for data in sequences(train):
        g, f = (masks([vote(data, row) for row in matrix]) for matrix in near)
        for actual in truth:
            simple, extra = hits(g, actual), hits(f, actual)
            # Classes have exactly equal counts throughout.
            delta = extra - max(simple, N // len(classes))
            if seen is None:
                improved = sorted(c for c in classes
                                  if bin(f[c] & actual[c]).count("1")
                                  > (bin(g[c] & actual[c]).count("1")
                                     if simple >= N // len(classes)
                                     else (N // len(classes) if c == min(classes) else 0)))
                seen = (simple, extra, delta, improved)
            hist[delta] += 1
    ns = sum(hist.values())
    k = next(j for j in sorted(hist) if 20 * sum(hist[x] for x in hist if x <= j) >= ns * 19)
    simple, extra, delta, improved = seen
    return dict(classes=classes, signal=enabled, geometry=simple/N, enriched=extra/N,
                assignments=ns, q95=k/N, gain=delta/N, helped=improved,
                at_least_observed=sum(hist[x] for x in hist if x >= delta),
                detected=(10*delta >= N and delta > k and len(improved) >= 2))


if __name__ == "__main__":
    for variant in ("HRBA", "RA"):
        for signal in (True, False):
            print(second(variant, signal))

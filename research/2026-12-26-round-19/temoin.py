"""Paired synthetic control only. No historical labels or external inputs."""
from collections import Counter
from dataclasses import dataclass
from math import ceil
from random import Random


@dataclass(frozen=True)
class Segment:
    key: str
    x: float
    y: float
    angle: int
    length: float
    bits: str
    target: str


def distance(p, q, extra=False):
    angle = abs(p.angle - q.angle) % 360
    base = (abs(p.x-q.x) + abs(p.y-q.y) + min(angle, 360-angle)/180
            + abs(p.length-q.length)) / 4
    if not extra:
        return base
    return base + sum(a != b for a, b in zip(p.bits, q.bits)) / 5


def pair(items):
    """Match within one book using geometry alone. Angles are in degrees."""
    groups = [(p.y >= .5, (p.angle % 360)//90) for p in items]
    free = set(range(len(items)))
    result = []
    for i in sorted(free, key=lambda j: items[j].key):
        if i not in free:
            continue
        free.remove(i)
        candidates = [j for j in free if groups[j] == groups[i]]
        if candidates:
            j = min(candidates, key=lambda j: (distance(items[i], items[j]), items[j].key))
            free.remove(j)
            result.append((i, j))
    return result


def discordant(items):
    # A matched pair with identical labels has only one distinct assignment.
    return [(i, j) for i, j in pair(items) if items[i].target != items[j].target]


def neighbors(train, test, extra):
    if len(train) < 3:
        raise ValueError("need at least three training records")
    return [sorted(range(len(train)),
                   key=lambda i: (distance(q, train[i], extra), train[i].key))[:3]
            for q in test]


def predict(choices, labels):
    def vote(i, j, k):
        # If three different choices tie, the first neighbor wins.
        return labels[j] if labels[j] == labels[k] else labels[i]
    return tuple(vote(*idx) for idx in choices)


def score(target, guess, classes):
    totals = Counter(target)
    # Every class must be represented in the evaluation set.
    if set(totals) != set(classes):
        raise ValueError("missing or unexpected response")
    hit = Counter(a for a, b in zip(target, guess) if a == b)
    recalls = {k: hit[k]/totals[k] for k in classes}
    return sum(recalls.values()) / len(classes), recalls


def swap(initial, pairs, mask):
    labels = list(initial)
    for bit, (i, j) in enumerate(pairs):
        if mask & (1 << bit):
            labels[i], labels[j] = labels[j], labels[i]
    return tuple(labels)


def evaluate(train, test, classes):
    labels = tuple(p.target for p in train)
    truth = tuple(p.target for p in test)
    if any(min(v.count(c) for c in classes) < 2 for v in (labels, truth)):
        raise ValueError("fewer than two examples per class in one book")
    left, right = discordant(train), discordant(test)
    size = len(left) + len(right)
    if size < 5:
        raise ValueError("fewer than 32 distinct assignments")
    near = [neighbors(train, test, e) for e in (False, True)]
    counts = Counter(labels)
    # Every paired swap keeps both books' class totals unchanged.
    majority = min(classes, key=lambda c: (-counts[c], c))
    mono = (majority,) * len(test)
    base = score(truth, mono, classes)[0]

    def predictions(mask):
        lab = swap(labels, left, mask)
        return tuple(predict(n, lab) for n in near)

    # Small exact enumeration: cache only the training side of a permutation.
    def gains():
        known = {}
        if size <= 16:
            masks = range(1 << size)
        else:
            rng = Random(1901)
            masks = [0] + [rng.getrandbits(size) for _ in range(19999)]
        for mask in masks:
            a = mask & ((1 << len(left))-1)
            if a not in known:
                known[a] = predictions(a)
            geo, full = known[a]
            other = swap(truth, right, mask >> len(left))
            g, f = [score(other, guess, classes)[0] for guess in (geo, full)]
            yield round(f - max(base, g), 12)

    reference = list(gains())
    gain = reference[0]
    limit = sorted(reference)[ceil(.95 * len(reference))-1]
    geo, full = predictions(0)
    geometry, rg = score(truth, geo, classes)
    complete, rf = score(truth, full, classes)
    strongest = rg if geometry >= base else score(truth, mono, classes)[1]
    helped = [k for k in classes if rf[k] > strongest[k]]
    return dict(n_train=len(train), n_test=len(test), classes=classes,
                n_pairs=[len(left), len(right)], enumerated=size <= 16,
                assignments=len(reference), majority=base, geometry=geometry,
                enriched=complete, gain=gain, helped=helped, q95=limit,
                at_least_observed=sum(v >= gain for v in reference),
                same_predictions=geo == full,
                detected=(gain >= .1 and gain > limit and len(helped) >= 2))


def toy(classes, signal, second):
    order = {("HRBA", False): "HRBA", ("HRBA", True): "RHAB",
             ("RA", False): "RA", ("RA", True): "AR"}[classes, second]
    states = dict(H="00000", R="11001", B="10110", A="01111")
    for i in range(16):
        c = order[i % len(order)]
        x = .17 + .20 * ((i//2) % 4) + .01 * (i % 2) + .002 * second
        yield Segment(f'{int(second)}-{i:02d}', x, .25 + .5 * (i//8), 80,
                      .10, states[c] if signal else "00000", c)


def controls():
    result = []
    for classes in ("HRBA", "RA"):
        for signal in (True, False):
            a, b = (tuple(toy(classes, signal, side)) for side in (False, True))
            res = evaluate(a, b, classes)
            if (res["n_pairs"] != [8, 8] or res["assignments"] != 65536
                    or res["same_predictions"] == signal or (not signal and res["detected"])
                    or (signal and res["enriched"] != 1)):
                raise ValueError("synthetic control failed")
            result.append(dict(signal=signal, expected_detection=signal,
                               as_expected=(res["detected"] == signal), **res))
    return result


if __name__ == "__main__":
    import json
    print(json.dumps(controls(), indent=2, sort_keys=True))

"""Synthetic checks and exhaustive verification. No manuscript input is opened."""
from __future__ import annotations

from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import accumulate, combinations, product
from math import comb
from random import Random

from bound135 import (Table, edge, lower_tail, minimum_restorations, passes,
                      statistic, union_edge, worst, write_csv, write_json)

SEED = 20261215135
REPS = 1000


def margins(max_n):
    """Every 2 x 2 table, including zeros, plus every pair of editable counts."""
    for n in range(1, max_n + 1):
        for y_short in range(n + 1):
            for dy_short in range(n - y_short + 1):
                for y_long in range(n - y_short - dy_short + 1):
                    dy_long = n - y_short - dy_short - y_long
                    t = Table(n, dy_short + dy_long, y_long + dy_long, dy_long)
                    assert t.cells() == (y_short, dy_short, y_long, dy_long)
                    for a in range(dy_short + 1):
                        for b in range(y_short + 1):
                            yield t, a, b


@lru_cache(None)
def assignments(t):
    """Enumerate actual positions of ee. No mass formula or convolution."""
    return [sum(i < t.d for i in selected)
            for selected in combinations(range(t.n), t.k)]


@lru_cache(None)
def brute(tables):
    draws = [sum(y) for y in product(*(assignments(t) for t in tables))]
    obs = sum(t.x for t in tables)
    assert sum(draws) == len(draws) * (obs - statistic(tables))
    return Fraction(sum(x <= obs for x in draws), len(draws))


@lru_cache(None)
def direct_minimum(tables):
    return min(sum(changes)
               for changes in product(*(range(t.d - t.x + 1) for t in tables))
               if statistic([t.restore(c) for t, c in zip(tables, changes, strict=True)]) >= 0)


def exhaustive(max_n, size):
    cases = checked = 0
    for row in product(margins(max_n), repeat=size):
        tables = tuple(t for t, _, _ in row)
        bound = worst(tables, [a for _, a, _ in row])
        assert minimum_restorations(tables) == direct_minimum(tables)
        restores = [[t.restore(i, j) for i in range(a + 1) for j in range(b + 1)]
                    for t, a, b in row]
        largest_p = largest_s = None
        for proposed in product(*restores):
            p = brute(proposed)
            s = statistic(proposed)
            assert lower_tail(proposed) == p
            largest_p = p if largest_p is None else max(largest_p, p)
            largest_s = s if largest_s is None else max(largest_s, s)
            checked += 1
        assert largest_p == lower_tail(bound)
        assert largest_s == statistic(bound)
        if size == 2:
            for skip in range(2):
                assert statistic(bound) - bound[skip].score() == bound[1 - skip].score()
        cases += 1
    return dict(strata=size, max_n_each=max_n, observed_and_editable=cases,
                candidate_tables_checked=checked)


def checks():
    # A break occurs after the one-based index of the word on its left.
    a = ('o', 'qokedy', 'qo', 't')
    assert edge(a, (), 3) == (1, 'line')
    assert edge(a, (), 2) == (2, 'line')
    assert edge(a, (), 1) == (3, 'farther')
    assert edge(a, (2,), 1) == (1, 'drawing')
    assert edge(a, (2,), 0) == (2, 'drawing')
    assert edge(a, (1, 3), 1) == (2, 'drawing')
    assert edge(('qokedy', None, 'o'), (), 0) == (1, 'unknown')
    assert edge(('qokedy', 'dy', None), (), 0) == (2, 'unknown')
    assert union_edge((3, 'farther'), (1, 'unknown')) == (1, 'unknown')
    assert union_edge((1, 'unknown'), (1, 'drawing')) == (1, 'drawing')
    assert passes(Fraction(1, 100)) and not passes(Fraction(1, 99))
    assert lower_tail([Table(100, 1, 99, 0)]) == Fraction(1, 100)
    return [exhaustive(6, 1), exhaustive(3, 2)]


def latent(rng, tilted):
    # Sample individual positions conditional on 10 dy and 10 ee in 20 slots.
    if not tilted:
        return frozenset(rng.sample(range(20), 10))
    # Noncentral hypergeometric with odds 1/4. Uniform within each suffix.
    weights = [comb(10, x) ** 2 * 4 ** (10 - x) for x in range(11)]
    x = bisect_right(list(accumulate(weights)), rng.randrange(sum(weights)))
    return frozenset(rng.sample(range(10), x) + rng.sample(range(10, 20), 10 - x))


def calibrate():
    details = []
    summary = []
    for number, name in enumerate(('independent', 'edge_only', 'persistent')):
        rng = Random(SEED + number)
        counts = Counter()
        for rep in range(REPS):
            original, observed, editable = [], [], []
            changes = 0
            for _ in range(32):
                planned = latent(rng, name == 'persistent')
                long_dy = sorted(z for z in planned if z < 10)
                if name == 'independent':
                    final = set(rng.sample(range(20), 2))
                    erase = set()
                else:
                    erase = set(long_dy[:2])
                    final = erase | set(rng.sample(range(10, 20), 2 - len(erase)))
                outcome = planned - erase
                changes += len(erase)
                original.append(Table(20, 10, 10, len(long_dy)))
                observed.append(Table(20, 10, len(outcome),
                                      sum(i < 10 for i in outcome)))
                editable.append(sum(z < 10 and z not in outcome for z in final))
            corrected = worst(observed, editable)
            if name != 'independent':
                assert corrected == original
            prior, raw, high = map(lower_tail, (original, observed, corrected))
            assert raw <= prior <= high
            for key, p in [('planned', prior), ('observed', raw), ('bound', high)]:
                counts[key] += int(passes(p))
            details.append(dict(scenario=name, experiment=rep + 1, reductions=changes,
                                planned_x=sum(t.x for t in original),
                                written_x=sum(t.x for t in observed),
                                restored_x=sum(t.x for t in corrected),
                                p_planned=format(float(prior), '.12g'),
                                p_written=format(float(raw), '.12g'),
                                p_bound=format(float(high), '.12g'),
                                reject_written=int(passes(raw)), reject_bound=int(passes(high))))
        if name == 'independent':
            ok = counts['observed'] <= 30 and counts['bound'] <= 30
        elif name == 'edge_only':
            ok = counts['observed'] >= 800 and counts['bound'] <= 30
        else:
            ok = counts['bound'] >= 900
        summary.append(dict(scenario=name, seed=SEED + number, experiments=REPS,
                            rejections_planned=counts['planned'],
                            rejections_written=counts['observed'],
                            rejections_bound=counts['bound'], passed=ok))
    return summary, details


def main():
    if not __debug__:
        raise RuntimeError('Calibration requires assertions.')
    exhaustive_results = checks()
    summary, details = calibrate()
    ready = all(c['passed'] for c in summary)
    record = dict(exhaustive=exhaustive_results, simulations=summary, passed=ready)
    write_csv('simulations.csv', details)
    write_json('controls.json', record)
    print(record)
    if not ready:
        raise SystemExit('Calibration failed. Stop before the manuscript.')


if __name__ == '__main__':
    main()

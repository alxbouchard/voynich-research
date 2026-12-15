"""Exact upper bounds for one-way ee -> e changes, with y/dy held fixed."""
from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "resultats"
CUTOFF = Fraction(1, 100)


@dataclass(frozen=True, slots=True)
class Table:
    """Counts of all positions, dy, ee and their intersection, respectively."""
    n: int
    d: int
    k: int
    x: int

    def __post_init__(self):
        if self.n <= 0 or min(self.cells()) < 0:
            raise ValueError(f"inconsistent margins {self}")

    def cells(self):
        # e_y, e_dy, ee_y, ee_dy in the order deposited in study 132.
        return (self.n - self.d - self.k + self.x,
                self.d - self.x, self.k - self.x, self.x)

    def restore(self, dy=0, y=0):
        a, b, _, _ = self.cells()
        if not (0 <= dy <= b and 0 <= y <= a):
            raise ValueError("restorations exceed observed short forms")
        return Table(self.n, self.d, self.k + dy + y, self.x + dy)

    def score(self):
        return self.x - Fraction(self.d * self.k, self.n)

    def weight(self):
        return Fraction(self.d * (self.n - self.d), self.n)

    def one_gain(self):
        return Fraction(self.n - self.d, self.n)


def statistic(tables):
    return sum((t.score() for t in tables), Fraction())


def minimum_restorations(tables):
    """Minimum count to reach nonnegative S if every short dy may change."""
    score = statistic(tables)
    if score >= 0:
        return 0
    gains = sorted((t.one_gain() for t in tables for _ in range(t.d - t.x)),
                   reverse=True)
    for count, gain in enumerate(gains, 1):
        score += gain
        if score >= 0:
            return count
    raise AssertionError("restoring every short dy must give nonnegative S")


def worst(tables, eligible_dy):
    return [t.restore(dy=count) for t, count in zip(tables, eligible_dy, strict=True)]


@lru_cache(maxsize=4096)
def pmf(n, d, k):
    """Support origin and integer counts of placements of k double e's."""
    lo = max(0, d + k - n)
    weights = tuple(comb(d, j) * comb(n - d, k - j)
                    for j in range(lo, min(d, k) + 1))
    assert sum(weights) == comb(n, k)
    return lo, weights


@lru_cache(maxsize=1024)
def product(margins):
    """Integer convolution, splitting long products to avoid recursion limits."""
    if not margins:
        return 0, (1,)
    if len(margins) == 1:
        return pmf(*margins[0])
    middle = len(margins) // 2
    left, a = product(margins[:middle])
    right, b = product(margins[middle:])
    z = [0] * (len(a) + len(b) - 1)
    for i, v in enumerate(a):
        for j, u in enumerate(b):
            z[i + j] += v * u
    return left + right, tuple(z)


def lower_tail(tables):
    """Inclusive one-sided probability for the observed total under independence."""
    support = tuple(sorted((t.n, t.d, t.k) for t in tables))
    origin, weights = product(support)
    tick = sum(t.x for t in tables) - origin
    assert 0 <= tick < len(weights)
    return Fraction(sum(weights[:tick + 1]), sum(weights))


def passes(p):
    return p <= CUTOFF


def edge(words, breaks, i):
    """For a zero-based target i, inspect at most two subsequent boundaries.

    A break k follows field k in one-based IVTFF order. An unreadable
    following field is allowed to hide a boundary immediately before it.
    """
    if not 0 <= i < len(words) or not words[i]:
        raise ValueError("target must be a readable field")
    for rank in (1, 2):
        j = i + rank
        if j == len(words):
            return rank, "line"
        if j in breaks:
            return rank, "drawing"
        if not words[j]:
            return rank, "unknown"
    return 3, "farther"


def union_edge(a, b):
    """Admit a boundary in either edition, preferring explicit ties."""
    return min((a, b), key=lambda item: (item[0], item[1] == "unknown", item[1]))


def write_csv(name, rows, folder=OUT):
    folder.mkdir(exist_ok=True)
    with (folder / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_json(name, data, folder=OUT):
    folder.mkdir(exist_ok=True)
    (folder / name).write_text(json.dumps(data, ensure_ascii=False, indent=2,
                                          sort_keys=True, allow_nan=False) + "\n",
                               encoding="utf-8")

"""Reconstruct the exact discrete GenB law. No ZL readings used for predictions."""
import hashlib
import itertools
import json
import re
import sys
from collections import Counter, defaultdict, deque
from functools import lru_cache
from math import prod
from pathlib import Path

HOME = Path(__file__).resolve().parent
OUT = HOME / 'resultats'
sys.path.insert(0, str(HOME.parent / '2026-12-15-racines-et-table'))
from data132 import iv, LG, slot, pages, text

for name, oid in {
        'scripts/relaxed_parser.py': '533cba512b06ce19b7157e218e653524d559307a',
        'analysis/relaxed_parser_findings.md': 'f4d732186493e612a1ecc9d2799e72f0a2246500',
        'scripts/row_clustering.py': 'a35baeedcdc044b011386470d92f78ad2278560e',
        'paper/voynich_lossy_generator.tex': 'fb9fb13ecae4f93a4e145289a5a5259c6fe40d66'
}.items():
    data = (LG / name).read_bytes()
    assert hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest() == oid, name

import relaxed_parser as source
assert Path(source.__file__).resolve().parent == (LG / 'scripts').resolve()
strict = slot.WORD_PATTERN.fullmatch
extended = source.build_relaxed_parsers()['suffix_extension']
tail = re.compile(extended.pattern.split('(?P<ext>')[1].rsplit(')$', 1)[0]).fullmatch


def factors():
    rows = Counter(tuple(m[i] or '' for i in (1, 2, 3, 5))
                   for ws in pages('IT').values() for w in ws if (m := strict(w)))
    assert (len(rows), rows.total()) == (879, 29973)
    vals = json.loads((LG / 'analysis/slot4_decomposition.json').read_text())
    sub = [{k.replace('(empty)', ''): n for k, n in vals['sub4' + j].items()} for j in 'abc']
    assert [len(p) for p in sub] == [4, 5, 3]
    assert all(sum(p.values()) == 29420 for p in sub)
    return [rows, *sub]


def form(row, x, y, z):
    a, b, c, d = row
    return a + b + c + x + y + z + d or 'd'


def law():
    weights = Counter()
    paths = defaultdict(Counter)
    distributions = factors()
    for (row, n), (x, i), (y, j), (z, k) in itertools.product(*(p.items() for p in distributions)):
        w = form(row, x, y, z)
        weights[w] += n * i * j * k
        paths[w][row] += 1
    assert sum(p.total() for p in paths.values()) == 52740
    assert len(weights) == 51068 and weights.total() == prod(sum(p.values()) for p in distributions)
    return weights, paths


def cuts(w, weights):
    return [j for j in range(1, len(w)) if w[:j] in weights and w[j:] in weights]


def surface(w):
    return [j for j in range(1, len(w)) if strict(w[:j]) and tail(w[j:])]


def predict(w, weights):
    valid = cuts(w, weights)
    values = {j: weights[w[:j]] * weights[w[j:]] for j in valid}
    best = [j for j in valid if values[j] == max(values.values())]
    mode = best[0] if len(best) == 1 else 0
    center = min(valid, key=lambda j: (abs(2 * j - len(w)), j), default=0)
    m = extended.fullmatch(w)
    greedy = m.start('ext') if m else 0
    if not 0 < greedy < len(w):
        greedy = 0
    return valid, mode, center, greedy


def minimum(w, support):
    """Return minimum length, number of optimal boundary sets and one short witness."""
    n = len(w)
    d = [(n + 1, 0, ())] * (n + 1)
    d[0] = (0, 1, ())
    for i in range(1, n + 1):
        for j in range(i):
            old, count, seq = d[j]
            if not count or w[j:i] not in support:
                continue
            if old + 1 < d[i][0]:
                d[i] = (old + 1, count, seq + (w[j:i],))
            elif old + 1 == d[i][0]:
                d[i] = (old + 1, count + d[i][1], d[i][2])
    return d[n] if d[n][1] else (-1, 0, ())


def trie(support):
    root = {}
    for w in support:
        p = root
        for c in w:
            p = p.setdefault(c, {})
        p[None] = True
    return root


def breadth(w, root):
    distance = {0: 0}
    counts = Counter({0: 1})
    q = deque([0])
    while q:
        i = q.popleft()
        p = root
        for j in range(i + 1, len(w) + 1):
            p = p.get(w[j - 1])
            if not p:
                break
            if None not in p:
                continue
            if j not in distance:
                distance[j] = distance[i] + 1
                q.append(j)
            if distance[j] == distance[i] + 1:
                counts[j] += counts[i]
    return distance.get(len(w), -1), counts[len(w)]


def verify_small():
    cases = 0
    vocab = ['a', 'b', 'aa', 'ab', 'ba', 'bb']
    for mask in range(2 ** len(vocab)):
        book = {w for j, w in enumerate(vocab) if mask & (1 << j)}
        t = trie(book)
        for n in range(1, 7):
            for chars in itertools.product('ab', repeat=n):
                w = ''.join(chars)
                good = Counter()
                mids = []
                for flags in itertools.product([0, 1], repeat=n - 1):
                    limits = [0] + [j for j, b in enumerate(flags, 1) if b] + [n]
                    if all(w[i:j] in book for i, j in zip(limits, limits[1:])):
                        good[len(limits) - 1] += 1
                        if len(limits) == 3:
                            mids.append(limits[1])
                d = min(good, default=-1)
                assert (d, good[d]) == minimum(w, book)[:2] == breadth(w, t)
                assert cuts(w, book) == sorted(mids)
                cases += 1
    return cases

"""Read-only check using reverse walks, an explicit word list and a second exact law."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import product
from math import comb, isclose
from pathlib import Path
import csv
import json
import sys

BASE = Path(__file__).resolve().parent
OUT = BASE / 'resultats'
sys.path.insert(0, str(BASE.parent / '2026-12-12-initiales-masquees' / 'src'))
import corpus as iv

WORDS = {a + b + c + d: (a, b, c + '_' + d)
         for a, b, c, d in product(('o', 'qo'), ('k', 't'), ('e', 'ee'), ('y', 'dy'))}
CELL = ('e_y', 'e_dy', 'ee_y', 'ee_dy')
FIELDS = ('edition', 'page', 'lang', 'sheet', 'start', 'tall')


def read(name):
    with (OUT / name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def check_values(actual, **expected):
    for key, v in expected.items():
        assert isclose(float(actual[key]), float(v), abs_tol=1e-14, rel_tol=1e-10), (key, v, actual)


def scan(tr):
    corpus = iv.read_pin(BASE.parents[1] / 'voynich_phase14' / 'data' / iv.FNS[tr])
    entries = {}
    for raw in corpus.decode('latin1').splitlines():
        opening = iv.PAGE.match(raw)
        if opening:
            meta = dict(iv.META.findall(opening[2]))
            page = opening[1]
            continue
        line = iv.LINE.match(raw)
        if not line or line[4] != 'P0' or meta.get('L') not in ('A', 'B'):
            continue
        assert page == line[1]
        seq, cuts = iv.split_fields(line[5], tr + '-char')
        for i in reversed(range(len(seq))):
            if i == len(seq) - 1:
                rank, cause = 1, 'line'
            elif i + 1 in cuts:
                rank, cause = 1, 'drawing'
            elif seq[i + 1] is None:
                rank, cause = 1, 'unknown'
            else:
                rank += 1
            if seq[i] not in WORDS:
                continue
            prefix, gallows, label = WORDS[seq[i]]
            key = (page, meta['L'], meta['Q'] + meta['B'], prefix, gallows, label)
            site = (rank, cause) if rank < 3 else (3, 'farther')
            entries[(page, line[2], i, len(seq), seq[i])] = (key, site)
    return entries


def verify_ranks():
    a, b = scan('IT'), scan('ZL')
    common = {}
    for pos in a.keys() & b.keys():
        assert a[pos][0] == b[pos][0]
        choices = [a[pos][1], b[pos][1]]
        common[pos] = (a[pos][0], min(choices, key=lambda x: (x[0], ['drawing', 'line', 'unknown', 'farther'].index(x[1]))))
    totals = defaultdict(Counter)
    sites = defaultdict(Counter)
    for source, positions in [('IT', a), ('ZL', b), ('same', common)]:
        for key, (rank, kind) in positions.values():
            group = (source,) + key[:-1]
            cell = key[-1]
            totals[group][cell] += 1
            if rank < 3:
                totals[group][f'rank{rank}_{cell}'] += 1
            sites[source, str(rank), kind][cell] += 1
    for row in read('strata.csv'):
        key = tuple(row[field] for field in FIELDS)
        tab = totals.pop(key)
        for c in set(row) - set(FIELDS):
            assert int(row[c]) == tab[c]
    for row in read('positions.csv'):
        tab = sites.pop((row['edition'], row['rank'], row['boundary']))
        assert tab.total() == int(row['n'])
        assert all(tab[c] == int(row[c]) for c in CELL)
    assert not totals and not sites


def tail(data):
    """Draw suffix positions among fixed e labels instead of drawing ee positions."""
    x = sum(row[3] for row in data)
    den = 1
    ways = {0: 1}
    for a, b, c, d in data:
        m = b + d
        den *= comb(a + b + c + d, m)
        next_ways = defaultdict(int)
        for i in range(max(0, m - a - b), min(m, c + d) + 1):
            nways = comb(c + d, i) * comb(a + b, m - i)
            for old, count in ways.items():
                if i + old <= x:
                    next_ways[old + i] += nways * count
        ways = next_ways
    return Q(sum(ways.values()), den)


def verify_bounds():
    exact = json.loads((OUT / 'exact.json').read_text())
    summaries = read('summary.csv')
    folds = read('sheets.csv')
    results = {}
    for report in summaries:
        ed, tag = report['edition'], report['model']
        active = ('observed', 'last', 'last_two').index(tag)
        strata = [r for r in read('strata.csv') if r['edition'] == ed]
        data, weights, contributions = [], [], defaultdict(Q)
        possible, eligible, useful = [], 0, 0
        for r in strata:
            a, b, c, d = [int(r[k]) for k in CELL]
            edit = sum(int(r[f'rank{j}_e_dy']) for j in range(1, active + 1))
            possible.extend([Q(a + c, a + b + c + d)] * b)
            eligible += edit
            if a + c:
                useful += edit
            b, d = b - edit, d + edit
            assert min(a, b, c, d) >= 0
            data.append((a, b, c, d))
            # Compute the direct difference of proportions rather than X - DK/N.
            weight = Q((a + c) * (b + d), a + b + c + d)
            weights.append(weight)
            contributions[r['sheet']] += weight * (Q(d, b + d) - Q(c, a + c)) if weight else 0
        score = sum(contributions.values())
        p = tail(data)
        recorded = exact[ed][tag]
        assert Q(recorded['score']) == score and Q(recorded['p_left']) == p
        assert sum(weights) == Q(recorded['denominator'])
        initial = Q(exact[ed]['observed']['score'])
        m = int(report['minimum_unrestricted'])
        possible.sort(reverse=True)
        assert 0 < m <= len(possible)
        assert sum(possible[:m - 1]) < -initial <= sum(possible[:m])
        assert eligible == int(report['eligible_short_dy'])
        assert useful == int(report['with_nonzero_gain'])
        assert score - initial == Q(recorded['gain'])
        assert min(Q(1), (score - initial) / -initial) == Q(recorded['closure'])
        check_values(report, max_score=score, p_max_left=p,
                     closure_percent=100 * Q(recorded['closure']),
                     effect_points=100 * score / sum(weights))
        omissions = {}
        for r in folds:
            if (r['edition'], r['model']) != (ed, tag):
                continue
            sheet = r['sheet']
            omissions[sheet] = sum(v for k, v in contributions.items() if k != sheet)
            check_values(r, score=contributions[sheet], omit_score=omissions[sheet])
        assert set(omissions) == set(contributions)
        check_values(report, omit_min=min(omissions.values()), omit_max=max(omissions.values()))
        ok = score < 0 and p <= Q(1, 100) and max(omissions.values()) < 0
        assert str(ok) == report['passed']
        results[ed, tag] = ok
    decisions = json.loads((OUT / 'decisions.json').read_text())
    assert len(results) == 9
    last = all(v for (_, tag), v in results.items() if tag == 'last')
    extended = all(v for (_, tag), v in results.items() if tag == 'last_two')
    assert decisions == {'last': last, 'last_two': extended if last else None}


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Verification requires assertions.')
    verify_ranks()
    verify_bounds()
    print('Verified reverse boundary counts, all strata, exact tails, bounds, omissions and decisions.')

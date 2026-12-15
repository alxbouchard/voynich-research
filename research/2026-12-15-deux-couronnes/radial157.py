"""Test the fixed, nearest-figure copy rule and enumerate its feasible cases."""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from math import lcm, prod
from pathlib import Path
from random import Random
import re

BASE = Path(__file__).resolve().parent
OUT = BASE / 'resultats'
R = BASE.parent
INPUT = R / '2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv'
LAYOUT = R / '2026-12-14-degres-et-astres/resultats/01-tables/blocks.csv'
SHA = {INPUT: '82c716f14e8c7d5775c5d941239eb7e6c8000c84925b8af647595f606efcaba9',
       LAYOUT: '5ce6968bbd889cea0ad643dc95cdf202a5d16e80c4b7d8ebb1a2e37cb37525e9'}
# Exterior and interior block of each comparison, including split signs.
BLOCKS = {'f70v2': (1, 2), 'f71r': (3, 4), 'f71v': (1, 2),
          'f72r1': (3, 4), 'f72r3': (2, 3), 'f72v3': (1, 2),
          'f72v2': (1, 2), 'f73r': (2, 3), 'f73v': (2, 3)}
OMIT = {'f70v1': 'uncertain attribution', 'f72r2': 'unlabelled figure',
        'f72v1': 'unset angular order'}
SHEET = {'70': 'J1', '71': 'K1', '72': 'K1', '73': 'L1'}
READINGS = ('ZL', 'IT', 'agree')
N = 500
SEED = 157001
MODES = ('independent', 'along', 'sector', 'across', 'jitter')
if not __debug__:
    raise RuntimeError('Enable assertions')


def save(name, data):
    OUT.mkdir(exist_ok=True)
    p = OUT / name
    if name.endswith('.csv'):
        with p.open('w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
            w.writeheader()
            w.writerows(data)
    else:
        p.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def read(path):
    assert sha256(path.read_bytes()).hexdigest() == SHA[path]
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def clean(text):
    word = re.sub(r'[.,{} ]', '', text)
    return word if re.fullmatch('[a-z]+', word) else ''


def minutes(hhmm):
    h, m = map(int, hhmm.split(':'))
    assert 0 <= h <= 12 and 0 <= m < 60
    return (60 * h + m) % 720


def distance(a, b):
    return min((a - b) % 720, (b - a) % 720)


def choices(angles, t, extra=0):
    delta = [distance(v, t) for v in angles]
    limit = min(delta) + extra
    return tuple(i for i, d in enumerate(delta) if d <= limit)


def load():
    align = {r['locus']: r for r in read(INPUT)}
    geo = read(LAYOUT)
    assert len(align) == 299 and len(geo) == 300
    panels = {p: ([], []) for p in BLOCKS}
    cover = []
    used = set()
    for b in geo:
        loc = b['locus']
        p = loc.split('.')[0]
        r = align.get(loc)
        assert r is not None or loc == 'f72r2.19+'
        if r:
            assert loc not in used
            used.add(loc)
        reason = OMIT.get(p, '')
        j = int(b['block'])
        if not reason and j not in BLOCKS[p]:
            reason = 'centre or non-target band'
        role = reason or ('outer' if j == BLOCKS[p][0] else 'inner')
        cover.append(dict(locus=loc, panel=p, block=j, rank=b['rank'],
                          clock=r['clock'] if r else '', role=role))
        if reason:
            continue
        item = dict(id=loc, clock=r['clock'], t=minutes(r['clock']),
                    ZL=clean(r['ZL']), IT=clean(r['IT']))
        item['agree'] = item['ZL'] if item['ZL'] == item['IT'] else ''
        panels[p][BLOCKS[p].index(j)].append(item)
    assert used == set(align)
    for a, b in panels.values():
        for band in (a, b):
            ts = [x['t'] for x in band]
            assert len(ts) == len(set(ts)) and sum(x > y for x, y in zip(ts, ts[1:]+ts[:1])) == 1
    return panels, cover


def near(x, y):
    """A whole-string Levenshtein distance no greater than one. Empty means unknown."""
    if not x or not y or abs(len(x) - len(y)) > 1:
        return False
    if len(x) == len(y):
        return sum(a != b for a, b in zip(x, y)) <= 1
    if len(x) > len(y):
        x, y = y, x
    i = next((i for i, a in enumerate(x) if a != y[i]), len(x))
    return x[i:] == y[i+1:]


def status(x, ys):
    if any(near(x, y) for y in ys):
        return 'fits'
    return 'unresolved' if not x or not all(ys) else 'impossible'


def shifts(outer, inner, arcs):
    # Counts at every cyclic shift, including shift zero. Ties count at most once.
    m = len(outer)
    hist = [0] * m
    for x, slots in zip(inner, arcs):
        if x:
            good = {j for j, y in enumerate(outer) if near(x, y)}
            for s in {(j-i) % m for j in good for i in slots}:
                hist[s] += 1
    return hist


def law(tables):
    scale = lcm(*map(len, tables.values()))
    counts = [1]
    obs, expected, residual = 0, 0.0, Counter()
    for page, vec in tables.items():
        obs += vec[0]
        expected += sum(vec) / len(vec)
        # Rational numerator for an exact positive-margin check.
        residual[page[1:3]] += (vec[0]*len(vec) - sum(vec)) * (scale // len(vec))
        assert scale % len(vec) == 0
        temp = [0] * (len(counts) + max(vec))
        for k, n in Counter(vec).items():
            for i, v in enumerate(counts):
                temp[i+k] += n*v
        counts = temp
    total = prod(map(len, tables.values()))
    assert sum(counts) == total
    tail = sum(counts[obs:])
    full = sum(residual.values())
    left = {f: (full-x)/scale for f, x in residual.items()}
    return dict(hits=obs, expectation=expected, tail=tail, total=total, p=tail/total,
                excess_without_folio=left, detected=100*tail <= total and min(left.values()) > 0,
                distribution=counts)


def check_examples():
    # An independent reference algorithm on a small exhaustive alphabet.
    def dist(x, y):
        row = list(range(len(y)+1))
        for i, a in enumerate(x, 1):
            prev, row = row, [i]
            for j, b in enumerate(y, 1):
                row.append(min(row[-1]+1, prev[j]+1, prev[j-1]+(a != b)))
        return row[-1]
    words = [''.join(t) for n in range(1, 5) for t in product('ab', repeat=n)]
    assert all(near(a, b) == (dist(a, b) <= 1) for a, b in product(words, repeat=2))
    assert choices([690, 30, 120], 0) == (0, 1)
    assert choices([690, 30, 120], 7) == (1,)
    assert choices([690, 30, 120], 7, 15) == (0, 1)
    assert clean('a.{ch},ol') == 'achol' and clean('a?') == clean('[x:y]') == ''
    a, b = ['abcd', 'efgh', 'ijka', 'lmno', 'pqrs', 'stuv'], ['abcz', 'efxgh', 'aaaa', 'bbbb', 'cccc', 'dddd']
    assert Counter(status(x, [y]) for x, y in zip(b, a)) == dict(fits=2, impossible=4)
    assert status('', ['abc']) == status('abcd', ['uvwx', '']) == 'unresolved'
    assert status('abcd', ['uvwx', 'acd']) == 'fits'
    v = shifts(a, b, [(i,) for i in range(6)])
    assert v == [2, 0, 0, 0, 0, 0]
    w = law({'f70v': v, 'f73r': v})
    assert w['tail'] == 1 and w['total'] == 36 and not w['detected']
    assert shifts(['abc', 'abb', 'hhh'], ['abc'], [(0, 1)]) == [1, 1, 1]
    return dict(small_string_pairs=len(words)**2, synthetic_known=2, synthetic_total=6,
                uncertain='credited', wrap_and_ties='verified', exact_small_tail='1/36')


def edit(s, rng):
    assert s
    operation = rng.randrange(3) if len(s) > 1 else rng.randrange(2)
    i = rng.randrange(len(s)+(operation == 1))
    if operation == 2:
        return s[:i] + s[i+1:]
    letter = rng.choice('abcdefghijklmnopqrstuvwxyz'.replace(s[i] if operation == 0 else '', ''))
    return s[:i]+letter+s[i+(operation == 0):]


def reassign(band, ed, rng, sector):
    words = [r[ed] for r in band]
    pools = defaultdict(list)
    for i, x in enumerate(band):
        if words[i]:
            pools[x['t']//180 if sector else 0].append(i)
    for inds in pools.values():
        choices_ = [words[i] for i in inds]
        rng.shuffle(choices_)
        for i, v in zip(inds, choices_):
            words[i] = v
    return words


def geometry(panels):
    return {p: {j: [choices([x['t'] for x in a], u['t']+j) for u in b]
                for j in (-15, 0, 15)} for p, (a,b) in panels.items()}


def measure(panels, angles, ed, mode, rng=None):
    tables, added = {}, 0
    for p, (a, b) in panels.items():
        if mode == 'observed':
            ys, xs = [u[ed] for u in a], [v[ed] for v in b]
        else:
            ys = reassign(a, ed, rng, mode == 'sector')
            xs = reassign(b, ed, rng, mode == 'sector')
            candidates = []
            if mode in ('across', 'jitter', 'along'):
                for i, x in enumerate(xs):
                    if not x:
                        continue
                    dt = rng.choice((-15, 15)) if mode == 'jitter' else 0
                    source = [xs[(i-1) % len(xs)]] if mode == 'along' else [ys[k] for k in angles[p][dt][i]]
                    if any(source):
                        candidates.append((i, rng.choice([w for w in source if w])))
                # Stochastic rounding per ring. Every eligible target has the same 1/3 probability.
                for i, y in rng.sample(candidates, (len(candidates) + rng.randrange(3)) // 3):
                    xs[i] = edit(y, rng)
                    assert near(xs[i], y) and xs[i] != y
                    added += 1
        tables[p] = shifts(ys, xs, angles[p][0])
    return law(tables), tables, added


def calibrate(panels, angles):
    tests = check_examples()
    rows, sums = [], []
    for h, ed in enumerate(('ZL', 'IT')):
        for j, mode in enumerate(MODES):
            rng = Random(SEED+100*h+j)
            n = 0
            for r in range(N):
                d, _, added = measure(panels, angles, ed, mode, rng)
                n += d['detected']
                rows.append(dict(edition=ed, control=mode, run=r, edits=added, hits=d['hits'],
                                 tail=d['tail'], total=d['total'], passed=int(d['detected'])))
            sums.append(dict(edition=ed, control=mode, detects=n, runs=N))
    ok = all(x['detects'] >= 400 if x['control'] == 'across' else x['detects'] <= 25
             for x in sums if x['control'] != 'jitter')
    results = dict(inputs={p.name: v for p,v in SHA.items()}, seed=SEED, tests=tests,
                   simulations=sums, allow_alignment=ok,
                   jitter_sensitive=any(x['detects'] < 400 for x in sums if x['control']=='jitter'))
    save('simulations.csv', rows)
    save('calibration.json', results)
    print(json.dumps(results))


def bound(panels, margin):
    rows = []
    for page, (a, b) in panels.items():
        for target in b:
            inds = choices([v['t'] for v in a], target['t'], margin)
            sources = [a[i] for i in inds]
            r = dict(panel=page, folio=page[1:3], sheet=SHEET[page[1:3]], target=target['id'],
                     target_time=target['clock'], margin=margin,
                     sources='|'.join(v['id'] for v in sources), times='|'.join(v['clock'] for v in sources),
                     min_minutes=min(distance(target['t'], v['t']) for v in sources))
            for ed in READINGS:
                ys = [v[ed] for v in sources]
                r[ed+'_target'] = target[ed]
                r[ed+'_sources'] = '|'.join(ys)
                r[ed+'_complete'] = int(bool(target[ed] and all(ys)))
                r[ed] = status(target[ed], ys)
            r['union'] = ('fits' if 'fits' in (r['ZL'], r['IT']) else
                          'unresolved' if 'unresolved' in (r['ZL'], r['IT']) else 'impossible')
            r['union_complete'] = r['ZL_complete'] * r['IT_complete']
            rows.append(r)
    return rows


def overview(rows, ed):
    counts = Counter(r[ed] for r in rows)
    complete = [r for r in rows if r[ed+'_complete']]
    return dict(n=len(rows), fits=counts['fits'], unresolved=counts['unresolved'],
                upper=len(rows)-counts['impossible'], impossible=counts['impossible'],
                complete=len(complete), complete_fits=sum(r[ed]=='fits' for r in complete))


def observed(panels, angles, cover):
    tests = check_examples()
    ref = json.loads((OUT/'calibration.json').read_text())
    assert ref['tests'] == tests and ref['seed'] == SEED and ref['inputs'] == {p.name:s for p,s in SHA.items()}
    allow = all(v['detects'] >= 400 if v['control']=='across' else v['detects'] <= 25
                for v in ref['simulations'] if v['control']!='jitter')
    assert len(ref['simulations']) == 10 and allow == ref['allow_alignment']
    rows, overview_all, alignments, shifts_all = [], {}, {}, []
    for m in (0, 15):
        b = bound(panels, m)
        rows += b
        overview_all[m] = {ed:overview(b, ed) for ed in (*READINGS, 'union')}
    save('coverage.csv', cover)
    save('bounds.csv', rows)
    if allow:
        for ed in ('ZL', 'IT'):
            res, tbl, _ = measure(panels, angles, ed, 'observed')
            alignments[ed] = res
            shifts_all.extend(dict(edition=ed, panel=p, shift=i, hits=v)
                              for p, vs in tbl.items() for i,v in enumerate(vs))
        save('shifts.csv', shifts_all)
    out = dict(bounds=overview_all, alignment=alignments, gate=allow)
    save('summary.json', out)
    print(json.dumps(overview_all))
    for e, item in alignments.items():
        print(e, {k:v for k,v in item.items() if k!='distribution'})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('examples','calibrate','compare'))
    args = parser.parse_args()
    panels, coverage = load()
    geo = geometry(panels)
    if args.action == 'examples':
        print(check_examples())
    elif args.action == 'calibrate':
        calibrate(panels, geo)
    else:
        observed(panels, geo, coverage)

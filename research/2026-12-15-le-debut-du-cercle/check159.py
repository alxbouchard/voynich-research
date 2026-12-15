"""Cross-check the main test from raw inputs with integer odds and a separate parser."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import pairwise, product
from math import log2, prod
from pathlib import Path
from string import ascii_lowercase
import argparse
import csv
import json
import re

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / 'voynich_20261028/data'
SPLIT = HERE.parent / '2026-12-12-initiales-masquees/resultats/01-inventaire/split.json'
FILES = {'ZL': 'ZL3b-n.txt', 'IT': 'IT2a-n.txt'}


def source(ed, split):
    records = {}
    for number, line in enumerate((DATA / FILES[ed]).read_text(encoding='utf-8-sig').splitlines(), 1):
        if not line.startswith('<'):
            continue
        tag, text = line[1:].split('>', 1)
        if ',' not in tag:
            props = dict(re.findall(r'\$(\w)=([^\s>])', text))
            support, hand = props['Q']+props['B'], props.get('H', '-')
            continue
        name, kind = tag.split(',')
        if kind[-2:] not in {'P0', 'P1', 'Pb', 'Cc'}:
            continue
        clean = re.sub(r'<([^>]+)>', lambda m: ' | ' if m[1] in ('-', '~') else '', text)
        clean = clean.translate(str.maketrans({'.': ' ', ',': ' ' if split else '', '{': '', '}': ''}))
        assert name not in records
        records[name] = (support, hand, kind[-2:], number, clean.split())
    return records


def cycle(xs):
    return zip(xs, xs[1:]+xs[:1])


def valid(x):
    return x.isascii() and x.isalpha() and x.islower()


def inputs():
    fitted = set(json.loads(SPLIT.read_text())['fit'])
    data = {e: source(e, False) for e in FILES}
    choices = set.intersection(*(
        {k for k, (sheet, hand, kind, _, xs) in rows.items()
         if kind == 'Cc' and hand == '4' and k.split('.')[0] != 'f71r'
         and k not in {'f70r1.1', 'fRos.36', 'fRos.113', 'fRos.114'}
         and len(xs)-xs.count('|') >= 18} for rows in data.values()))
    for ed in FILES:
        for cut in (False, True):
            rows = source(ed, True) if cut else data[ed]
            frequencies = Counter({a+b: 1 for a,b in product(ascii_lowercase, repeat=2)})
            observed, lines = set(), 0
            for sheet, _, kind, _, xs in rows.values():
                if kind != 'P0' or sheet[0] in 'HIJKLN' or sheet not in fitted:
                    continue
                observed.add(sheet)
                lines += 1
                for x,y in pairwise(xs):
                    if valid(x) and valid(y):
                        frequencies[x[-1]+y[0]] += 2
            subset = {key: row for key, row in rows.items() if key in choices}
            assert observed.isdisjoint(row[0] for row in subset.values())
            yield ed+('_split' if cut else '_joined'), subset, frequencies, sorted(observed), lines


def table(frequencies):
    left, right = Counter(), Counter()
    for (a,b), n in frequencies.items():
        left[a] += n
        right[b] += n
    return {p: Fraction(n, left[p[0]]*right[p[-1]]) for p,n in frequencies.items()}


def factor(weights, a, b):
    if not (valid(a) and valid(b)):
        return Fraction(1)
    return weights[a[-1]+b[0]] / weights[b[-1]+a[0]]


def bits(x):
    return log2(x.numerator)-log2(x.denominator)


def match(value, field, tol=5.01e-9):
    assert abs(value-float(field)) <= tol, (value, field)


def compare(odds):
    assert odds == 1 or abs(bits(odds)) > 1e-9
    return (odds > 1) - (odds < 1)


def run(where):
    with (where/'rings159.csv').open() as fp:
        reports = {(x['variant'],x['locus']): x for x in csv.DictReader(fp)}
    with (where/'edges159.csv').open() as fp:
        edges = {(x['variant'],x['locus'],int(x['slot'])): x for x in csv.DictReader(fp)}
    controls = json.loads((where/'control159.json').read_text())
    summary = json.loads((where/'ring159.json').read_text())
    passed, resisted, wrong, total = {}, [], [], 0
    for var, rows, freq, fit, num in inputs():
        check = controls[var]['inputs']
        assert (num, fit, (sum(freq.values())-676)//2) == (
            check['training_lines'], check['fit'], check['training_edges'])
        w = table(freq)
        robust, opposite, correct = set(), set(), set()
        all_signs = Counter()
        count_edges = count_complete = count_cuts = 0
        by_sheet = defaultdict(lambda: Fraction(1))
        for k,(sheet, hand, kind, line, xs) in rows.items():
            row = reports.pop((var,k))
            assert row['sheet']==sheet and row['line']==str(line)
            assert int(row['fields'])==len(xs)-xs.count('|')
            assert int(row['missing'])==sum(not valid(x) for x in xs)
            factors, plain, qfree = [], Fraction(1), Fraction(1)
            for j,(a,b) in enumerate(cycle(xs),1):
                edge = edges.pop((var,k,j))
                z = factor(w,a,b)
                factors.append(z)
                good = valid(a) and valid(b)
                if good:
                    ab, ba = a[-1]+b[0], b[-1]+a[0]
                    plain *= Fraction(freq[ab],freq[ba])
                    count_edges += 1
                else:
                    ab = ba = ''
                assert (ab, ba, str(int(good)))==(edge['end_begin'], edge['reverse'],edge['valid'])
                assert int(edge['closing'])==(j==len(xs)) and int(edge['next_slot'])==1+j%len(xs)
                match(bits(z),edge['delta'],5.01e-10)
                if a[0]!='q' and b[0]!='q':
                    qfree *= z
            assert int(row['valid_edges'])==sum(valid(a) and valid(b) for a,b in cycle(xs))
            odds = prod(factors)
            by_sheet[sheet] *= odds
            if all(map(valid,xs)):
                assert plain==odds
                count_complete += 1
            for j in range(len(xs)):
                other = xs[j:]+xs[:j]
                assert prod(factor(w,x,y) for x,y in cycle(other)) == odds
                count_cuts += 1
            assert prod(factor(w,x,y) for x,y in cycle(xs[::-1])) * odds == 1
            lo, hi = odds / max(factors), odds / min(factors)
            sign = compare(odds)
            for prefix, ratio in [('',odds), ('no_q_',qfree), ('open_',prod(factors[:-1]))]:
                match(bits(ratio), row[(prefix or 'score_')+'bits'])
                assert int(row[prefix+'verdict']) == compare(ratio)
            match(bits(lo),row['min_bits'])
            match(bits(hi),row['max_bits'])
            all_signs[sign] += 1
            if sign>0:
                correct.add(k)
                if compare(lo)>0:
                    robust.add(k)
            if sign<0 and compare(hi)<0:
                opposite.add(k)
        report = summary['variants'][var]
        assert report['wins']==all_signs[1] and report['ties']==all_signs[0]
        for sheet, value in by_sheet.items():
            match(bits(value),report['sheets'][sheet]['bits'])
        assert min(by_sheet.values())>1
        passed[var] = dict(rows=len(rows),scored_links=count_edges, rotations=count_cuts,
                           no_missing_slots=count_complete, robust_forward=len(robust),
                           fragile_forward=sorted(correct-robust), robust_reverse=sorted(opposite))
        resisted.append(robust)
        wrong.append(opposite)
        total += len(rows)
    assert not reports and not edges and summary['status']=='favour'
    return dict(checked=total, variants=passed, always_robust=sorted(set.intersection(*resisted)),
                always_robust_reverse=sorted(set.intersection(*wrong)))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, default=HERE/'resultats')
    directory = p.parse_args().out
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    result = run(directory)
    print(result['checked'], len(result['always_robust']),result['always_robust_reverse'])
    (directory/'audit159.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')

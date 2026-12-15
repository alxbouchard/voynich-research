#!/usr/bin/env python3
"""Independent arithmetic audit of archived rows. No model fit, scans or external inputs."""
from collections import Counter, defaultdict
from csv import DictReader
from math import fsum, log
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'research'


def load(study, file):
    with (ROOT / ('2026-12-15-' + study) / 'resultats' / (file + '.csv')).open(
            encoding='utf-8', newline='') as stream:
        return list(DictReader(stream))


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def close(actual, reference, digits=9):
    check(abs(actual - float(reference)) <= 0.501 * 10**-digits,
          (actual, reference, digits))


def order():
    def data(name):
        return load('ordre-des-mots', name)

    assignments = [x for x in data('held_letters') if x['mode'] == 'equal']
    books = [x for x in data('held_books') if x['mode'] == 'equal']
    counts = Counter(x['work'] for x in assignments)
    correct = Counter(x['work'] for x in assignments if x['value'] == x['prediction'])
    check(len({(x['work'], x['sign']) for x in assignments}) == len(assignments), 'key duplicates')
    check(len(books) == len(counts) == len({b['work'] for b in books}) == 7, 'books')
    for b in books:
        name = b['work']
        check((counts[name], correct[name]) == (int(b['signs']), int(b['right'])), name)
    check((sum(correct.values()), len(assignments)) == (235, 238), 'artificial keys')
    pairs = data('pairs')
    selected, = [r for r in data('manuscript') if r['condition'] == 'proposed']
    positions, directions, lexical = set(), Counter(), Counter()
    for r in pairs:
        index = int(r['index'])
        check(not positions.intersection({index, index + 1}), index)
        positions.update([index, index + 1])
        a, b = int(r['exact_association']), int(r['letter_rule'])
        check({a, b} <= {-1, 0, 1}, index)
        choice = a or b
        check(choice == int(r['direction']), index)
        directions[choice] += 1
        lexical[a] += 1
    n = len(pairs)
    serial = n - lexical[0]
    rate = (directions[1] + directions[0] / 2) / n
    tally = (n, directions[1], directions[-1], directions[0], serial, lexical[1])
    check(tally == (1064, 554, 504, 6, 110, 70), tally)
    check(tally == tuple(int(selected[k]) for k in
                         ('pairs', 'forward', 'reverse', 'tied', 'serial', 'serial_right')), selected)
    close(rate, selected['order'], 8)
    novel = int(selected['found']) / int(selected['unfamiliar'])
    close(novel, selected['rate'], 8)
    checks = (novel >= .75, max(rate, 1 - rate) >= .55, serial / n >= .12)
    check(not any(checks) and selected['accepted'] == '0', checks)
    print(f"127  equal keys {sum(correct.values())}/{len(assignments)} in {len(books)} books")
    print(f"     order {directions[1]} forward, {directions[-1]} reverse, {directions[0]} ties")
    print(f"     order {rate:.6%}, lexical decision {serial/n:.6%}, "
          f"novel coverage from summary {novel:.6%}")


def center(values, groups):
    bucket = defaultdict(list)
    for value, group in zip(values, groups):
        bucket[group].append(value)
    means = {key: fsum(v) / len(v) for key, v in bucket.items()}
    return [value - means[group] for value, group in zip(values, groups)]


def height():
    def data(name):
        return load('blanc-au-dessus', name)

    def side(dx):
        return int(dx >= 60) - int(dx <= -60)

    rows, lines = data('observations'), data('lines')
    loc = [r['loc'] for r in rows]
    byloc = {r['loc']: r for r in lines}
    check(len(lines) == len(byloc) == 186 and len(set(loc)) == 184, 'lines')
    check(len(rows) == len({r['word_id'] for r in rows}) == 949, 'sites')
    ends = defaultdict(list)
    for r in lines:  # includes the two lines with no eligible sign
        ends[r['page']].append(int(r['end']))
    weights, heights, choices = [], [], []
    for r in rows:
        line = byloc[r['loc']]
        check(all(r[k] == line[k] for k in ('page', 'sheet')), r['word_id'])
        x = float(r['x'])
        dx = x - int(line['end'])
        check(dx == float(r['dx']) and side(dx) == int(r['side']), r['word_id'])
        candidates = ends[r['page']]
        expected = sum(side(x - y) for y in candidates) / len(candidates)
        close(expected, r['expected'])
        weights.append(side(dx) - expected)
        close(weights[-1], r['weight'])
        h = int(r['y1']) - int(r['y0'])
        check(h == int(r['height']) and r['glyph'] in {'p', 'f', 'k', 't'}, r['word_id'])
        heights.append(log(h))
        choices.append(int(r['glyph'] in {'p', 'f'}))
    adjusted = center(heights, [(r['page'], r['glyph']) for r in rows])
    for name, residual in [('height', center(adjusted, loc)), ('choice', center(choices, loc))]:
        totals = {unit: defaultdict(list) for unit in ('page', 'sheet')}
        for r, weight, y in zip(rows, weights, residual):
            close(y, r[name + '_residual'])
            for unit in totals:
                totals[unit][r[unit]].append(weight * y)
        pages = [x for x in data('sensitivity_pages') if x['test'] == name and x['series'] == 'all']
        sheets = [x for x in data('sheets') if x['test'] == name]
        for unit, ref, key, n in [('page', pages, 'value', 21), ('sheet', sheets, 'contribution', 6)]:
            check(len(ref) == len(totals[unit]) == len({x[unit] for x in ref}) == n, unit)
            for x in ref:
                group = totals[unit][x[unit]]
                check(len(group) == int(x['n']), x)
                close(fsum(group), x[key])
        nonpositive = sorted(k for k, v in totals['page'].items() if fsum(v) <= 1e-9)
        check(nonpositive == ['f104r'] if name == 'height' else len(nonpositive) == 7, nonpositive)
        check(all(fsum(v) > 1e-9 for v in totals['sheet'].values()), name)
        score = fsum(fsum(v) for v in totals['sheet'].values())
        print(f"146  {name} on {len(rows)} sites, {len(set(loc))} lines, "
              f"{len(pages)-len(nonpositive)}/{len(pages)} positive pages, "
              f"{len(sheets)}/{len(sheets)} positive sheets, sum {score:.9f}")
        print("     nonpositive", ', '.join(nonpositive))


if __name__ == '__main__':
    order()
    height()

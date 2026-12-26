"""R18. Read the tables, gate any transfer. Standard library, Python >= 3.9."""
import csv
import io
import itertools
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SIGNS = 'Ar Ta Ge Ca Le Vi Li Sc Sg Pi'.split()
BOOKS = 'ABWS'
CLASSES = 'LTFV'


def read_csv(name):
    with (ROOT / name).open(encoding='utf-8', newline='') as src:
        return list(csv.DictReader(src))


def render(rows):
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def expand(line):
    sequence = ''
    for cell in line['series'].split():
        check(re.fullmatch(r'[LTFV][1-9][0-9]?', cell), cell)
        n = int(cell[1:]) - (len(sequence) if line['notation'] == 'end' else 0)
        check(n > 0, line)
        sequence += cell[0] * n
    check(len(sequence) == 30, line)
    pits = [int(x) for x in line['pits'].split()]
    check(sorted(set(pits)) == pits and 0 < min(pits) <= max(pits) <= 30, line)
    return sequence, set(pits)


def tables():
    rows = read_csv('tables.csv')
    keys = [(x['book'], x['sign']) for x in rows]
    check(keys == list(itertools.product(BOOKS, SIGNS)), keys)
    for r in rows:
        check(r['notation'] == ('end' if r['book'] == 'W' else 'run'), r)
    return {k: expand(x) for k, x in zip(keys, rows)}


def counts(t, source, feature):
    classes, pits = t[source]
    if feature == 'P':
        return len(pits)
    return sum(x in feature for x in classes)


def passes(distances):
    return max(distances) <= 3 and sum(distances) <= 10


def alternatives():
    for backwards in (False, True):
        order = SIGNS[::-1] if backwards else SIGNS
        for n in range(len(SIGNS)):
            yield ('R' if backwards else 'F') + str(n), order[n:] + order[:n]


def evaluate(t, book):
    result = []
    for pairing, order in alternatives():
        ds = [[abs(counts(t, ('A', s), f) - counts(t, (book, q), f))
               for s, q in zip(SIGNS, order)] for f in ('L', 'P')]
        light, pit = ds
        result.append(dict(book=book, arrangement=pairing, L=sum(light),
                           max_L=max(light), P=sum(pit), max_P=max(pit),
                           both=sum(light + pit), within_L=int(passes(light)),
                           within_P=int(passes(pit)),
                           within_both=int(passes(light) and passes(pit))))
    return result


def gate(t, verbose=False):
    out = []
    for book in BOOKS[1:]:
        res = evaluate(t, book)
        pos, neg = res[0], res[1:]
        check(len(neg) == 19 and pos['arrangement'] == 'F0', book)
        check(pos['within_both'], ('positive control failed', pos))
        for test in ('L', 'both'):
            check(pos[test] < min(x[test] for x in neg), ('tie or loss', book, test))
            check(not any(x['within_' + test] for x in neg), ('negative passed', book, test))
        if verbose:
            print(book, 'counts L, P', pos['L'], pos['P'], 'next best L, both',
                  min(x['L'] for x in neg), min(x['both'] for x in neg),
                  'other P fits', sum(x['within_P'] for x in neg))
        out.extend(res)
    return out


def aligned(t):
    res = []
    for b, s in t:
        x, p = t['A', s]
        y, q = t[b, s]
        res.append(dict(book=b, sign=s, classes=y, light=y.count('L'), pits=len(q),
                        light_moved=sum((u == 'L') != (v == 'L') for u, v in zip(x, y)),
                        quality_changed=sum(u != v for u, v in zip(x, y)), pit_moved=len(p ^ q)))
    return res


if __name__ == '__main__':
    gate(tables(), verbose=True)

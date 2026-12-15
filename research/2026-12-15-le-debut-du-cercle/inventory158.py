"""Match visual annotations and inventory the evidence without reading circular text."""
from collections import Counter
from math import hypot
from pathlib import Path
from hashlib import sha256
import argparse
from corpus import HERE, INVENTORY, RESULT, check_inputs, csv_rows, save_csv, save_json

SCANS = [1006187, *range(1006194, 1006208), 1006229, 1006230, 1006231]
# H, I, J, K, L, N denote the foldouts/quires of the IVTFF headers.
BLOCKS = ['H1'] + ['I1'] * 4 + ['J1'] * 4 + ['K1'] * 4 + ['L1'] * 2 + ['N1'] * 3
SHEETS = dict(zip(map(str, SCANS), BLOCKS))
assert len(SHEETS) == len(SCANS) == len(BLOCKS)
PANEL = {'unique': 'L1'}


def key(row):
    return row['id'], PANEL.get(row['panel'], row['panel']), row['ring']


def marks(label, info):
    rows = csv_rows(HERE / 'releves' / (label + '.csv'))
    strong = []
    for i, row in enumerate(rows, 2):
        assert row['id'] in info and row['id'] not in {'1006202','1006195','1006230'}
        assert row['confidence'] in ('high', 'low')
        assert row['kind'] in ('box', 'line', 'other', 'none', 'gap', 'unseen')
        if row['x'] or row['y']:
            assert 0 <= int(row['x']) < int(info[row['id']]['width'])
            assert 0 <= int(row['y']) < int(info[row['id']]['height'])
        if row['confidence'] == 'high' and row['kind'] in ('box', 'line', 'other'):
            strong.append({**row, 'row': i})
    return strong, dict(rows=len(rows), high=len(strong),
                        bands=len({key(r) for r in rows}),
                        high_bands=len({key(r) for r in strong}))


def inventory(output, images=None):
    check_inputs()
    info = {r['oid']: r for r in csv_rows(INVENTORY) if r['oid'] in SHEETS}
    assert set(info) == set(SHEETS)
    items = []
    for oid, r in info.items():
        if images is not None:
            raw = (images / (oid + '.jpg')).read_bytes()
            if sha256(raw).hexdigest() != r['sha256']:
                raise ValueError('Different scan: ' + oid)
        kind = {'1006202': 'pilot excluded', '1006195': 'prose controls only',
                '1006230': 'reviewed, no full ring reported'}.get(oid, 'visual inventory')
        items.append(dict(id=oid, page=r['page'], sheet=SHEETS[oid], role=kind,
                          width=r['width'], height=r['height'], sha256=r['sha256'], url=r['url']))
    a, sa = marks('A', info)
    b, sb = marks('B', info)
    counts = [Counter(key(x) for x in s) for s in (a, b)]
    matches = []
    for x in a:
        for y in b:
            if key(x) != key(y):
                continue
            dist = hypot(int(x['x']) - int(y['x']), int(x['y']) - int(y['y']))
            if dist > 40:
                continue
            oid, panel, ring = key(x)
            cx = (int(x['x']) + int(y['x'])) // 2
            cy = (int(x['y']) + int(y['y'])) // 2
            w, h = int(info[oid]['width']), int(info[oid]['height'])
            clip = f'{min(w-340,max(0,cx-170))},{min(h-270,max(0,cy-135))},340,270'
            url = info[oid]['url'].replace('/full/full/', '/' + clip + '/full/')
            single = int(all(c[key(x)] == 1 for c in counts))
            matches.append(dict(id=oid, sheet=SHEETS[oid], panel=panel, ring=ring,
                                row_A=x['row'], row_B=y['row'], type_A=x['kind'],
                                type_B=y['kind'], x=cx, y=cy, distance_px=round(dist, 2),
                                unique_in_both=single, crop=url))
    assert len({m['row_A'] for m in matches}) == len({m['row_B'] for m in matches}) == len(matches)
    summary = dict(A=sa, B=sb, matched_marks=len(matches),
                   matched_distinct_bands=len({key(m) for m in matches}),
                   unique_in_both=sum(m['unique_in_both'] for m in matches),
                   kind_agrees=sum(m['type_A']==m['type_B'] for m in matches),
                   by_sheet=Counter(m['sheet'] for m in matches))
    save_csv(output / 'scans.csv', items)
    save_csv(output / 'marks.csv', matches)
    save_json(output / 'inventory.json', summary)
    return summary


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, default=RESULT)
    p.add_argument('--images', type=Path)
    args = p.parse_args()
    print(inventory(args.out, args.images))

"""Post-result numerical audit, comparing direct boolean indexing to the frozen engine.
Uses the same reference anchors and foreground, so this does not validate segmentation.
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from sites import Corpus, Page, HERE, RADIUS as R
from geometry import frame, upper, dilate


def exact(mask, f, body):
    y, x = np.nonzero(mask)
    obs = f.foreground & ~dilate(f.assigned, 2)
    strong = f.strict & ~dilate(f.assigned, 1)
    mids = []
    strict = []
    raw = []
    wide = np.zeros_like(obs)
    central = np.zeros_like(obs)
    for v in range(-9, 10):
        for u in range(-6, 7):
            yy, xx = y + v, x + u
            assert yy.min() >= 0 and yy.max() < len(obs)
            assert xx.min() >= 0 and xx.max() < len(obs[0])
            wide[yy, xx] = True
            if abs(v) <= 6 and abs(u) <= 4:
                central[yy, xx] = True
                mids.append(int(obs[yy, xx].sum()))
                strict.append(int(strong[yy, xx].sum()))
                raw.append(int(f.strict[yy, xx].sum()))
    assert len(mids) == 117
    cap = central.copy()
    cap[R - round(1.65 * body) + 1:] = False
    return {
        'n': len(y), 'nominal': mids[58], 'worst': max(mids), 'best': min(mids),
        'strict': max(strict), 'raw': max(raw), 'raw0': raw[58],
        'sweep': int(obs[central].sum()), 'sweep_n': int(central.sum()),
        'sweep_strict': int(strong[central].sum()), 'wide': int(obs[wide].sum()),
        'raw_n': int(cap.sum()), 'raw_head': int(f.strict[cap].sum())
    }


def main(src, scans):
    if not __debug__:
        raise RuntimeError("Assertions required")
    c = Corpus(src, scans, 'test')
    with (HERE / 'results/test_placements.csv').open(encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    seen = set()
    for pg in sorted(c.groups):
        p = Page(c, pg)
        for row in rows:
            key = row['wid']
            if key.split('.')[0] != pg:
                continue
            donor = row['donor']
            assert donor in p.choices(key)
            assert (key, donor) not in seen
            seen.add((key, donor))
            h = p.base[key][2]
            values = exact(upper(p, donor, h), frame(p, key), h)
            for var, count in values.items():
                if count != int(row[var]):
                    raise ValueError((key, donor, var, count, row[var]))
    assert len(seen) == len(rows) == 267
    print(f'OK. {len(rows)} placements, {len(rows)*117} central and {len(rows)*247} '
          'expanded offsets including central. All 13 fields match direct sums.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--map', type=Path, required=True)
    cli.add_argument('--scans', type=Path, required=True)
    args = cli.parse_args()
    main(args.map, args.scans)

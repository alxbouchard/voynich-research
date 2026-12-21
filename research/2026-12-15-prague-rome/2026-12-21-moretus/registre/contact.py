"""Exploratory shape check of MS 408A, marks 1 and 2. No image files written."""
import argparse
import csv
from math import cos, sin, pi
from pathlib import Path

import cv2
import numpy as np

from folds import data, flip, photo

cv2.setNumThreads(1)


def disk(r):
    span = np.arange(-r, r + .125, .25)
    x, y = np.meshgrid(span, span)
    return np.column_stack((x.ravel(), y.ravel()))[(x*x + y*y).ravel() <= r*r]


def sample(img, coords):
    return cv2.remap(img, coords.astype(np.float32), None, cv2.INTER_LINEAR).astype(np.float64)


def standard(a):
    a -= a.mean(axis=1, keepdims=True)
    norm = np.sqrt((a*a).sum(axis=1, keepdims=True))
    return np.divide(a, norm, out=np.full_like(a, np.nan), where=norm > 1e-7)


def score(img, scale, source, v2, radius):
    # Same number of shifts and same target point for all 16 comparisons.
    pts = disk(radius)*scale
    shifts = disk(2)
    origin = int(np.flatnonzero((shifts == 0).all(axis=1))[0])
    match = np.array(flip(source, v2))
    src = standard(sample(img, (np.array(source) + pts)[None, :, :]))
    n = np.array(v2[:2])
    mirror = np.eye(2) - 2*np.outer(n, n)
    outputs = []
    for hand, mat in [('reflect', mirror), ('direct', np.eye(2))]:
        for i in range(8):
            angle = pi*i/4
            rot = np.array([[cos(angle), -sin(angle)], [sin(angle), cos(angle)]])
            transformed = pts @ (rot @ mat).T + match
            vals = sample(img, transformed[None, :, :] + shifts[:, None, :]*scale)
            corr = (src*standard(vals)).sum(axis=1)
            best = origin if np.isnan(corr).all() else int(np.nanargmin(corr))
            outputs.append((hand, i*45, corr[origin], corr[best], *shifts[best]))
    return outputs


def dummy():
    # Smooth asymmetric islands, placed across x=300. Inverted intensities
    # at the mirror position with a known shift (1, -0.5 mm).
    rng = np.random.default_rng(261221)
    noise = rng.normal(size=(300, 300)).astype(np.float32)
    pattern = cv2.GaussianBlur(noise, (0, 0), 7)
    good = np.hstack([pattern, -np.roll(pattern[:, ::-1], (-6, 12), axis=(0, 1))])
    slope = np.indices(good.shape)[1].astype(np.float32)
    flat = np.zeros_like(good)
    # Array columns 299 and 300 meet at x=299.5.
    for name, img in [('known', good), ('gradient', slope), ('flat', flat)]:
        yield name, img, 12, (149, 150), (1, 0, 299.5)


def real(folder):
    for name, marks, scale, _, axes in data():
        if 2 in marks:
            a = photo(folder, name)
            # Primary signal: short-scale aggregate in green channel. Pearson
            # is identical if darkness replaces brightness in both images.
            green = cv2.GaussianBlur(a[:, :, 1].astype(np.float32),
                                     (0, 0), .10*scale)
            yield name, green, scale, marks[1], axes['V2']


def report(name, values, radius):
    key = values[0]
    valid = [x for x in values[1:] if np.isfinite(x[3])]
    print(name, f'{radius:g}mm', end=' ')
    if not valid or not np.isfinite(key[3]):
        print('insufficient variation')
        return False
    alt = min(valid, key=lambda x: x[3])
    margin = alt[3] - key[3]
    print(f'fixed {key[2]:+.3f} best {key[3]:+.3f} at ({key[4]:+.2f},{key[5]:+.2f})',
          f'alt {alt[0]} {alt[1]} {alt[3]:+.3f} gap {margin:+.3f}')
    return bool(key[2] < 0 and key[3] <= -.4 and margin >= .1 and
                key[4]**2+key[5]**2 < 4 and len(valid) == 15)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--images', type=Path, help='Directory containing the three recto photographs')
    parser.add_argument('--save', type=Path, help='Write detailed CSV, including controls')
    args = parser.parse_args()
    records = []
    outcomes = {}

    def run(name, image, scale, source, v2, radii):
        for r in radii:
            vals = score(image, scale, source, v2, r)
            outcomes[name, r] = report(name, vals, r)
            if name == 'known':
                assert vals[0][3] < -.9999 and tuple(vals[0][4:]) == (1, -.5)
            records.extend([[name, r, hand, ang, f'{fixed:.5f}', f'{best:.5f}', dx, dy]
                            for hand, ang, fixed, best, dx, dy in vals])

    for item in dummy():
        run(*item, [5])
    assert outcomes['known', 5] and not outcomes['gradient', 5] and not outcomes['flat', 5]
    if args.images:
        for item in real(args.images):
            run(*item, [4, 5, 6])
        print('Combined 5 mm criterion:',
              outcomes['yale-rf', 5] and (outcomes['q0009', 5] or outcomes['q0047', 5]))
    if args.save:
        with args.save.open('w', newline='', encoding='utf8') as fp:
            w = csv.writer(fp, lineterminator='\n')
            w.writerow(['exposure', 'radius_mm', 'transform', 'deg', 'fixed', 'minimum', 'dx_mm', 'dy_mm'])
            w.writerows(records)


if __name__ == '__main__':
    main()

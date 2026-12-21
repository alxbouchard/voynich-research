"""Feasibility controls for registration of spaced lateral strips of the back flyleaf.
No manuscript text or target pastedown is used.
"""
import argparse
import csv
from pathlib import Path

import cv2
import numpy as np

from folds import photo

SHIFTS = [0, *range(-800, -319, 40), *range(320, 801, 40)]
CENTERS = {'yale-fly': [260 + i*218 for i in range(10)],
           'yale-back': [355 + i*218 for i in range(10)]}


def signal(strip, nominal):
    """Short-range variation of demodulated phase along the page height."""
    a = strip.astype(float)
    a -= cv2.GaussianBlur(a, (0, 0), 7, borderType=cv2.BORDER_REFLECT)
    cut = max(.001, 4*np.median(np.abs(a)))
    profile = a.clip(-cut, cut).mean(axis=1)
    carrier = np.exp(-2j*np.pi*nominal/160 * np.arange(len(profile)))
    u = np.arange(-100, 101)
    kernel = np.exp(-.5*(u/32)**2)
    z = np.convolve(profile*carrier, kernel/kernel.sum(), 'same')
    # Compare two envelopes 66 px apart. No global phase, same sign after
    # brightness inversion. Check two extra frequencies for robustness.
    return np.angle(z[66:]*np.conj(z[:-66]))


def compare(src, target):
    # Fixed central window. The shifts are diagnostic, not independent trials.
    pts = np.arange(990, 2670, 6)
    p = src[pts]
    q = np.array([target[pts + d] for d in SHIFTS])
    p -= p.mean()
    q -= q.mean(axis=1, keepdims=True)
    if p.std() < .01 or q[0].std() < .01:
        return (0., 0., 0, 0., False)
    corr = abs(np.mean(p*q, axis=1)/(p.std()*np.maximum(.01, q.std(axis=1))))
    rival = 1 + corr[1:].argmax()
    delta = corr[0] - corr[rival]
    return (corr[0], corr[rival], SHIFTS[rival], delta, delta >= .10)


def dummy():
    rng = np.random.default_rng(40821)
    y = np.arange(3780)
    carrier = 2*np.pi*7.8/160 * y

    def phase():
        u = np.arange(-200, 201)
        return np.convolve(rng.standard_normal(y.shape),
                           np.exp(-.5*(u/48)**2), 'same')*.085

    def draw(w, noise):
        return np.cos(carrier+w)[:, None] + noise*rng.standard_normal((len(y), 112))

    p = phase()
    base = draw(p, 1)
    yield 'shared', base, -draw(p+.45, 1)
    yield 'independent', base, draw(phase(), 1)
    yield 'regular', draw(.3, 0), draw(.7, 0)


def controls(folder):
    strips = {}
    for name, centers in CENTERS.items():
        a = cv2.cvtColor(photo(folder, name), cv2.COLOR_BGR2GRAY)
        strips[name] = [a[:, x-56:x+56] for x in centers]
        for i in range(9):
            yield name, 'near', i, i+1, strips[name][i], strips[name][i+1]
        for i in range(2):
            yield name, 'far', i, i+8, strips[name][i], strips[name][i+8]
    for i in range(10):
        # Coordinates only approximately mirrored: report as diagnostics.
        yield 'two-faces', 'opposite', i, 9-i, strips['yale-fly'][i], strips['yale-back'][9-i]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--images', type=Path)
    parser.add_argument('--save', type=Path)
    args = parser.parse_args()
    cv2.setNumThreads(1)
    rows = []

    def assay(name, kind, a, b, p, q):
        for f in (7.8, 7.6, 8.0):
            u, v, shift, margin, passed = compare(signal(p, f), signal(q, f))
            rows.append([name, kind, a, b, f, f'{u:.4f}', f'{v:.4f}',
                         shift, f'{margin:.4f}', int(passed)])
            if name == 'test':
                assert passed == (kind == 'shared')

    for label, x, y in dummy():
        assay('test', label, 0, 1, x, y)
    if args.images:
        for control in controls(args.images):
            assay(*control)
    for f in (7.8, 7.6, 8.0):
        for name, kind in dict.fromkeys(tuple(row[:2]) for row in rows):
            block = [r for r in rows if r[4] == f and r[:2] == [name, kind]]
            print(name, kind, f, str(sum(r[-1] for r in block))+'/'+str(len(block)),
                  'margin', ' '.join(r[-2] for r in block) if len(block) <= 2 else 'see CSV')
    if args.save:
        with args.save.open('w', encoding='utf8', newline='') as fp:
            w = csv.writer(fp, lineterminator='\n')
            w.writerow(['photo', 'control', 'source', 'target', 'nominal_lpcm',
                        'abs_r', 'max_abs_r_elsewhere', 'shift_px', 'margin', 'ok'])
            w.writerows(rows)


if __name__ == '__main__':
    main()

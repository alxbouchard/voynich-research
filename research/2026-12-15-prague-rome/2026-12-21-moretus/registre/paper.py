"""Explore periodic texture at the scale of laid lines. Local, read-only inputs.
See papier-avant.md and PAPIER.md before interpreting the output.
"""
import argparse
import csv
from math import ceil
from pathlib import Path

import cv2
import numpy as np

from folds import photo

FREQ = np.linspace(6.5, 16, 191)
# name, area, pixels/mm, side (px), upper-lefts. All aligned with upright images.
# The three small squares at each corner overlap. Both sides show the same stack.
# The grid of endleaf squares is intentionally retained across creases.
TESTS = [
    ('q0078', 'corner', 42.5, 350, [(1330, y) for y in (2660, 2740, 2820)]),
    ('q0081', 'corner', 42.5, 350, [(2055, y) for y in (2680, 2760, 2840)]),
    ('q0047', 'corner', 15.15, 124, [(730, y) for y in (786, 815, 844)]),
    ('q0051', 'corner', 15.15, 124, [(3340, y) for y in (691, 723, 755)]),
    ('q0078', 'body', 42.5, 520, [(x, y) for x in (1720, 2480, 3260)
                                 for y in (4230, 4830)]),
    ('q0081', 'body', 42.5, 520, [(x, y) for x in (160, 900, 1610)
                                 for y in (4240, 4830)]),
    ('q0047', 'body', 15.15, 320, [(1620, 1390), (2200, 1390), (3060, 1310),
                                    (1500, 4760), (1880, 4760), (2290, 4760)]),
    ('q0051', 'body', 15.15, 320, [(2180, 1300), (1620, 1270), (800, 1180),
                                    (2280, 4710), (1870, 4710), (1480, 4710)]),
    ('yale-fly', 'endleafR', 16, 478, [(x, y) for x in (280, 810, 1340, 1870)
                                       for y in (420, 995, 1570, 2145, 2720)]),
    ('yale-back', 'endleafV', 16, 478, [(x, y) for x in (330, 860, 1390, 1920)
                                        for y in (420, 995, 1570, 2145, 2720)]),
    ('yale-paste', 'frontSide', 16, 225, [(183, y) for y in range(700, 3200, 275)]),
    ('yale-paste', 'frontTop', 16, 120, [(x, 176) for x in range(541, 1630, 133)]),
    ('yale-paste', 'frontBase', 16, 130, [(x, 3503) for x in range(593, 1810, 155)]),
    ('yale-back', 'rearSide', 16, 192, [(4960, y) for y in range(650, 3150, 245)]),
    ('yale-back', 'rearTop', 16, 105, [(x, 190) for x in range(3450, 4680, 135)]),
    ('yale-back', 'rearBase', 16, 110, [(x, 3510) for x in range(3520, 4810, 140)]),
    ('yale-paste', 'guard', 16, 225, [(2240, y) for y in range(650, 3170, 275)]),
    ('yale-back', 'guard', 16, 192, [(2940, y) for y in range(590, 3100, 245)]),
]


def periodogram(a, scale):
    # Suppress slow changes, average ~1.5 mm of the perpendicular dimension
    # and use overlapping profiles. Same procedure and patch size on both axes.
    n = len(a)
    assert a.shape == (n, n)
    a = a.astype(float)
    a -= cv2.GaussianBlur(a, (0, 0), .4*scale, borderType=cv2.BORDER_REFLECT)
    # limit outliers from edges, writing and folds
    m = np.median(a)
    limit = max(.001, 4*np.median(np.abs(a-m)))
    a = (a-m).clip(-limit, limit)
    width = round(scale*1.5)
    window = np.hanning(n)
    signals = []
    for z in (a, a.T):
        lines = np.stack([z[:, x:x+width].mean(axis=1)
                          for x in range(0, n-width+1, ceil(width/2))])
        lines -= lines.mean(axis=1, keepdims=True)
        size = int(2**ceil(np.log2(500*scale)))
        f = np.fft.rfftfreq(size, d=1/(10*scale))
        power = np.abs(np.fft.rfft(lines * window, n=size, axis=1))**2
        signals.append(np.interp(FREQ, f, power.mean(axis=0)))
    psd = np.array(signals)
    return psd/max(1e-20, psd.mean())


def decide(psd):
    peaks = psd.argmax(axis=1)
    axis = int(psd.max(axis=1).argmax())  # 0: horizontal lines
    k = peaks[axis]
    score = psd[axis, k]
    prom = score/max(1e-20, np.median(psd[axis]))
    orth = score/max(1e-20, psd[1-axis, k])
    return ('H' if axis == 0 else 'V', FREQ[peaks[0]], FREQ[peaks[1]],
            FREQ[k], prom, orth, bool(prom >= 3.5 and orth >= 2))


def evaluate(patches, scale):
    psds = [periodogram(p, scale) for p in patches]
    indiv = [decide(p) for p in psds]
    avg = decide(np.mean(psds, axis=0))
    agree = sum(x[0] == avg[0] and abs(x[3]-avg[3]) <= .75 for x in indiv)
    result = bool(agree > len(patches)/2 and avg[6])
    return avg, indiv, agree, result


def calibration():
    rng = np.random.default_rng(931221)
    for scale, n in [(16, 130), (16, 478), (42.5, 350)]:
        y, x = np.indices((n, n))*2*np.pi/(10*scale)
        for freq in (9, 11.8, 0, -1):
            patches = []
            for index in range(9):
                grid = np.cos(34*x)+np.sin(36*y)
                noise = rng.normal(0, 2, x.shape)
                line = np.cos(freq*(y + .03*x) + index)
                signal = (line if freq > 0 else 0)
                if freq == -1:
                    signal = np.cos(10*x+index) + np.cos(10*y+index)
                patches.append(noise + grid + signal)
            yield f'test{n}', f'f{freq}', scale, patches


def physical(folder):
    for name in dict.fromkeys(t[0] for t in TESTS):
        a = cv2.cvtColor(photo(folder, name), cv2.COLOR_BGR2GRAY)
        for file, area, scale, n, rect in TESTS:
            if name == file:
                patches = [a[y:y+n, x:x+n] for x, y in rect]
                assert all(p.shape == (n, n) for p in patches)
                yield file, area, scale, patches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--images', type=Path, help='Local directory of original JPEGs')
    parser.add_argument('--save', type=Path, help='Where to write numeric CSV')
    args = parser.parse_args()
    cv2.setNumThreads(1)
    records = []

    def analyse(file, area, scale, patches):
        avg, indiv, agree, ok = evaluate(patches, scale)
        print(f'{file:10} {area:10} {avg[0]} H {avg[1]:5.2f} V {avg[2]:5.2f} '
              f'prom {avg[4]:5.1f} orth {avg[5]:5.1f} '
              f'{agree:2}/{len(indiv):2}', 'resolved' if ok else 'unclear')
        for i, p in enumerate([avg] + indiv):
            records.append([file, area, i, scale, len(patches[0]), p[0],
                            *[f'{v:.3f}' for v in p[1:-1]], int(p[6]),
                            agree if i == 0 else '', int(ok) if i == 0 else ''])
        if file.startswith('test'):
            truth = float(area[1:])
            if truth > 0:
                assert ok and avg[0] == 'H' and abs(avg[3]-truth) <= .75
            else:
                assert not ok

    for item in calibration():
        analyse(*item)
    if args.images:
        for item in physical(args.images):
            analyse(*item)
    if args.save:
        with args.save.open('w', encoding='utf8', newline='') as fp:
            writer = csv.writer(fp, lineterminator='\n')
            writer.writerow(['exposure', 'area', 'window_0_for_all', 'px_mm', 'side_px',
                             'axis', 'h_lpcm', 'v_lpcm', 'peak_lpcm', 'prominence',
                             'orthogonal_ratio', 'peak_ok', 'in_band', 'resolved'])
            writer.writerows(records)


if __name__ == '__main__':
    main()

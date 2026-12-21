"""Mirror geometry on Beinecke MS 408A. Standard library for the saved picks.
Optional local images for the line scan and the orientation comparison. No network.
"""
import argparse
import csv
from collections import defaultdict
from itertools import combinations, product
from math import hypot, sqrt
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
# x = m*y+b for V, y = m*x+b for H. These rough search corridors are
# from inspecting the creases, not from the midpoint of the red patches.
# Per axis (start and end of usable band, guide at first and last sample).
BANDS = {
    'yale-rf': [(550, 3300, 2475, 2450), (550, 3300, 300, 290)],
    'q0009': [(1320, 5030, 2805, 2890), (1320, 4100, 710, 795)],
    'q0047': [(1230, 4900, 2800, 2720), (1230, 3960, 710, 645)],
    'yale-vf': [(560, 3260, 985, 1020), (560, 3210, 3160, 3170),
                (460, 2860, 3555, 3535), (460, 2860, 2380, 2339)],
    'q0017': [(1350, 4800, 1355, 1380), (1350, 3990, 3455, 3460),
              (640, 3210, 4230, 4230), (640, 3210, 3105, 3070)],
    'q0051': [(1120, 4570, 1385, 1400), (1120, 3790, 3480, 3490),
              (670, 3240, 4000, 4000), (670, 3240, 2870, 2840)],
}
AXES = ('V2', 'V1', 'H4', 'H2')


def read_rows(name):
    with (HERE / name).open(encoding='utf8', newline='') as fp:
        return list(csv.DictReader(fp))


def photo(folder, name):
    import cv2
    import numpy as np
    img = cv2.imread(str(folder / (name+'.jpg')),
                     cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
    if img is None:
        raise FileNotFoundError(name)
    if name.startswith('q'):
        img = np.rot90(img)
    return np.ascontiguousarray(img)


def trace(folder):
    """Sample darker-than-local-background points along fixed narrow corridors."""
    import cv2
    import numpy as np
    for name, specs in BANDS.items():
        img = cv2.cvtColor(photo(folder, name), cv2.COLOR_BGR2GRAY)
        for axis, (start, end, lo, hi) in zip(AXES, specs):
            a = img.T if axis.startswith('H') else img
            for i in range(21):
                s = round(start + (end-start)*i/20)
                x = round(lo + (hi-lo)*i/20)
                p = a[s-70:s+70, x-100:x+101].mean(axis=0, keepdims=True)
                wide = cv2.GaussianBlur(p, (0, 0), 24)
                narrow = cv2.GaussianBlur(p, (0, 0), 4)
                t = int((wide - narrow)[0, 50:151].argmax()) + x - 50
                yield [name, axis, s, t]


def fit(samples):
    """Theil-Sen line. Deviation summary includes all point picks."""
    m = median((y2-y)/(x2-x) for (x, y), (x2, y2) in combinations(samples, 2))
    b = median(y - x*m for x, y in samples)
    dev = [abs(y-m*x-b) for x, y in samples]
    return m, b, median(dev), sum(d <= 8 for d in dev)


def unit(line, horizontal=False):
    m, b = line[:2]
    den = hypot(1, m)
    nx, ny = 1/den, -m/den
    if horizontal:
        nx, ny = ny, nx
    return nx, ny, b/den


def coord(p, normal):
    x, y = p
    i, j, c = normal
    return i*x+j*y-c


def flip(p, normal, shift=0):
    i, j, _ = normal
    d = 2*(coord(p, normal) - shift)
    return p[0]-d*i, p[1]-d*j


def sep(a, b, scale):
    return hypot(a[0]-b[0], a[1]-b[1])/scale


def geometry(points, axes, scale, rear):
    v, v1 = axes['V2'], axes['V1']
    a, b = [points[i] for i in ((3, 4) if rear else (1, 2))]
    res = {}

    def distance(label, p, q):
        res[label] = sep(p, q, scale)

    distance('V2_plane', flip(a, v), b)
    distance('V1_infinite', flip(a, v1), b)
    h = axes.get('H4')

    def pairgap(dv, dh):
        def first(p):
            return flip(p, h, dh*scale) if rear else p
        return sep(flip(first(a), v, dv*scale), first(b), scale)

    res['fold'] = pairgap(0, 0)
    for z in (0.5, 1.0):
        vals = [pairgap(i*z, j*z) for i, j in product((-1, 0, 1), repeat=2)]
        res[f'max{z}'] = max(vals)
    if rear:
        six, eight = points[6], points[8]
        distance('wrong1_6', flip(points[1], v), six)
        distance('wrong3_8', flip(flip(a, h), v), eight)
        res['column6_8'] = abs(coord(six, v)-coord(eight, v))/scale
        for i in (3, 4):
            res[f'row{i}_8'] = abs(coord(flip(points[i], h), h)-coord(eight, h))/scale
            distance(f'H4_{i}_8', flip(points[i], h), eight)
            distance(f'H2_{i}_8', flip(points[i], axes['H2']), eight)
        distance('H2_6_8', flip(six, axes['H2']), eight)
        distance('H4_6_8', flip(six, h), eight)
    return res


def control():
    lines = {'V2': unit((0, 120)), 'V1': unit((0, 0)),
             'H4': unit((0, 220), True), 'H2': unit((0, 145), True)}
    points = {1: (80, 10), 2: (160, 10), 3: (80, 235), 4: (160, 235),
              6: (133, 10), 8: (133, 205)}
    for rear in (False, True):
        test = geometry(points, lines, 1, rear)
        assert test['fold'] == 0 and test['max1.0'] == 2
        if rear:
            assert test['column6_8'] == test['row3_8'] == test['row4_8'] == 0
            assert test['wrong3_8'] == 27
        off = dict(points)
        off[4 if rear else 2] = (180, 235 if rear else 10)
        assert geometry(off, lines, 1, rear)['fold'] == 20
    # Additional non-orthogonal check for the reflection formula alone.
    assert sep(flip((0, 0), unit((1, 10))), (10, -10), 1) < 1e-10


def data():
    marks = defaultdict(dict)
    scales = {}
    for row in read_rows('reperes.csv'):
        name = row['exposure']
        scales[name] = float(row['pixels_mm'])
        marks[name][int(row['mark'])] = (float(row['x']), float(row['y']))
    picks = defaultdict(list)
    for row in read_rows('plis.csv'):
        picks[row['exposure'], row['axis']].append((int(row['band']), int(row['peak'])))
    for name in BANDS:
        params = {key: fit(samples) for (img, key), samples in picks.items() if img == name}
        assert len(params) == len(BANDS[name])
        axes = {key: unit(line, key.startswith('H')) for key, line in params.items()}
        yield name, marks[name], scales[name], params, axes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--images', type=Path, help='Directory of the six original JPEGs')
    parser.add_argument('--trace', type=Path, help='Also save the crease samples here')
    args = parser.parse_args()
    control()
    if args.images:
        picks = list(trace(args.images))
        if args.trace:
            with args.trace.open('w', newline='', encoding='utf8') as fp:
                csv.writer(fp, lineterminator='\n').writerows(
                    [['exposure', 'axis', 'band', 'peak']] + picks)
        saved = read_rows('plis.csv')
        assert [[str(q) for q in p] for p in picks] == [list(r.values()) for r in saved]
        print(f'{len(saved)} matching picks')
    for name, marks, scale, params, axes in data():
        print(name, 'px/mm', scale)
        for key, (m, b, err, good) in params.items():
            print(f' {key} {m:+.5f} {b:.1f} median {err:.1f} px, {good}/21 within 8 px')
        out = geometry(marks, axes, scale, 'H4' in axes)
        print(' mm', ' '.join(f'{k}={v:.2f}' for k, v in out.items()))


if __name__ == '__main__':
    main()

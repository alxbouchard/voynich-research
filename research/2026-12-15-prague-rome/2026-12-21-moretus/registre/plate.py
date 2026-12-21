"""1921 plate against the recto of the Marci letter. Writes only coordinates."""
import argparse
import csv
from pathlib import Path
from statistics import median

PITCH = 15.75
CUT = PITCH * 3
BOXES = {
    # (left, top, right, bottom) on 1921 plate scan and Yale recto respectively
    'bodyA': ((800, 1710, 1795, 3070), (770, 1410, 2380, 3520)),
    'bodyB': ((1940, 1710, 2310, 3070), (2580, 1410, 3130, 3520)),
    'salL': ((655, 1000, 1170, 1400), (570, 275, 1360, 883)),
    'salR': ((1180, 1030, 1760, 1430), (1390, 360, 2300, 950)),
    'foot': ((1760, 3280, 2320, 3670), (2350, 3850, 3210, 4560)),
}
TARGETS = {'wedge': ((649, 1050), (545, 382)), '1': ((1470, 963), (1835, 257)),
           '2': ((2296, 988), (3123, 277))}
CORNERS = [(549, 885), (2446, 885), (2446, 3736), (549, 3736)]


def points(path, j):
    im = cv.imread(str(path), cv.IMREAD_GRAYSCALE | cv.IMREAD_IGNORE_ORIENTATION)
    assert im is not None and im.shape == [(4424, 2860), (4952, 3470)][j]
    scale = (1, .63)[j]
    im = cv.resize(im, None, fx=scale, fy=scale, interpolation=cv.INTER_AREA)
    img = cv.GaussianBlur(im.astype('float32'), (0, 0), 2.35)
    hp = cv.GaussianBlur(img, (0, 0), 20) - img
    energy = cv.GaussianBlur(hp * hp, (0, 0), 20)
    z = np.clip(172 - hp * 55 / np.sqrt(energy + 14), 0, 255).astype('uint8')
    out = {}
    sift = cv.SIFT_create(contrastThreshold=.012)
    for name, bounds in BOXES.items():
        x0, y0, x1, y1 = [int(round(x * scale)) for x in bounds[j]]
        k, feat = sift.detectAndCompute(z[y0:y1, x0:x1], None)
        pts = np.array([p.pt for p in k])
        out[name] = (pts + [x0 + .5, y0 + .5]) / scale - .5, feat
    return out


def candidates(a, b):
    results = []
    matcher = cv.BFMatcher(cv.NORM_L2)

    def close(a, b):
        return {(m.queryIdx, m.trainIdx) for m, other in matcher.knnMatch(a, b, k=2)
                if m.distance < .72 * other.distance}

    for name in BOXES:
        p, v = a[name]
        q, w = b[name]
        found = close(v, w) & {(i, j) for j, i in close(w, v)}
        seen, other = set(), set()
        for i, j in sorted(found):
            kp, kq = tuple(np.rint(p[i] / 10)), tuple(np.rint(q[j] / 10))
            if kp not in seen and kq not in other:
                seen.add(kp)
                other.add(kq)
                results.append([name, *(f'{t:.3f}' for t in [*p[i], *q[j]])])
    return results


def fit(x, y):
    cv.setRNGSeed(10)
    affine, inliers = cv.estimateAffine2D(x, y, method=cv.RANSAC,
                                        ransacReprojThreshold=10, maxIters=5000,
                                        confidence=.999, refineIters=20)
    hom, mask = cv.findHomography(x, y, cv.RANSAC, 10, maxIters=5000, confidence=.999)
    return np.vstack([affine, [0, 0, 1]]), hom, int(inliers.sum()), int(mask.sum())


def project(mat, xy):
    p = np.atleast_2d(xy)
    t = np.column_stack([p, np.ones(len(p))]) @ mat.T
    return t[:, :2] / t[:, 2:]


def validate(err):
    return len(err) >= 5 and median(err) <= CUT


def control():
    rng = np.random.default_rng(1665)
    x = rng.uniform([800., 1710.], [2310., 3070.], (450, 2))
    T = np.array([[1.61, .03, -627], [-.013, 1.55, -1220], [0., 0., 1.]])
    y = project(T, x) + rng.normal(0, 1.8, x.shape)
    y[::4] = np.roll(y[::4], 3, axis=0)
    simulated = rng.uniform([655., 1030.], [2320., 3670.], (25, 2))
    for mat in fit(x, y)[:2]:
        delta = project(mat, simulated) - project(T, simulated)
        assert np.max(np.linalg.norm(delta, axis=1)) < 5
        assert validate(np.linalg.norm(delta, axis=1))
        assert not validate(np.linalg.norm(delta + [0, 6 * PITCH], axis=1))
    assert not validate([0.] * 4)


def analyze(rows):
    coords = np.array([r[1:] for r in rows], dtype=float)
    sets = np.array([r[0] for r in rows])
    train = np.isin(sets, ['bodyA', 'bodyB'])
    x, y = coords[:, :2], coords[:, 2:]
    aff, hom, na, nh = fit(x[train], y[train])
    for desc, mat, n in [('affine', aff, na), ('projective', hom, nh)]:
        print(desc, 'body', n, '/', int(train.sum()), 'inliers')
        print(mat)
        errors = np.linalg.norm(project(mat, x) - y, axis=1)
        ok = []
        for name in BOXES:
            e = errors[sets == name]
            score = 'fit' if name.startswith('body') else validate(e)
            if score != 'fit':
                ok.append(score)
            if len(e):
                print(name, len(e), 'median,p90,largest mm',
                      np.round(np.percentile(e, [50, 90, 100]) / PITCH, 2), score)
            else:
                print(name, 0, 'no match')
        print('check:', all(ok))
        for key, (p, q) in TARGETS.items():
            pred = project(mat, p)[0]
            print(key, np.round(pred, 1), 'mm', round(float(np.linalg.norm(pred - q) / PITCH), 2))
        print('plate', np.round(project(mat, CORNERS), 1))
        for p in [(549, 1050), (549, 2300), (549, 3180), (1871, 1450), (1869, 1620)]:
            a, b = project(mat, p)[0]
            axis = 295.8 - .00086 * b if p[0] == 549 else 2484.5 - .01091 * b
            print(p, '=>', round(float(a), 1), round(float(b), 1),
                  'mm right of V1/V2', round(float((a - axis) / PITCH), 2))


if __name__ == '__main__':
    import cv2 as cv
    import numpy as np
    cv.setNumThreads(1)
    control()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--images', type=Path)
    parser.add_argument('--save', type=Path)
    args = parser.parse_args()
    here = Path(__file__).parent
    if args.images:
        rows = candidates(points(args.images / 'phil21-418.jpg', 0),
                          points(args.images / 'yale-rf.jpg', 1))
        if args.save:
            with args.save.open('x', newline='', encoding='ascii') as f:
                dest = csv.writer(f, lineterminator='\n')
                dest.writerow(['area', 'x_print', 'y_print', 'x_yale', 'y_yale'])
                dest.writerows(rows)
    else:
        with (here / 'planche.csv').open(encoding='ascii') as f:
            rows = list(csv.reader(f))[1:]
    analyze(rows)

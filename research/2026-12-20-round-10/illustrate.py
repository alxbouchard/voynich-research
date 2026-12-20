"""Local illustrations for R10. Public diagrams contain classified pixels only.
The optional image reader embeds local study crops. Do not commit it or raw photographs.
"""
import argparse
import base64
import csv
import json
from pathlib import Path
from collections import defaultdict

import cv2
import numpy as np

from sites import Corpus, Page, RADIUS as R, HERE
from geometry import dilate, upper, frame, local_mask, envelope


def table(name):
    with (HERE / 'results' / (name + '.csv')).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def blocks(src, scans, out, local):
    c = Corpus(src, scans, 'test')
    out.mkdir(exist_ok=False, parents=True)
    picked = {'f2r.10.w6': 1, 'f27r.8.w7': 0, 'f30r.10.w5': 0}
    review = {r['wid']: r for r in table('visual_review')}
    raw = {r['wid']: r for r in table('test_positions')}
    trials = defaultdict(list)
    for r in table('test_placements'):
        trials[r['wid']].append(r)
    db = []
    for pg in sorted(c.groups):
        selected = [w for w in review if raw[w]['panel'] == pg]
        if not selected:
            continue
        p = Page(c, pg)
        for key in selected:
            q = raw[key]
            f = frame(p, key)
            clean = f.foreground & ~dilate(f.assigned, 2)
            base = f.bgr.copy()
            base[dilate(f.assigned, 2)] = [219, 234, 242]
            record = dict(**review[key], panel=pg, oid=p.oid, sheet=p.sheet, x=q['x'], y=q['y'],
                          strict=int(q['strict']), wide=int(q['wide']), ds=[])
            # One crop per view, rendered from a verified scan without AI retouching.
            box = (slice(R-132, R+55), slice(R-148, R+146))
            dbox = (slice(R-120, R+38), slice(R-46, R+112))
            def image(arr, window=box):
                ok, blob = cv2.imencode('.png', arr[window])
                assert ok
                return 'data:image/png;base64,' + base64.b64encode(blob).decode('ascii')
            if local:
                record.update(original=image(f.bgr), hidden=image(base))
            for j, d in enumerate(p.choices(key)):
                t = trials[key][j]
                assert d == t['donor']
                m = upper(p, d, p.base[key][2])
                if key in picked and j == picked[key]:
                    # Actual foreground and map masks. Preserve native spacings.
                    bg = np.zeros(f.bgr.shape, dtype='uint8')
                    bg[:] = [227, 238, 243]
                    bg[clean] = [78, 73, 46]
                    bg[f.assigned > 0] = [192, 202, 202]
                    footprint = envelope(m)
                    bg[dilate(footprint, 1) & ~footprint & ~clean] = [202, 170, 109]
                    bg[m] = [179, 88, 0]
                    bg[m & clean] = [28, 63, 193]
                    focus = bg[R-116:R+28, R-94:R+130]
                    assert cv2.imwrite(str(out / (key + '.png')), focus)
                if not local:
                    continue
                a = base.copy()
                a[m] = [202, 87, 7]
                a[m & clean] = [35, 34, 208]
                b = f.bgr.copy()
                e = envelope(m, 6, 9)
                b[dilate(e, 1) & ~e] = [185, 88, 0]
                b[envelope(m) & f.strict & ~dilate(f.assigned, 1)] = [27, 31, 203]
                original = p.crop(d)
                traced = original.copy()
                traced[local_mask(p, d, True) > 0] = [202, 87, 7]
                detail = {k: t[k] for k in ('donor', 'form', 'nominal', 'best', 'worst',
                                             'sweep_strict', 'wide', 'trust', 'height', 'x', 'y')}
                record['ds'].append(dict(**detail, transfer=image(a), outline=image(b),
                                          donorRaw=image(original, dbox), donorMask=image(traced, dbox)))
            db.append(record)
    if local:
        template = (HERE / 'viewer.html.in').read_text(encoding='utf-8')
        assert template.count('/*R10DATA*/') == 1
        payload = json.dumps(db, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
        (out/'Voynich-R10-observatoire.html').write_text(
            template.replace('/*R10DATA*/', payload), encoding='utf-8')
    print(f"OK. {len(db)} review positions, {sum(len(trials[r['wid']]) for r in db)} placements.")


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--map', type=Path, required=True)
    cli.add_argument('--scans', type=Path, required=True)
    cli.add_argument('--out', type=Path, required=True)
    cli.add_argument('--local-viewer', action='store_true')
    args = cli.parse_args()
    blocks(args.map, args.scans, args.out, args.local_viewer)

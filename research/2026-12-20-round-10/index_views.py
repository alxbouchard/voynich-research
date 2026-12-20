"""Rebuild the descriptive W1/W2 recount, scan manifest and illustrated case index.
Usage: python3 -B index_views.py ../.. path/to/new/folder
"""
import csv
import sys
from collections import Counter
from pathlib import Path

if __name__ != '__main__':
    raise ImportError('Run this command with two arguments')
if len(sys.argv) != 3 or not __debug__:
    raise SystemExit(__doc__)
from reperes import PIN, checked, records, inventory

here = Path(__file__).resolve().parent
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=False)


def write(name, data):
    with (out / (name+'.csv')).open('x', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(data)


def read(name):
    with (here / name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


zl, it, geo, gap, site, scans = map(checked, PIN)
gaps = inventory(gap, 'key')
photos = inventory(scans, 'oid')
coords = read('reperes.csv')
locs = {r['ligne']: r for r in coords}
a, b = records(zl), records(it)
tall = set('ktpf')
items = []
hits = Counter()
for loc, (first, second) in sorted(a.items()):
    if b.get(loc) != (first, second):
        continue
    items.append(dict(locus=loc, w1_start=first[0], w2_start=second[0],
                      w1_contains=int(bool(set(first) & tall)), w2_contains=int(bool(set(second) & tall)),
                      mapped_gap=locs.get(loc, {}).get('repere', '')))
    if second[0] in tall:
        hits[second[0]] += 1
assert len(items) == 263 and len({r['locus'].split('.')[0] for r in items}) == 77
assert hits == dict(k=17,t=10,p=1,f=1)
assert sum(r['w1_start'] in tall for r in items) == 0
assert [sum(r[t] for r in items) for t in ('w1_contains','w2_contains')] == [120,126]
write('initials', items)
print('263 lines, 77 panels. W1 vs W2 initial 0 / 29, anywhere 120 / 126.')

img = {}
for r in coords:
    oid = r['yale'].split('/')[5]
    photo = photos[oid]
    assert r['yale'] == photo['jpeg']
    img[oid] = dict(panel=r['panneau'], sheet=r['bifeuillet'],
                    **{k: photo[k] for k in ('oid','width','height','bytes','sha256','jpeg')})
assert len(img) == 56
write('images', [img[k] for k in sorted(img)])
print('56 Yale objects. Total expected bytes', sum(int(r['bytes']) for r in img.values()))

p = {r['wid']:r for r in read('results/test_positions.csv')}
ds = read('results/test_placements.csv')
bc = {r['wid']:r['code'] for r in read('results/B_key.csv')}
ic = {r['wid']:r['code'] for r in read('results/I_key.csv')}
index = []
for rev in read('results/visual_review.csv'):
    w = rev['wid']
    pos = p[w]
    t = gaps[pos['key']]
    x, y = int(pos['x']), int(pos['y'])
    oid = pos['oid']
    rect = (x-148, y-132, 294, 187)
    assert rect[0] >= 0 and rect[1] >= 0
    assert rect[0] + rect[2] <= int(img[oid]['width'])
    assert rect[1] + rect[3] <= int(img[oid]['height'])
    nd = [d for d in ds if d['wid']==w]
    index.append(dict(wid=w, key=pos['key'], sheet=pos['sheet'], hand=pos['hand'],
        currier=pos['currier'], recipient=t['right'], ZL_line=t['ZL_line'], IT_line=t['IT_line'],
        B=bc[w], I=ic[w], oid=oid, x=x, y=y,
        region_xywh=','.join(map(str,rect)), jpeg=img[oid]['jpeg'],
        donors=' '.join(d['donor'] for d in nd), forms=' '.join(d['form'] for d in nd),
        status=pos['status'], wide=pos['wide'], strict=pos['strict'], raw_head=pos['raw_head'],
        decision=rev['decision']))
write('cases', index)
print(len(index), 'unmasked reviews with scan references and native rectangles.')

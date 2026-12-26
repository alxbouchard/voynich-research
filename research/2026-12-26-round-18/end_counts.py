"""Optional. Recount numerical observations from END's unmodified 299 records.
Use ONLY a locally supplied copy with the digest kept by study 113.
No fetching, evaluation, or printing of third-party prose.
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from controle import check, render, SIGNS, ROOT, gate, tables

PIN = '4957d7a9671081f1e23447d8fd3240eb5f151d6f9409f3db6a4a85a1190b51ca'
PAGES = {'Ar': ('f70v1', 'f71r'), 'Ta': ('f71v', 'f72r1'),
         'Ge': ('f72r2',), 'Ca': ('f72r3',), 'Le': ('f72v3',),
         'Vi': ('f72v2',), 'Li': ('f72v1',), 'Sc': ('f73r',),
         'Sg': ('f73v',), 'Pi': ('f70v2',)}

# IDs are frequency ranks starting at 0, ties by first occurrence in the
# pinned JSON. The short names stand for observation classes, not pigments.
WASH = {0, 4, 6, 15, 16, 19, 23, 24, 48, 49, 55, 56, 57, 58, 64, 65, 69, 71}
POINT = {2, 3, 5, 7, 8, 9, 11, 13, 14, 17, 18, 20, 21, 22, 25, 26, 27, 30, 31, 32,
         33, 34, 36, 38, 39, 40, 41, 42, 43, 44, 47, 53, 75, 76, 77}
NONE = {1, 37, 70}
DOUBT = {10, 12, 28, 29, 35, 45, 46, 50, 51, 52, 54, 59, 60, 61, 62, 63, 66, 67,
         68, 72, 73, 74}


def make(path):
    gate(tables())
    check(path.stat().st_size < 1_000_000, 'Unexpected file size')
    data = path.read_bytes()
    check(hashlib.sha256(data).hexdigest() == PIN, 'Unexpected END version')
    figures = json.loads(data)
    idx = {v: i for i, (v, _) in
           enumerate(Counter(r['star_paint'] for r in figures).most_common())}
    check(len(idx) == 78 and len(figures) == 299, 'source')
    check(Counter(k for g in (WASH, POINT, NONE, DOUBT) for k in g)
          == Counter(range(78)), 'paint codebook')
    result = []
    for s in SIGNS:
        group = [x for x in figures if x['page'] in PAGES[s]]
        missing = int(s == 'Pi')
        check(len(group) + missing == 30, s)
        for mode in ('all', 'low_free'):
            counts = Counter()
            for x in group:
                if mode == 'low_free' and x['sure'] == 'low':
                    counts['indeterminate'] += 1
                    counts['vessel_free'] += 1
                    continue
                k = idx[x['star_paint']]
                if not x['star'] or k in DOUBT:
                    counts['indeterminate'] += 1
                elif k in WASH:
                    counts['wash'] += 1
                elif k in POINT:
                    counts['point'] += 1
                else:
                    counts['bare'] += 1
                if x['barrel'] == 'in':
                    counts['vessel'] += 1
                elif x['barrel'] != 'none':
                    counts['vessel_free'] += 1
            counts['indeterminate'] += missing
            counts['vessel_free'] += missing
            result.append(dict(mode=mode, sign=s, observed=len(group),
                               **{k: counts[k] for k in ('wash', 'point', 'bare',
                                  'indeterminate', 'vessel', 'vessel_free')}))
    return result


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Supply the local all_299_figures.json file as sole argument.')
    text = render(make(Path(sys.argv[1])))
    out = ROOT / 'end_summary.csv'
    if out.is_file():
        check(out.read_text(encoding='utf-8') == text, 'END counts changed')
    sys.stdout.write(text)

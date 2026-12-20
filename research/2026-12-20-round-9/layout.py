"""Extract only structural slots for the control books, never their word associations."""
from collections import defaultdict
from pathlib import Path
import csv, json, runpy, sys

here = Path(__file__).resolve().parent
def main(root):
    inv = runpy.run_path(str(here/'planning/inventaire.py'))
    z, i = (inv['paragraphs'](inv['read'](root, p)) for p in list(inv['EXPECTED'])[:2])
    used = set()
    data = defaultdict(list)
    with (here/'planning/paires.csv').open() as f:
        for r in csv.DictReader(f):
            length = int(r['lignes_par_paragraphe'])
            for c in 'AB':
                key = (r['panneau'], int(r['debut_'+c]), int(r['fin_'+c]))
                assert key not in used and key[2]-key[1]+1 == length
                assert any(x[:3]==key and x[3]+x[5]==r['bifeuillet'] and x[6]==r['main'] for x in z&i)
                used.add(key)
            data[r['bifeuillet']].append([2, length])
    for page, a, b, q, _, bi, _, _ in sorted(z&i):
        if (page,a,b) not in used:
            data[q+bi].append([1,b-a+1])
    assert sum(n for v in data.values() for n,l in v)==175 and len(used)==84
    print(json.dumps(dict(sorted(data.items())), sort_keys=True, indent=None))

if __name__ == '__main__':
    main(Path(sys.argv[1]))

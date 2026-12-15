"""Offline replay under a temporary directory. User files stay untouched."""
import sys
sys.dont_write_bytecode = True

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256

from corpus import (RESULT, EDITIONS, check_inputs, save_json)
from inventory158 import inventory
from control158 import gate158
from rings159 import run as direction
from check159 import run as audit
from paths159 import run as bounds, small
from choices160 import run as choices
from geometry import inventory as photos
from proofs import run as proofs


def replay(out, images):
    check_inputs()
    marks = inventory(out, images)
    assert marks['matched_marks']==25
    if images is not None:
        print('18 full frames checked against the stored SHA-256 digests.')
    g = gate158(out)
    assert all(not g[e]['pass_control'] for e in EDITIONS)
    assert not g['proceed']
    print('158: stopped before evaluating openings on rings.', flush=True)
    scores = direction(out,False)
    assert scores['status']=='favour'
    check = audit(out)
    save_json(out/'audit159.json',check)
    print('159: verified',check['checked'],'scores.',flush=True)
    tests = small()
    assert tests['total']==87380
    counts = bounds(out,tests)
    assert all(d['all']['bound_above_one']==41 for d in counts['variants'].values())
    print('159: counts and witnesses verified.',flush=True)
    selections = choices(out)
    assert selections['decision']=='reject_strong'
    print('160: preference of at least 3/4 rejected.',flush=True)
    report = proofs(out)
    assert all(d['verified']==41 for d in report.values())
    shape = photos(out)
    assert shape['mapped']==shape['one_turn']==32 and shape['backsteps']==3
    print('Checks of counts, ties and photographic coordinates completed.',flush=True)


def check_results(out):
    a = {p.name:p for p in out.iterdir() if p.is_file()}
    b = {p.name:p for p in RESULT.iterdir() if p.suffix in {'.json','.csv'}}
    if set(a)!=set(b):
        raise ValueError('Different result sets: '+str(sorted(set(a)^set(b))))
    for k in sorted(a):
        if a[k].read_bytes()!=b[k].read_bytes():
            raise ValueError('Byte mismatch: '+k+' new digest '+sha256(a[k].read_bytes()).hexdigest())
    print(len(a),'CSV/JSON files identical. Visual judgements were inputs.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--images',type=Path,help='Optional directory of full Yale frames named by ID, e.g. 1006194.jpg')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Do not run with -O.')
    with TemporaryDirectory(prefix='voynich-158-160-') as tmp:
        out = Path(tmp)
        replay(out,args.images)
        check_results(out)


if __name__=='__main__':
    main()

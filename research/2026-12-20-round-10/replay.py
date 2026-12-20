"""Full local calculation and comparison. No network or writes in the checkout.
Requires the original repository, versioned map archive and 56 native photographs.
"""
import argparse
import hashlib
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from verify import decision, data, manifest, gate, need, rows, HERE, ROOT

def equal(file, ref):
    need(file.is_file() and file.read_bytes() == ref.read_bytes(), 'mismatch for ' + ref.name)


def run(src, scans):
    need(__debug__, 'use Python without optimization')
    manifest()
    need(decision() == data('verdict'), 'archived decision')
    src = src.resolve()
    scans = scans.resolve()
    image_records = rows('images')
    need(len(image_records) == 56 and len({t['oid'] for t in image_records}) == 56, 'image list')
    for t in image_records:
        f = scans / (t['oid']+'.jpg')
        need(f.stat().st_size == int(t['bytes']) and
             hashlib.sha256(f.read_bytes()).hexdigest() == t['sha256'], f.name)
    print('56/56 native scan digests verified.', flush=True)
    args = ['--map', str(src), '--scans', str(scans)]
    def call(script, *params):
        subprocess.run([sys.executable, '-B', str(HERE/script), *map(str, params)],
                       cwd=HERE, check=True)
    def compare(folder, files):
        for f in files:
            equal(folder/f.name, f)
    with TemporaryDirectory(prefix='ms408-r10-') as name:
        tmp = Path(name)
        call('reperes.py', HERE.parents[1], tmp/'reperes.csv')
        equal(tmp/'reperes.csv', HERE/'reperes.csv')
        call('index_views.py', HERE.parents[1], tmp/'indexes')
        compare(tmp/'indexes', [ROOT/(s+'.csv') for s in ('images','initials','cases')])
        call('checks.py')
        call('run.py', 'dev', *args, '--out', tmp/'dev')
        compare(tmp/'dev', ROOT.glob('dev_*'))
        call('run.py', 'check', *args, '--out', tmp/'check')
        compare(tmp/'check', ROOT.glob('check_*'))
        call('cards.py', 'check', *args, '--out', tmp/'c')
        equal(tmp/'c/C_key.csv', ROOT/'C_key.csv')
        gate()
        print('Both reserved gates passed using the archived masked decisions.', flush=True)
        call('cards.py', 'blind', *args, '--out', tmp/'bi', '--gate', ROOT/'open.json')
        compare(tmp/'bi', [ROOT/'B_key.csv', ROOT/'I_key.csv'])
        call('run.py', 'test', *args, '--out', tmp/'test')
        compare(tmp/'test', list(ROOT.glob('check_*')) + list(ROOT.glob('test_*')))
        call('cards.py', 'detail', *args, '--out', tmp/'d', '--gate', ROOT/'open.json')
        equal(tmp/'d/D_key.csv', ROOT/'D_key.csv')
        call('crosscheck.py', *args)
        call('illustrate.py', *args, '--out', tmp/'figures')
        compare(tmp/'figures', (HERE/'figures').glob('*.png'))
        need(decision() == data('verdict'), 'decision mismatch')
    print('OK. Inventory, three partitions, card indices, placements, summary, diagrams and verdict.')
    print('Internal replay with the recorded calls. No independent reader or new trial.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--map', required=True, type=Path)
    cli.add_argument('--scans', required=True, type=Path)
    a = cli.parse_args()
    run(a.map, a.scans)

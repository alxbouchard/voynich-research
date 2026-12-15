"""Re-execute in a fresh directory and compare all deterministic scientific outputs."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from data import ROOT, frozen, read, save, sha


def run():
    frozen()
    names = ['single_pairs', 'fits', 'assignments', 'omissions', 'projections', 'SUMMARY', 'verification', 'all_star_labels']
    with tempfile.TemporaryDirectory(prefix='voynich-phase40-replay-', dir='/private/tmp') as temporary:
        target = Path(temporary) / 'phase40'
        files = list(read(ROOT / 'FREEZE.json')['files']) + ['FREEZE.json', 'src/verify.py', 'src/complete_labels.py']
        for name in files:
            destination = target / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, destination)
        for script in ['study.py', 'verify.py', 'complete_labels.py']:
            subprocess.run([sys.executable, '-B', str(target / 'src' / script)], check=True, stdout=subprocess.DEVNULL)
        comparisons = {name + '.json': sha(ROOT / 'results' / (name + '.json')) == sha(target / 'results' / (name + '.json')) for name in names}
        assert all(comparisons.values()), comparisons
        result = {'passed': True, 'byte_identical_outputs': comparisons, 'fresh_temporary_directory': True}
    save(ROOT / 'results/replay.json', result)
    print(result)


if __name__ == '__main__':
    run()

"""Fresh execution and byte comparisons; no overwriting of source experiment outputs."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from study import ROOT, frozen, read, save, sha


def run():
    frozen()
    names = ['COLLATION', 'ANALYSIS', 'COUNT_SENSITIVITY', 'SUMMARY', 'verification']
    with tempfile.TemporaryDirectory(prefix='voynich-phase41-replay-', dir='/private/tmp') as temporary:
        target = Path(temporary) / 'phase41'
        for name in list(read(ROOT / 'FREEZE.json')['files']) + ['FREEZE.json', 'src/verify.py']:
            path = target / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, path)
        for script in ['study.py', 'verify.py']:
            subprocess.run([sys.executable, '-B', str(target / 'src' / script)], check=True, stdout=subprocess.DEVNULL)
        same = {n + '.json': sha(ROOT / 'results' / (n + '.json')) == sha(target / 'results' / (n + '.json')) for n in names}
        assert all(same.values()), same
    result = {'passed': True, 'fresh_directory': True, 'byte_identical_outputs': same}
    save(ROOT / 'results/replay.json', result)
    print(result)


if __name__ == '__main__':
    run()

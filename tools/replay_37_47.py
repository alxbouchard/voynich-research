#!/usr/bin/env python3
"""Run the historical replay in a clean workspace, with a portable temporary directory."""
import argparse
import sys
import tempfile
from pathlib import Path

from restore_phases import check, ledger, require


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', type=int, choices=range(37, 48))
    parser.add_argument('workspace', type=Path, help='root prepared by restore_phases.py stage')
    args = parser.parse_args()
    require(__debug__, 'assertions are required')
    phase = args.phase
    root = args.workspace.resolve() / f'voynich_phase{phase}'
    records = ledger()[phase]
    # Copy only authenticated files, including historical reference outputs.
    with tempfile.TemporaryDirectory(prefix=f'phase{phase}-') as work:
        folder = Path(work)
        for p, r in records.items():
            out = folder / p
            out.parent.mkdir(exist_ok=True, parents=True)
            out.write_bytes(check((root / p).read_bytes(), r))
        src = folder / 'src/replay.py'
        script = src.read_text(encoding='utf-8')
        if phase in (40, 41):
            require(script.count("dir='/private/tmp'") == 1, phase)
            script = script.replace("dir='/private/tmp'", 'dir=None')
        sys.path.insert(0, str(folder / 'src'))
        exec(compile(script, str(src), 'exec'), {'__name__': '__main__', '__file__': str(src)})
        check((folder / 'results/replay.json').read_bytes(), records['results/replay.json'])
        print(f'OK   phase {phase} replay record matches its archived SHA-256')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Explicit phase 49 Java replay. Stage first, review the upstream code, then opt in."""
import argparse
import hashlib
import importlib
import shutil
import sys
import tempfile
from pathlib import Path

from restore_phases import check, ledger, read, require, safe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workspace', type=Path, help='new root prepared by restore_phases.py stage 49')
    parser.add_argument('--jdk-bin', type=Path, required=True, help='Temurin 25.0.1 bin directory')
    args = parser.parse_args()
    require(__debug__, 'do not disable checks')
    folder = args.workspace.resolve() / 'voynich_phase49'
    entries = ledger()[49]
    for p, r in entries.items():
        check((folder / p).read_bytes(), r)
    require({p.relative_to(folder).as_posix() for p in (folder / 'sources/upstream').rglob('*')
             if p.is_file()} == {s for s in entries if s.startswith('sources/upstream/')}, 'unexpected upstream file')
    require(not (args.workspace / 'fresh49').exists(), 'use a fresh workspace')
    require(all((args.jdk_bin / name).is_file() for name in ('java', 'javac')), 'JDK binaries required')
    with tempfile.TemporaryDirectory(dir=args.workspace, prefix='ctts-') as tmp:
        work = Path(tmp).resolve()
        copy = work / 'voynich_phase49'
        # Only copy checked files into the import and build paths.
        for p in entries:
            dest = copy / p
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(folder / p, dest)
        sys.path.insert(0, str(copy / 'src'))
        build = importlib.import_module('build')
        build.BUILD = work / 'build'
        build.JAVA = args.jdk_bin.resolve()
        build.main()
        for p in ('results/BUILD.json', 'results/INSTRUMENTATION.patch'):
            check((copy / p).read_bytes(), entries[p])
        classes = read(copy / 'results/CLASS_HASHES.json')['classes']
        for name, expected in classes.items():
            data = (build.BUILD / 'classes' / safe(name)).read_bytes()
            require(hashlib.sha256(data).hexdigest() == expected, name)
        print(len(classes), 'class hashes matched', flush=True)
        for name, func, output in [('run', 'run', 'solver'),
                                   ('manuscript_run', 'main', 'manuscript_solver')]:
            dest = work / 'fresh49' / output
            getattr(importlib.import_module(name), func)(dest)
            original = 'results/' + output + '/'
            expected = {p[len(original):] for p in entries if p.startswith(original) and p.endswith('.json')}
            require({p.name for p in dest.glob('*.json')} == expected, output)
            for filename in expected:
                check((dest / filename).read_bytes(), entries[original + filename])
            print(output, len(expected) - 1, 'solver outputs plus RUN.json matched', flush=True)
        (work / 'fresh49').rename(args.workspace / 'fresh49')


if __name__ == '__main__':
    main()

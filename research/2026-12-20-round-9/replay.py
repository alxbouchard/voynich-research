"""Minimal reproduction, with optional full masked replay or original sources."""
from pathlib import Path
import argparse
import hashlib
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
if sys.version_info < (3,10):
    raise SystemExit('Python 3.10+ required')


def run(*args):
    subprocess.run([sys.executable,'-I','-B',*map(str,args)],cwd=HERE,check=True)


def equal(a,b):
    if a.read_bytes()!=b.read_bytes():
        raise ValueError('Output differs: '+a.name)


def compare(a,b):
    for f in sorted(a.iterdir()):
        if f.is_file():
            equal(f,b/f.name)
            print('equal',f.name,flush=True)


def checks():
    listed=set()
    for line in (HERE/'MANIFEST.sha256').read_text(encoding='ascii').splitlines():
        pin,src=line.split(maxsplit=1)
        path=HERE/src
        if (src in listed or Path(src).is_absolute() or '..' in Path(src).parts
                or path.is_symlink() or not path.is_file()
                or hashlib.sha256(path.read_bytes()).hexdigest()!=pin):
            raise ValueError('Archive member changed '+src)
        listed.add(src)
    print(len(listed),'archived file hashes match',flush=True)
    for line in (HERE/'FREEZE.sha256').read_text().splitlines():
        pin,src=line.split(maxsplit=1)
        path=HERE/src
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=pin:
            raise ValueError('Frozen file changed '+src)
    print('20 frozen input and code hashes match',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folds',action='store_true',help='Also recalculate 960 predictions from numeric windows')
    p.add_argument('--originals',type=Path,help='Local plain text directory for all 88 retained titles')
    p.add_argument('--validation',type=Path,help='Local directory for the 80 evaluation texts only')
    options=p.parse_args()
    if options.originals and options.validation:
        p.error('Choose one source mode')
    checks()
    run('test_pilot.py','-q')
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        tables=tmp/'tables'
        run('decide.py',tables)
        run('paired.py',tables)
        compare(tables,HERE/'results')
        if options.folds:
            run('masks.py','replay','opened/windows.u16.gz')
        if options.originals or options.validation:
            root=(options.originals or options.validation).resolve(strict=True)
            if options.originals:
                run('develop.py',root,tmp/'development')
                compare(tmp/'development',HERE/'development')
            run('keeper.py','replay','--commit',(HERE/'commitment.sha256').read_text().strip(),
                '--generator','generate.py','--scorer','score.py','--source',root,'--count','960',
                '--predictions-sha256','3e949a0a62a004d8f84a591e943f7a1d5fd9cbb178e0ede25de0f2234093c861')
            run('verify_folds.py',root,tmp/'audit')
            compare(tmp/'audit',HERE/'results')
    print('OK. No manuscript score computed.')


if __name__=='__main__':
    main()

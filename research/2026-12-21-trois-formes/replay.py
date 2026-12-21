"""Rebuild the numerical evidence and reader in a new temporary directory."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import frame


def compare(tmp,folder):
    def contents(base):
        return {p.relative_to(base).as_posix():sha256(p.read_bytes()).hexdigest()
                for p in base.rglob("*") if p.is_file() and p.name!=".DS_Store"}
    ref = contents(HERE/folder)
    actual = contents(tmp/folder)
    bad = [k for k in sorted(set(ref)|set(actual)) if ref.get(k)!=actual.get(k)]
    frame.check(ref and not bad,folder+" mismatches "+str(bad))
    print("Byte-identical",folder,len(ref),"files",flush=True)
    return len(ref)


def rebuild(root):
    for name in frame.PINS:
        frame.text(root,name)
    with TemporaryDirectory(prefix="three-forms-") as fresh:
        tmp = Path(fresh)
        jobs = [("frame","design",[root]),
                ("control","controls",[tmp/"design"]),
                ("measure","observed",[root,tmp]),
                ("bench","benchmark",[root]),
                ("support","coverage",[root,tmp]),
                ("balance","balance",[root]),
                ("frequency","frequency",[root]),
                ("recount","audit",[root,tmp]),
                ("reader","review",[tmp])]
        done = 0
        for name,folder,args in jobs:
            run([sys.executable,"-I","-B",HERE/(name+".py"),*args,tmp/folder],
                cwd=HERE,check=True)
            done += compare(tmp,folder)
        print("Rebuilt",done,"files from five local ASCII inputs and the reference table.")


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("repo",type=Path,help="Project root containing the two texts and the Round 7 tables")
    args = parser.parse_args()
    rebuild(args.repo.resolve())

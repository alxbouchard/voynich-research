"""Rebuild the Round 12 evidence in a new temporary tree. No network."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from subprocess import run
from tempfile import TemporaryDirectory
import sys

HERE = Path(__file__).resolve().parent
SOURCE = {
    "ZL3b-n.txt":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a-n.txt":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"
}


def invoke(script, *args):
    run([sys.executable, "-I", "-B", HERE/script, *map(str,args)], cwd=HERE, check=True)


def compare(label, path):
    expected = {p.relative_to(HERE/label) for p in (HERE/label).rglob("*") if p.is_file()}
    fresh = {p.relative_to(path) for p in path.rglob("*") if p.is_file()}
    if expected!=fresh:
        raise ValueError("file sets differ in "+label)
    for name in expected:
        if (path/name).read_bytes()!=(HERE/label/name).read_bytes():
            raise ValueError("different bytes in "+str(Path(label)/name))
    print("Identical",label,len(fresh),"files",flush=True)
    return len(fresh)


def rebuild(src, workers, cached):
    with TemporaryDirectory(prefix="round12-") as tmp:
        local = Path(tmp)
        data = local/"voynich_20261028/data"
        data.mkdir(parents=True)
        for name,digest in SOURCE.items():
            raw = (src/name).read_bytes()
            if sha256(raw).hexdigest()!=digest or not raw.isascii():
                raise ValueError("changed input "+name)
            (data/name).write_bytes(raw)
        parser = local/"research/2026-12-20-round-11/corpus.py"
        parser.parent.mkdir(parents=True)
        copyfile(HERE/"reader/corpus.py",parser)
        invoke("plan/inventaire.py", local, local/"inventory")
        total = compare("plan/output",local/"inventory")
        invoke("plan/validation.py",local)
        invoke("prepare.py",local,local/"shape")
        total += compare("shape",local/"shape")
        result = local/"results"
        if cached:
            result.mkdir()
            for p in (HERE/"results").iterdir():
                if p.is_file():
                    copyfile(p,result/p.name)
            print("Using archived simulations. Only their arithmetic will be repeated.")
        else:
            for phase in ("work","fresh"):
                invoke("calibration.py",phase,result,"--workers",workers)
        invoke("audit_banks.py",result)
        invoke("learn.py",data,result,result/"fit")
        invoke("score.py",data,result,result/"fit",result/"observed")
        invoke("bounds.py",result,result/"audit")
        invoke("recount.py",data,result)
        total += compare("results",result)
        print("Rebuilt",total-(5 if cached else 0),"files byte for byte.",
              "Simulations reused." if cached else "All simulations regenerated.")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path,help="Directory containing ZL3b-n.txt and IT2a-n.txt")
    p.add_argument("--workers",type=int,choices=range(1,9),default=1)
    p.add_argument("--reuse-simulations",action="store_true",help="Skip random generation and recount the saved logs")
    a=p.parse_args()
    rebuild(a.data.resolve(),a.workers,a.reuse_simulations)

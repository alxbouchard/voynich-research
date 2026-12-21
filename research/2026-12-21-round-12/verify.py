"""Offline integrity and arithmetic checks for the distributed results."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from tempfile import TemporaryDirectory
from hashlib import sha256
import json
import sys
import csv

ROOT = Path(__file__).resolve().parent


def require(ok,label):
    if not ok:
        raise ValueError("Check failed: "+label)


def verify_files():
    manifest = (ROOT/"MANIFEST.sha256").read_text("ascii").splitlines()
    seen = set()
    for line in manifest:
        expected, name = line.split("  ")
        p = ROOT/name
        require(p.resolve().is_relative_to(ROOT) and not p.is_symlink() and name not in seen,name)
        seen.add(name)
        b = p.read_bytes()
        require(b.isascii() and sha256(b).hexdigest()==expected,name)
    actual = {str(p.relative_to(ROOT).as_posix()) for p in ROOT.rglob("*")
              if p.is_file() and "__pycache__" not in p.parts and p.name!=".DS_Store"}
    require(actual==seen|{"MANIFEST.sha256"}, "file set differs, use a clean copy")
    print("OK.",len(seen),"ASCII files and their SHA-256 values.")


def csv_file(name):
    with (ROOT/name).open(encoding="ascii",newline="") as f:
        return list(csv.DictReader(f))


def arithmetic():
    sys.path.insert(0,str(ROOT))
    import audit_banks
    import bounds
    import viewer
    import recount
    import layout
    import score
    layout.check_plan()
    layout.from_csv()
    score.frozen(ROOT/"results/fit")
    audit = audit_banks.run(ROOT/"results")
    require(audit==dict(books=17500,threshold=675,passed=True,strong=986,maximum_negative=39),
            "calibration")
    print("OK. Recounted all",audit["books"],"logged control trials.")
    tests=csv_file("results/observed/pairs.csv")
    require(len(tests)==len({(r["edition"],r["group"],r["pair"]) for r in tests})==362,
            "pairs")
    expected = {("L","M"):(23,14,19),("L","T"):(13,14,12),
                ("right","M"):(20,13,6),("right","T"):(6,10,5)}
    results={}
    for ed in ("ZL","IT"):
        for (g,q), counts in expected.items():
            rows=[r for r in tests if (r["edition"],r["group"],r["target"])==(ed,g,q)]
            votes=Counter(int(r["net"]) for r in rows)
            require(tuple(votes[k] for k in (1,-1,0))==counts,"correct, wrong, tied")
            require(sum(r["left"]==r["right"] for r in rows)==counts[2],"identical initials")
            results[ed,g,q]=[(None,*viewer.oriented(r),int(r["net"])) for r in rows]
    recount.certificates(results,ROOT/"results")
    for r in csv_file("results/observed/windows.csv"):
        group=r["group"]
        macro=sum(F(2*w+t,4*(w+l+t)) for (tag,q),(w,l,t) in expected.items() if tag==group)
        n=454 if group=="L" else 1053
        require(str(macro)==r["macro_exact"] and int(r["extreme"])==n and r["total"]=="2048","windows")
    d=json.loads((ROOT/"results/observed/decision.json").read_text("ascii"))
    require(d["minimum"]=="181/364" and d["cutoff"]==675 and
            {k for k,v in d["checks"].items() if v}=={"support"},"negative result")
    with TemporaryDirectory(prefix="r12-check-") as t:
        work=Path(t)
        bounds.run(ROOT/"results",work/"audit")
        viewer.write(work/"review")
        for d,path in (("results/audit",work/"audit"),("review",work/"review")):
            for f in path.iterdir():
                require(f.read_bytes()==(ROOT/d/f.name).read_bytes(),f.name)
    print("OK. Saved decisions, capacity, collision check and reader agree.")
    print("No historical sources opened. Use replay.py for full regeneration.")


if __name__=="__main__":
    verify_files()
    arithmetic()

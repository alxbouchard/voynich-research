"""Exact rarefaction of R7 support. See BALANCE.txt for limits."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations,product
from math import comb
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import bench
import frame
import workshop


@lru_cache(maxsize=None)
def zero_one(n,k,d):
    frame.check(0<=d<=n and 0<=k<=n,"drawing bounds")
    return F(comb(n-k,d),comb(n,d)), F(k*comb(n-k,d-1),comb(n,d)) if d else F(0)


def expected(x,y,a,b):
    # x and y tally cores in a single panel (optionally also family).
    n,l = sum(x.values()),sum(y.values())
    repeated = paired = F(0)
    for core in sorted(x.keys() | y.keys()):
        u,v = zero_one(n,x[core],a)
        s,t = zero_one(l,y[core],b)
        repeated += 1-u*s-v*s-u*t
        paired += (1-u)*(1-s)
    return repeated,paired


def exhaustive():
    trials = 0
    for x,y in product(("","a","aa","ab","abac","aaabc"),repeat=2):
        for a,b in product(range(len(x)+1),range(len(y)+1)):
            repeat = both = total = 0
            for nx,ly in product(combinations(x,a),combinations(y,b)):
                repeat += sum(k>1 for k in Counter(nx+ly).values())
                both += len(set(nx)&set(ly))
                total += 1
            frame.check((F(repeat,total),F(both,total))==expected(Counter(x),Counter(y),a,b),
                        "exact enumeration "+str((x,y,a,b)))
            trials += 1
    return trials


def groups(cells,family):
    grid = defaultdict(lambda: (Counter(),Counter()))
    for row in cells:
        field = (row["panel"],row["family"] if family else "*")
        for j,e in enumerate("nl"):
            grid[field][j][row["core"]] += sum(row[e+"_"+p] for p in ("bare","o","qo"))
    return grid


def standardize(books,family):
    real,sim = [groups(book,family) for book in books]
    kept = Counter()
    risks = [Counter(),Counter()]
    for key in sorted(set(real)|set(sim)):
        a,b = [min(sum(v[key][j].values()) for v in (real,sim)) for j in (0,1)]
        kept.update({"n":a,"l":b})
        for tally,src in zip(risks,(real,sim)):
            repeated,paired = expected(*src[key],a,b)
            tally["repeated"] += repeated
            tally["paired"] += paired
    values = dict(n=kept["n"],l=kept["l"])
    for k in ("repeated","paired"):
        a,b = (c[k] for c in risks)
        values["zl_"+k] = round(float(a),8)
        values["sim_"+k] = round(float(b),8)
        values["delta_"+k] = round(float(a-b),8)
    return values


def describe(root,out):
    print("Exact enumeration checks",exhaustive())
    source = bench.corpus(root,"ZL")
    observed,mask = bench.projection(root,bench.b_only(source))
    folds = workshop.fit_folds(source,bench)
    log = []
    for mode in bench.ARMS:
        for seed in bench.SEEDS:
            pages,_ = workshop.draw(folds,mode,seed)
            simulated,layout = bench.projection(root,pages)
            frame.check(mask==layout,"same slots")
            for f in (False,True):
                log.append(dict(mode=mode,seed=seed,by_family=int(f),
                                **standardize([observed,simulated],f)))
    out.mkdir(exist_ok=False)
    frame.put(out/"balanced.csv",log)
    stats = []
    for f in (0,1):
        records = [{k:v for k,v in r.items() if k!="by_family"} for r in log if r["by_family"]==f]
        for record in bench.table_summary(records):
            stats.append(dict(by_family=f,**record))
    frame.put(out/"summary.csv",stats)
    for row in stats:
        if row["mode"]=="group":
            print(row["by_family"],row["metric"],row["avg"],row["minimum"],row["maximum"])


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("python3 -I -B balance.py REPO NEW_FOLDER")
    describe(Path(sys.argv[1]),Path(sys.argv[2]))

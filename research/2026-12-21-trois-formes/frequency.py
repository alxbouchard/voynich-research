"""Attribute aggregate overlap to fixed frequencies and a residual. Descriptive."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import balance
import bench
import frame
import measure
import support
import workshop


def allocation(first,second,panels):
    repeats = shared = Fraction(0)
    for a,b in Counter(panels).items():
        x,y = balance.expected(first,second,*a)
        repeats += x*b
        shared += y*b
    return repeats,shared


def exhaustive():
    cases = 0
    for u,v in product(("","a","aa","abb","aabc"),("","a","ab","bbc")):
        for i,j in product(range(len(u)+1),range(len(v)+1)):
            count = repeats = paired = 0
            for x,y in product(permutations(u),permutations(v)):
                count += 1
                for r,s in ((x[:i],y[:j]),(x[i:],y[j:])):
                    repeats += sum(n>=2 for n in Counter(r+s).values())
                    paired += len(set(r)&set(s))
            ans = allocation(Counter(u),Counter(v),[(i,j),(len(u)-i,len(v)-j)])
            frame.check(ans==(Fraction(repeats,count),Fraction(paired,count)),"panel permutations")
            cases += 1
    return cases


def profile(cells,scope):
    where = defaultdict(dict)
    grid = balance.groups(cells,True)
    for (p,fam),counts in grid.items():
        where[p][fam] = counts
    quire = {r["panel"]:r["sheet"][0] for r in cells}
    pools = defaultdict(list)
    for p in where:
        for fam,ct in where[p].items():
            pools[quire[p] if scope=="quire" else "B",fam].append(ct)
    rr = ss = Fraction(0)
    for group in pools.values():
        inventory = [Counter(),Counter()]
        slots = []
        for a,b in group:
            inventory[0].update(a)
            inventory[1].update(b)
            slots.append((sum(a.values()),sum(b.values())))
        r,s = allocation(*inventory,slots)
        rr += r
        ss += s
    original = support.decompose(cells)
    answer = {"joins":original["joins"]}
    for tag,est in (("repeated",rr),("paired",ss)):
        obs = original[tag]
        answer[tag] = obs
        answer[tag+"_expected"] = round(float(est),8)
        answer[tag+"_residual"] = round(float(obs-est),8)
    return answer


def show(root,out):
    print("Exhaustive panel checks",exhaustive())
    rows = []
    def add(mode,seed,cells):
        for scope in ("all","quire"):
            rows.append(dict(mode=mode,seed=seed,scope=scope,**profile(cells,scope)))
    full = list(measure.make_cases(frame.events(root)))
    for ed in frame.ED:
        add("R7_"+ed,0,[r for r in full if r["edition"]==ed])
    s = bench.corpus(root,"ZL")
    add("ZL",0,bench.projection(root,bench.b_only(s))[0])
    fits = workshop.fit_folds(s,bench)
    for mode in bench.ARMS:
        for seed in bench.SEEDS:
            book,_ = workshop.draw(fits,mode,seed)
            add(mode,seed,bench.projection(root,book)[0])
    gaps = []
    for scope in ("all","quire"):
        observed = next(r for r in rows if r["mode"]=="ZL" and r["scope"]==scope)
        for mode in bench.ARMS:
            sample = [r for r in rows if r["mode"]==mode and r["scope"]==scope]
            for metric in ("repeated","paired"):
                def avg(suffix):
                    return mean(r[metric+suffix] for r in sample)
                delta = observed[metric]-avg("")
                fixed = observed[metric+"_expected"]-avg("_expected")
                residual = observed[metric+"_residual"]-avg("_residual")
                frame.check(abs(delta-fixed-residual)<1e-6,"linear decomposition")
                gaps.append(dict(scope=scope,mode=mode,metric=metric,zl=observed[metric],
                                 model=round(avg(""),8),gap=round(delta,8),
                                 freq_component=round(fixed,8),residual_gap=round(residual,8),
                                 expected_zl=observed[metric+"_expected"],
                                 expected_sim=round(avg("_expected"),8)))
    out.mkdir(exist_ok=False)
    frame.put(out/"allocation.csv",rows)
    frame.put(out/"decomposition.csv",gaps)
    for row in gaps:
        if row["mode"]=="group":
            print(row)


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("python3 -I -B frequency.py REPO NEW_FOLDER")
    show(Path(sys.argv[1]),Path(sys.argv[2]))

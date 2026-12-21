"""Fixed-margin controls for o vs qo, never opening observed allocation."""
from pathlib import Path
from math import comb,lcm,gcd
from random import Random
from fractions import Fraction as F
from collections import Counter
from bisect import bisect_right
from itertools import accumulate
from functools import lru_cache
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import frame as f

TYPES=("1","2","4","8","local")


@lru_cache(None)
def tail(positive,n):
    return F(sum(comb(n,k) for k in range(positive,n+1)),1<<n)


def law(a,b,c,num,den):
    lo,hi=max(c-b,0),min(a,c)
    masses=[comb(a,x)*comb(b,c-x)*num**(x-lo)*den**(hi-x) for x in range(lo,hi+1)]
    factor=gcd(*masses)
    return lo,list(accumulate(m//factor for m in masses))


def data(folder,ed):
    out=[{k:(int(v) if k in ("n_all","l_all","n_pref","l_pref","o_total") else v)
          for k,v in r.items()} for r in f.csvread(folder/"margins.csv") if r["edition"]==ed]
    f.check(f.support(out)["sufficient"],"insufficient support "+ed)
    return [r for r in out if r["n_pref"]*r["l_pref"]>0]


def design(rows,mechanism):
    # contribution to overlap-weighted difference = x - a*c/(a+b).
    # Common denominator and all votes in integers to avoid false zeroes.
    ids=sorted({r["sheet"] for r in rows})
    scale=lcm(*(r["n_pref"]+r["l_pref"] for r in rows))
    denom=0
    base=[0]*len(ids)
    tables=[]
    for r in sorted(rows,key=lambda t:(t["sheet"],t["panel"],t["core"])):
        a,b,c=r["n_pref"],r["l_pref"],r["o_total"]
        unit=scale//(a+b)
        k=ids.index(r["sheet"])
        denom+=a*b*unit
        base[k]-=a*c*unit
        rates=[(8,1),(1,8)] if mechanism=="local" else [(int(mechanism),1)]
        tables.append((k,[law(a,b,c,u,v) for u,v in rates]))
    return ids,scale,denom,base,tables


def outcome(diff,den):
    pos=sum(t>0 for t in diff)
    count=sum(t!=0 for t in diff)
    signed=sum(diff)
    least=signed-max(diff)
    p=tail(pos,count)
    hit=signed>0 and count>=6 and 20*p<=1 and least>0
    return dict(num=signed,den=den,positive=pos,active=count,worst=least,
                tail=str(p),passed=int(hit))


def trial(spec,seed,local):
    ids,scale,den,base,tables=spec
    rng=Random(seed)
    diff=list(base)
    flags=[rng.getrandbits(1) for _ in ids] if local else [0]*len(ids)
    for k,options in tables:
        lo,acc=options[flags[k]]
        draw=rng.randrange(acc[-1])
        diff[k]+=scale*(lo+bisect_right(acc,draw))
    return outcome(diff,den)


def calibrate(folder,out):
    bank=[]
    counts={}
    for j,ed in enumerate(f.ED):
        counts[ed]={}
        rows=data(folder,ed)
        for i,arm in enumerate(TYPES):
            spec=design(rows,arm)
            yes=0
            for n in range(2000):
                seed=21210600+10000*j+100000*i+n
                result=trial(spec,seed,arm=="local")
                yes+=result["passed"]
                bank.append(dict(edition=ed,arm=arm,trial=n,seed=seed,**result))
            counts[ed][arm]=yes
    f.check(len({r["seed"] for r in bank})==20000,"distinct seeds")
    passed=all(u["8"]>=1600 and u["1"]<=100 and u["local"]<=100 for u in counts.values())
    summary=dict(counts=counts,total=len(bank),each=2000,passed=passed)
    out.mkdir(exist_ok=False)
    f.put(out/"controls.csv",bank)
    f.save(out/"gate.json",summary)
    print(summary)


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("python3 -I -B control.py DESIGN NEW_FOLDER")
    calibrate(Path(sys.argv[1]),Path(sys.argv[2]))

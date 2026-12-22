"""Independent Python calculation from paired profiles. Works for unequal lengths."""
import math
from collections import Counter
from dataclasses import dataclass
from itertools import pairwise

TOL = 1e-10
KEYS = ("C","U","B","L","S")

@dataclass(frozen=True)
class Row:
    block: int
    unit: int
    weight: float
    truth: int
    pages: tuple
    positions: tuple
    widths: tuple

def norm(d):
    n = math.sqrt(math.fsum(v*v for v in d.values()))
    return {k:v/n for k,v in d.items() if v} if n else {}

def difference(a,b):
    x,y = Counter(a), Counter(b)
    i,j = sum(x.values()),sum(y.values())
    return norm({k:x[k]/max(1,i)-y[k]/max(1,j) for k in x.keys() | y.keys()})

def dot(a,b):
    if len(a)>len(b):
        return dot(b,a)
    return math.fsum(v*b.get(k,0) for k,v in a.items())

def margin(x, rows, omit=None):
    # Use pairwise similarities instead of the C++ block totals.
    return [math.fsum(dot(a,b)*r.truth*r.weight for b,r in zip(x,rows)
                      if r.block!=rows[i].block and r.block!=omit)
            for i,a in enumerate(x)]

def layout(row,total):
    def features(p,w):
        return p/total,len(w)/64,sum(w)/len(w)/8,math.ceil(len(w)/8)/8
    a,b = (features(p,w) for p,w in zip(row.positions,row.widths))
    return norm({k:x-y for k,(x,y) in enumerate(zip(a,b))})

def credit(x):
    return .5 if abs(x)<=TOL else float(x>0)

def measure(rows,altered,total,omit=None):
    assert len(altered)==16 and rows and all(len(t)==len(rows) for t in altered)
    blocks=sorted(set(r.block for r in rows))
    if omit is not None:
        blocks.remove(omit)
    assert len(blocks)>=2
    u=margin([difference(*r.pages) for r in rows],rows,omit)
    l=margin([layout(r,total) for r in rows],rows,omit)
    def adj(pages):
        return margin([difference(pairwise(a),pairwise(b)) for a,b in pages],rows,omit)
    bg=adj([r.pages for r in rows])
    shuffled=[adj(group) for group in altered]
    out=[]
    for i,r in enumerate(rows):
        if r.block==omit:
            continue
        change=lost=words=pairs=0
        for group in altered:
            for a,b in zip(r.pages,group[i]):
                assert Counter(a)==Counter(b)
                change+=sum(x!=y for x,y in zip(a,b))
                lost+=sum((Counter(pairwise(a))-Counter(pairwise(b))).values())
                words+=len(a)
                pairs+=len(a)-1
        out.append(dict(index=i,unit=r.unit,block=r.block,weight=r.weight,
                        C=credit((u[i]+bg[i])*r.truth),U=credit(u[i]*r.truth),
                        B=credit(bg[i]*r.truth),L=credit(l[i]*r.truth),
                        S=sum(credit((u[i]+v[i])*r.truth) for v in shuffled)/16,
                        left_margin=u[i]+bg[i],moved=change,lost=lost,n=words,nb=pairs))
    def score(records):
        q=sum(x["weight"] for x in records)
        s={k:sum(x["weight"]*x[k] for x in records)/q for k in KEYS}
        s["G"]=s["C"]-max(.5,s["U"],s["L"],s["S"])
        return s
    s=score(out)
    s["min_delete"]=min(score([x for x in out if x["block"]!=b])["G"] for b in blocks)
    for k,denom in (("moved","n"),("lost","nb")):
        s[k]=sum(x[k] for x in out)/sum(x[denom] for x in out)
    return s,out

def passed(s,threshold):
    return (s["C"] >= .70-TOL and s["G"] >= .10-TOL and
            s["G"]>threshold+TOL and s["min_delete"]>TOL)

def quantile_success(k,n,tail):
    """One-sided exact lower binomial bound. P_p[X >= k] = tail."""
    if k==0:
        return 0.
    if k==n:
        return tail**(1/n)
    def value(p):
        # Sum from k up, using logs, avoiding powers of huge binomial coefficients.
        return math.fsum(math.exp(v+i*math.log(p)+(n-i)*math.log1p(-p))
                         for i,v in zip(range(k,n+1),logs))
    logs=[math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1) for i in range(k,n+1)]
    lo,hi=0.,1.
    for _ in range(50):
        mid=(lo+hi)/2
        if value(mid)<tail:
            lo=mid
        else:
            hi=mid
    return (lo+hi)/2

def interval(k,n):
    assert 0<=k<=n and n>0
    return dict(lo95=quantile_success(k,n,.025),hi95=1-quantile_success(n-k,n,.025),
                lower95_one=quantile_success(k,n,.05),upper95_one=1-quantile_success(n-k,n,.05))

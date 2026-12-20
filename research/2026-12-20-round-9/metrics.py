"""Predeclared book-level statistics. No inverse-normal or large-sample tail for alerts."""
import csv
import math
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

HERE=Path(__file__).resolve().parent
with (HERE/'planning/paires.csv').open() as f:
    COUNTS=Counter(r['bifeuillet'] for r in csv.DictReader(f))
REDUCED={s:n for s,n in COUNTS.items() if not s.startswith('T')}


def mean(values):
    x=list(values)
    return sum(x)/len(x)


@lru_cache(None)
def fair_tail(pattern):
    """Distribution of a sum of weighted signed non-tied choices, including zero."""
    denom=math.lcm(*(n for n,m in pattern))
    d=Counter({0:1})
    for n,m in pattern:
        jump=denom//n
        for _ in range(m):
            right=Counter({k+jump:v for k,v in d.items()})
            wrong=Counter({k-jump:v for k,v in d.items()})
            d=right+wrong
    return denom,d


def evaluate(pred, key, small=False):
    bits=key['bits']
    sheets=key['sheets']
    sizes=REDUCED if small else COUNTS
    if len(pred)!=len(bits) or len(bits)!=len(sheets) or Counter(sheets)!=sizes:
        raise ValueError('Alignment')
    good,bad=Counter(),Counter()
    for y,x,s in zip(bits,pred,sheets):
        if type(x)!=int or type(y)!=int or x not in (-1,0,1) or y not in (0,1):
            raise ValueError('Direction')
        if x>=0:
            (good if y==x else bad)[s]+=1
    pattern=tuple(sorted((n,good[s]+bad[s]) for s,n in sizes.items()))
    denom,dist=fair_tail(pattern)
    margin=sum((good[s]-bad[s])*(denom//n) for s,n in sizes.items())
    exact=Fraction(1,2)+Fraction(margin,2*denom*len(sizes))
    hits=sum(v for k,v in dist.items() if k>=margin)
    m=sum(good.values())+sum(bad.values())
    tail=Fraction(hits,1<<m)
    return {'correct':sum(good.values()),'wrong':sum(bad.values()),'ties':len(pred)-m,
            'sheets_decided':sum(v>0 for n,v in pattern),'score':exact,
            'tail':tail,'alert':int(tail<=Fraction(1,20))}


def cp(k,n,alpha=.05):
    """Return equal-tail interval and one-sided limits for the same alpha."""
    if not 0<=k<=n or n<=0:
        raise ValueError('Count')
    def lower(q,level):
        if not q:
            return 0.
        a,b=0.,1.
        for _ in range(72):
            t=(a+b)/2
            mass=math.fsum(math.comb(n,j)*t**j*(1-t)**(n-j) for j in range(q,n+1))
            if mass<level:
                a=t
            else:
                b=t
        return (a+b)/2
    return {'lo95':lower(k,alpha/2),'hi95':1-lower(n-k,alpha/2),
            'lo1':lower(k,alpha),'hi1':1-lower(n-k,alpha)}


def as_text(value):
    if isinstance(value,(Fraction,float)):
        return f'{float(value):.10f}'
    return value


def table(path, rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        out=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows({k:as_text(v) for k,v in row.items()} for row in rows)

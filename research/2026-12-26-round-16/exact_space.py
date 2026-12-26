"""Deterministic bounds on the same rotation comparison. Python >=3.10.
Run without -O. Reads only the published measurement table, no private inputs.
"""
import collections, csv, itertools, json, math
from fractions import Fraction
from pathlib import Path

OUT=Path(__file__).parent/"results"
SCALE=10**36

def rank(w):
    # Twice the centered midrank. Unknown entries have no contribution.
    return [sum((e>v)-(v>e) for v in w if v is not None) if e is not None else 0 for e in w]

def options(x,y):
    # Each rotation contributes (dot_rot - dot_0) * sqrt(c).
    assert len(x)==len(y)>0
    a,b=rank(x),rank(y)
    nx,ny=(sum(w is not None for w in r) for r in (x,y))
    vx,vy=sum(i*i for i in a),sum(j*j for j in b)
    c=Fraction(nx*ny,vx*vy) if vx*vy else Fraction(0)
    z=[sum(i*j for i,j in zip(a,b[-s:]+b[:-s])) for s in range(len(a))]
    return c,[k-z[0] for k in z]

def bounds(m,c):
    num=m*m*SCALE*SCALE*c.numerator
    lo=math.isqrt(num//c.denominator)
    hi=lo+int(lo*lo*c.denominator!=num)
    return (lo,hi) if m>=0 else (-hi,-lo)

def cancellation(terms):
    # Only certify exact equality by direct rational cancellation within
    # identical radicals, allowing rational multiples. Never infer a sign.
    sums={}
    for m,c in terms:
        if not m or not c:continue
        for v in sums:
            q=c/v
            a,b=math.isqrt(q.numerator),math.isqrt(q.denominator)
            if a*a==q.numerator and b*b==q.denominator:
                sums[v]+=m*Fraction(a,b)
                break
        else:sums[c]=Fraction(m)
    return not any(sums.values())

def count(g):
    opts=[]
    for x,y in g:
        c,zz=options(x,y)
        terms=[(*bounds(z,c),w,(z,c)) for z,w in collections.Counter(zz).items()]
        opts.append(sorted(terms,key=lambda t:-t[1]))
    opts.sort(key=lambda t:t[-1][0]-t[0][1])
    n=len(opts)
    maxrem=[0]*(n+1);minrem=[0]*(n+1);nrem=[1]*(n+1)
    for i in reversed(range(n)):
        maxrem[i]=maxrem[i+1]+max(t[1] for t in opts[i])
        minrem[i]=minrem[i+1]+min(t[0] for t in opts[i])
        nrem[i]=nrem[i+1]*sum(t[2] for t in opts[i])
    totals=collections.Counter()
    def visit(i,lo,hi,w,entries):
        totals['nodes']+=1
        if hi+maxrem[i]<0:
            totals['below']+=w*nrem[i];return
        if lo+minrem[i]>0:
            totals['above']+=w*nrem[i];return
        if i==n:
            totals['equal' if cancellation(entries) else 'unresolved']+=w
            return
        for l,h,m,t in opts[i]:
            visit(i+1,lo+l,hi+h,w*m,entries+[t])
    visit(0,0,0,1,[])
    assert nrem[0]==sum(totals[k] for k in ('below','above','equal','unresolved'))
    exact=totals['above']+totals['equal']
    return {k:totals[k] for k in ('above','equal','below','unresolved','nodes')}|dict(
        total=nrem[0],p_min=exact/nrem[0],p_max=(exact+totals['unresolved'])/nrem[0])

def check():
    # Direct enumeration independently uses simple midranks and Python floats
    # on small hand-built arrays. Synthetic test cases never read real labels.
    def direct(x):
        v=sorted(e for e in x if e is not None)
        z=[0 if a is None else v.index(a)+(v.count(a)-1)/2-(len(v)-1)/2 for a in x]
        d=math.sqrt(sum(t*t for t in z)/(len(v) or 1)) or 1
        return [t/d for t in z]
    r=([1,2,4],[1,3,2])
    w=([0,2,4,7],[4,4,2,1])
    t=([2,2,2],[3,4,5])
    u=([1,2,4,8,8],[6,None,7,9,3])
    v=([1,2,5,4],[None]*4)
    l=([1,2],[2,1]);h=([1,2],[1,2])
    cases=[[t],[r],[v],[h,l],[h],[l],[u,w],[w,t,r],[w,r,u,h,t],[h,l,w,r,t,u,v]]
    for g in cases:
        ref=collections.Counter()
        numbers=[]
        for x,y in g:
            a,b=direct(x),direct(y)
            numbers.append([sum(f*b[(j+d)%len(b)] for j,f in enumerate(a)) for d in range(len(a))])
        obs=sum(z[0] for z in numbers)
        for z in itertools.product(*numbers):
            d=sum(z)-obs
            ref['above' if d>1e-9 else 'below' if d< -1e-9 else 'equal']+=1
        answer=count(g)
        assert not answer['unresolved'] and all(answer[k]==ref[k] for k in ['above','below','equal'])
    return len(cases)

def main():
    result=dict(test_cases=check(),digits=36)
    with (OUT/'space_measures.csv').open(encoding='utf8') as f:
        groups=[list(g) for _,g in itertools.groupby(csv.DictReader(f),key=lambda r:r['ring'])]
    assert len(groups)==15 and sum(map(len,groups))==157
    for name in ('ZL','IT'):
        data=[([Fraction(r['width_deg']) for r in g],
               [int(r[name]) if r[name] else None for r in g]) for g in groups]
        result[name]=count(data)
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()

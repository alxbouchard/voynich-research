"""Frequency bounds on MS 408. The transfer gates failed. Descriptive and conditional outputs only."""
from bound126 import *
from itertools import combinations


def audit(ws):
    # independent pair incidence, one incidence per sign per group
    ct=Counter(x for w in ws for x in {x for x,y in combinations(w,2) if x==y and x!='*'})
    assert counts(ws)==ct
    return ct


def details_rk():
    idx,_,rows,_=rk.get('B')
    allws=[w for ws in idx.values() for w in ws]
    c=audit(allws)
    repeated,top=highest(c)
    frequencies=Counter(''.join(allws))
    stats=[]
    for s in sorted(frequencies.keys()-{'*'}):
        loops=Counter(w.count(s) for w in allws)
        stats.append(dict(sign=s,total=frequencies[s],present=len(allws)-loops[0],at_least_two=c[s],
                       exactly_two=loops[2],three_or_more=sum(t for i,t in loops.items() if i>=3),
                       neighbouring=sum(s*2 in w for w in allws),distant_only=sum(w.count(s)>=2 and s*2 not in w for w in allws)))
    h.write(OUT/'by_sign.csv',stats)
    pages=[]
    for p,ws in idx.items():
        rep=audit(ws)
        r=rep[repeated]
        pages.append(dict(page=p,n=len(ws),fixed=repeated,repeated=r,proportion=round(r/len(ws),8),
                     adjacent=sum(repeated*2 in w for w in ws),top=highest(rep)[0],most=highest(rep)[1],
                     uncertain=sum('*' in w for w in ws)))
    assert sum(r['repeated'] for r in pages)==top
    h.write(OUT/'by_page.csv',pages)
    pos=[]
    for line in rows:
        a,b=line.split('>')
        p,region,n,who=a[1:].split()
        for j,w in enumerate(b.split(),1):
            if w.count(repeated)>=2:
                pos.append(dict(page=p,region=region,record=n,within=j,length=len(w),
                             count=w.count(repeated),touching=int(repeated*2 in w),uncertain=int('*' in w)))
    assert len(pos)==top
    h.write(OUT/'positions.csv',pos)
    print('leading signs',c.most_common(6),'pages',sum(r['top']==repeated for r in pages),len(pages),flush=True)
    return idx


def main():
    assert all(int(r['condition_met'])==0 for r in h.read(OUT/'gates.csv'))
    pages=details_rk()
    detailed=[]
    scores=[]
    seen=h.read(HERE/'resultats/queries.csv')
    for (ed,sub,kind,policy,pg),prev in zip(subsets(),seen,strict=True):
        key='/'.join((ed,sub,kind,policy))
        ws=[w for piece in pg.values() for w in piece if w]
        assert key==prev['query'] and fp(ws)==prev['sha256']
        audit(ws)
        scores.append(assess(key,'MS',0,ws,detailed))
    for pgs in [PAGES[:20],PAGES[20:]]:
        for policy in ['raw','clear']:
            ws=[w for p in pgs for w in pages[p] if policy=='raw' or '*' not in w]
            audit(ws)
            scores.append(assess(f'RK/{len(pgs)}/all/{policy}','MS',0,ws,detailed))
    h.write(OUT/'comparisons.csv',scores)
    h.write(OUT/'letter_limits.csv',detailed)
    for r in scores:
        if r['work'].endswith('/all/strict') or r['work'].startswith('RK/') or r['work'].startswith('CD/'):
            print(r['work'],r['n'],r['sign'],r['count'],r['M'],r['gap'],r['gap_by_length'],flush=True)
    reference={(r['work'],r['reading']):r['sha256'] for r in h.read(HERE/'resultats/transfer.csv') if r['unit']=='complete'}
    neg=[]
    for k,ws in simulated():
        for mode in ['cur','eva']:
            ls=[w for w in map(convert,ws) if '*' not in w] if mode=='cur' else ws
            assert fp(ls)==reference[(k,mode)]
            neg.append(assess(k,mode,0,ls))
    h.write(OUT/'copy.csv',neg)


if __name__=='__main__':
    main()

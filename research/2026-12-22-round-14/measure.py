"""Per-case scoring. Logging kept strictly outside reader.py."""
from collections import Counter
from math import exp, fsum, lgamma, log, log1p
from reader import NA
from stimuli import (FAMILIES, POSITIVE, NEGATIVE, NEED_G, CASES, NBOOK, book, seed,
                     is_same_inventory, learner, swap_options, swap_subjects)
from inventory import require, writecsv
import argparse
from pathlib import Path

BASELINES=('bag','bigram','rank','proximity','layout','scramble')
ALL=('full',)+BASELINES


def one(reader,x,shuffled):
    pred,method=reader.predict(x)
    return method, (pred,)+reader.controls(x)+(reader.predict(shuffled)[0],)


def verdict(primary, joint, gain):
    return int(primary >= 28), int(primary >= 28 and joint >= 24), int(primary >= 28 and joint >= 24 and gain >= 4)


def assess(reader,xx,y,v,mixed):
    mode,p=one(reader,xx[v],mixed)
    ans=tuple(p[0] if j==v else reader.predict(x)[0] for j,x in enumerate(xx))
    invariant=all(reader.predict(swap_options(x))[0] == (answer^1 if answer!=NA else NA)
                  for x,answer in zip(xx,ans))
    require(invariant,'index dependence')
    stable=ans[0]==ans[1]!=NA and ans[2]==ans[3]!=NA
    change=all(ans[j]!=NA and ans[j+2]!=NA and ans[j]!=ans[j+2] for j in (0,1))
    correct=ans==(y,y,1-y,1-y)
    return mode,p,stable,change,invariant and correct


def lot(split,family,index,reader):
    hits=Counter()
    for j,(xx,y,v,mixed) in enumerate(book(split,family,index)):
        if family in NEGATIVE:
            require(xx[0]==xx[2] and xx[1]==xx[3],'negative depends on the fact')
        elif family!='direct':
            for k in (0,1):
                require(xx[k]!=xx[k+2] and is_same_inventory(xx[k],xx[k+2]),'carrier imbalance')
                require(tuple(w if w<4 else 5 for w in xx[k])==
                        tuple(w if w<4 else 5 for w in xx[k+2]),'geometry leak')
                hits['matched']+=1
        mode,answers,stable,change,good=assess(reader,xx,y,v,mixed)
        hits['choice1']+=y
        hits['predict1']+=int(answers[0]==1)
        hits['v1']+=v
        hits['mode_'+mode]+=1
        hits['stable']+=stable
        hits['flip']+=change
        hits['joint']+=good
        for name,a in zip(ALL,answers):
            hits[name]+=a==y
            hits['na_'+name]+=a==NA
    require(j+1==CASES,'cases')
    best=max([CASES//2]+[hits[n] for n in BASELINES])
    gain=hits['full']-best
    p,r,g=verdict(hits['full'],hits['joint'],gain)
    names=('choice1','predict1','v1','matched','mode_cue','mode_rank','mode_conflict','mode_missing',
           'stable','flip','joint')+ALL+tuple('na_'+n for n in ALL)
    return dict(split=split,family=family,index=index,seed=seed(split,family,index),
                **{k:hits[k] for k in names},best=best,gain=gain,P=p,R=r,G=g)


def cdf(k,n,p):
    if k<0:
        return 0.
    if p<=0 or k>=n:
        return 1.
    if p>=1.:
        return 0.
    if k>n*p:
        return 1.-cdf(n-k-1,n,1.-p)
    # Relative to the largest term on the relevant side of the mode.
    lead=lgamma(n+1)-lgamma(k+1)-lgamma(n-k+1)+k*log(p)+(n-k)*log1p(-p)
    vals=[1.]
    for j in range(k,0,-1):
        vals.append(vals[-1]*j/(n+1-j)*(1-p)/p)
        if vals[-1]<1e-18:
            break
    return exp(lead)*fsum(vals)


def upper(k,n):
    if k==n:
        return 1.
    lo,hi=0.,1.
    for _ in range(55):
        x=(lo+hi)/2
        if cdf(k,n,x)>.05:
            lo=x
        else:
            hi=x
    return (lo+hi)/2


def limits(k,n):
    return 1.-upper(n-k,n),upper(k,n)


def family_summary(split,family,rows):
    n=len(rows)
    totals=Counter()
    for row in rows:
        totals.update({k:int(v) for k,v in row.items() if k not in ('split','family')})
    record=dict(split=split,family=family,books=n,cases=n*CASES)
    for k in ALL+tuple('na_'+item for item in ALL)+('stable','flip','joint','matched',
                  'choice1','v1','predict1','mode_rank','mode_cue','mode_conflict','mode_missing'):
        record[k]=totals[k]
    record['sum_best']=totals['best']
    record['sum_gain']=totals['gain']
    checks=[]
    for k in ('P','R','G'):
        m=totals[k]
        low,high=limits(m,n)
        needed=(family in NEGATIVE or (family in POSITIVE and k=='R') or (family in NEED_G and k=='G'))
        ok=(high<=.05 if family in NEGATIVE else low>=.80)
        if needed:
            checks.append(ok)
        record.update({k:m,k+'_low':f'{low:.8f}',k+'_high':f'{high:.8f}',
                       k+'_gate':('pass' if ok else 'fail') if needed else 'descriptive'})
    record['overall']=('pass' if all(checks) else 'fail') if checks else 'stress'
    return record


def run(split,folder,workers=1):
    from concurrent.futures import ProcessPoolExecutor
    if workers>1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            groups=list(pool.map(run_family,[(split,f) for f in FAMILIES]))
    else:
        groups=[run_family((split,f)) for f in FAMILIES]
    rows=[a for g in groups for a in g]
    summary=[family_summary(split,f,g) for f,g in zip(FAMILIES,groups)]
    writecsv(folder/(split+'.csv'),rows)
    writecsv(folder/(split+'_summary.csv'),summary)
    for rec in summary:
        print(rec['family'],*(rec[w] for w in ('full','rank','P','R','G','overall')))
    return summary


def run_family(arg):
    split,name=arg
    reader=learner()
    return [lot(split,name,j,reader) for j in range(NBOOK[split])]


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('stage',choices=NBOOK)
    ap.add_argument('output',type=Path)
    ap.add_argument('--workers',type=int,default=1)
    args=ap.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    run(args.stage,args.output,args.workers)

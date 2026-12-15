"""Two conditional linear rankers, fit once per test fold and relabelled in closed form."""
from data123 import *
from math import log,log2,exp
from itertools import accumulate
import numpy as np


def repeat(a,b):
    start=0
    for x,y in zip(a,b):
        if x!=y:
            break
        start+=1
    return start


def basic(r,j,t):
    w=r.reduced
    a,b=w[j-1:j+1]
    d={}
    def value(k,v):
        if v:
            d[k]=float(v)
    n=len(w)+1
    value('rank',j/n)
    value('leftedge',j==r.start+1)
    value('rightedge',j==r.stop-2)
    value('firstpair',j==1)
    value('lastpair',j==n-2)
    value('alternative',r.slots.index(j)/(len(r.slots)-1))
    for pos,s in [('L',a),('R',b)]:
        value(pos+'len',min(3,len(s)/4))
        value(pos+'size'+str(min(9,len(s))),.6)
        for k in (1,2):
            value(pos+'start'+s[:k],1 if k==1 else .75)
            value(pos+'end'+s[-k:],1 if k==1 else .75)
    for k,x,y in [('A',a,b),('B',a,t),('C',t,b)]:
        value(k+'len',len(x)==len(y))
        value(k+'repeat',x==y)
        value(k+'difference',min(abs(len(x)-len(y)),7)/4)
        value(k+'front',min(3,repeat(x,y)))
        value(k+'back',min(3,repeat(x[::-1],y[::-1])))
        value(k+'letters',len(set(x)&set(y))/len(set(x)|set(y)))
        value(k+'join',x[-1]==y[0])
        value(k+'first',x[0]==y[0])
        value(k+'last',x[-1]==y[-1])
        value(k+'almost',len(x)==len(y) and sum(u!=v for u,v in zip(x,y))==1)
    value('edge-'+a[-1]+'-'+b[0],.7)
    value('pair-'+a[-1]+'-'+b[-1],.7)
    return d


def reference(bg,held):
    left,right,pair=Counter(),Counter(),Counter()
    for line in bg:
        if fold(line.sheet)==held:
            continue
        for i in range(len(line.words)-1):
            if not line.pair(i):
                continue
            a,b=line.words[i:i+2]
            left[a]+=1
            right[b]+=1
            pair[a,b]+=1
    return left,right,pair


def plus(r,j,t,ref):
    left,right,pair=ref
    a,b=r.reduced[j-1:j+1]
    total=sum(left.values())
    def assoc(a,b):
        # 12 virtual trials with the baseline marginal, and a 0.25 hit floor.
        rate=(right[b]+.25)/(total+.25)
        return max(-2,min(3,log((pair[a,b]+12*rate+.25)/((left[a]+12)*rate+.25))))
    return {'wordL'+a:1.,'wordR'+b:1.,'pairL':assoc(a,t),'pairR':assoc(t,b),
            'bridge':assoc(a,b),'bridge_seen':float(pair[a,b]>0),
            'Lseen':float(pair[a,t]>0),'Rseen':float(pair[t,b]>0),
            'Lfreq':log(left[a]+1)/2,'Rfreq':log(right[b]+1)/2,
            'either':max(assoc(a,t),assoc(t,b)),'both':min(assoc(a,t),assoc(t,b))}


def blocks(rs):
    return list(accumulate([0]+[len(r.slots) for r in rs]))


def kernel(rs,t,bg,extended):
    """Return all out-of-fold logit maps. Constant columns cancel per task."""
    start=blocks(rs)
    by=[fold(r.line.sheet) for r in rs for j in r.slots]
    n=start[-1]
    z=np.zeros((n,n))
    basic_rows=[basic(r,j,t) for r in rs for j in r.slots]
    for h in range(5):
        tr=np.where(np.array(by)!=h)[0]
        te=np.where(np.array(by)==h)[0]
        ref=reference(bg,h) if extended else None
        extras=([plus(r,j,t,ref) for r in rs for j in r.slots] if extended else [{}]*n)
        ds=[a|b for a,b in zip(basic_rows,extras)]
        keys={k:i for i,k in enumerate(sorted(set().union(*ds)))}
        x=np.zeros((n,len(keys)))
        for i,d in enumerate(ds):
            for k,v in d.items():
                x[i,keys[k]]=v
        for i,j in zip(start,start[1:]):
            x[i:j]-=x[i:j].mean(axis=0)
        g=x@x.T
        z[np.ix_(te,tr)]=np.linalg.solve(g[np.ix_(tr,tr)]+65*np.eye(len(tr)),g[np.ix_(tr,te)]).T
    assert np.max(np.abs(z[np.equal.outer(by,by)]))==0
    return z


def choice_vectors(rs,reps=4999):
    n=np.array([len(r.slots) for r in rs])
    rng=np.random.default_rng(1232001)
    ids=np.zeros((len(n),reps+1),dtype=int)
    ids[:,0]=[r.answer for r in rs]
    for i,m in enumerate(n):
        ids[i,1:]=rng.integers(m,size=reps)
    return ids


def plant(rs,mode):
    if mode=='Uniforme':
        rng=random.Random(123886)
        return [rng.randrange(len(r.slots)) for r in rs]
    assert mode=='Insere'
    # Longest left neighbour, ties to the leftmost.
    return [max(range(len(r.slots)),key=lambda i:len(r.reduced[r.slots[i]-1])) for r in rs]


def apply(rs,z,ids):
    limits=blocks(rs)
    out=np.zeros((len(rs),ids.shape[1]))
    guesses=[]
    y=np.full((limits[-1],ids.shape[1]),-1.,dtype=float)
    steps=np.arange(ids.shape[1])
    for k,(i,j) in enumerate(zip(limits,limits[1:])):
        y[i+ids[k],steps]+=j-i
    pred=z@y
    for k,(i,j) in enumerate(zip(limits,limits[1:])):
        u=pred[i:j]
        u=np.exp(u-u.max(axis=0))
        u/=u.sum(axis=0)
        out[k]=np.log2(u[ids[k],steps]*(j-i))
        guesses.append(u[:,0])
    return out,guesses


def pval(vals):
    return int((vals>=vals[0]-1e-12).sum())/len(vals)


def summary(rs,ids,mat,preds,mask):
    ix=np.where(mask)[0]
    null=mat[ix].mean(axis=0)
    gains=[float(mat[i,0]) for i in ix]
    hits=[int(np.argmax(preds[i])==ids[i,0]) for i in ix]
    units=sorted({rs[i].line.sheet for i in ix})
    per=[np.mean([mat[i,0] for i in ix if rs[i].line.sheet==b]) for b in units]
    fmt=lambda x:round(float(x),7)
    return dict(n=len(ix),sheets=len(units),correct=sum(hits),
                expected=fmt(sum(1/len(rs[i].slots) for i in ix)),
                bits=fmt(null[0]),sheet_bits=fmt(np.mean(per)),
                positive_sheets=sum(int(x>0) for x in per),p=pval(null),
                null99=fmt(np.quantile(null[1:],.99)),passes=bool(null[0]>=.02 and pval(null)<=.01))


def run(models,rs,match,mode):
    ids=choice_vectors(rs)
    if mode in ('Insere','Uniforme'):
        ids[:,0]=plant(rs,mode)
    mats=[]
    selections=[]
    stats=[]
    for label,operator in zip(('formes','lexique'),models):
        mat,preds=apply(rs,operator,ids)
        mats.append(mat)
        selections.append(preds)
        groups={'tout':[True]*len(rs)}
        if mode in ('ZL','IT'):
            groups.update({g:[r.line.group==g for r in rs] for g in ('A','B')})
            groups['accord']=[r.line.loc in match for r in rs]
        for name,mask in groups.items():
            s=summary(rs,ids,mat,preds,mask)
            d=dict(dataset=mode,model=label,subset=name,**s)
            if label=='lexique':
                gains=(mats[1]-mats[0])[mask].mean(axis=0)
                d.update(extra_bits=round(float(gains[0]),7),extra_p_uniform=pval(gains))
            else:
                d.update(extra_bits='',extra_p_uniform='')
            stats.append(d)
    rows=[]
    for k,r in enumerate(rs):
        pos=ids[k,0]
        rows.append(dict(dataset=mode,id=r.line.loc,sheet=r.line.sheet,fold=fold(r.line.sheet),
                         group=r.line.group,section=r.line.section,hand=r.line.hand,
                         agreement=int(r.line.loc in match),answer=r.slots[pos]+1,
                         options=' '.join(str(j+1) for j in r.slots),
                         basic=r.slots[np.argmax(selections[0][k])]+1,full=r.slots[np.argmax(selections[1][k])]+1,
                         basic_probs=' '.join(f'{p:.8f}' for p in selections[0][k]),
                         full_probs=' '.join(f'{p:.8f}' for p in selections[1][k]),
                         basic_bits=f'{mats[0][k,0]:.8f}',full_bits=f'{mats[1][k,0]:.8f}'))
    return rows,stats


def main(controls):
    d=list(panelset())
    inventory={k:c for k,*_,c in d}
    records=[]
    results=[]
    for name,t,match,bg,rs,_ in sorted(d,key=lambda v:v[0]!='ZL'):
        cases=(['Insere','Uniforme'] if name=='ZL' else [] if name=='IT' else [name]) if controls else (
            [name] if name in ('ZL','IT') else [])
        if not cases:
            continue
        models=[kernel(rs,t,bg,flag) for flag in (False,True)]
        for mode in cases:
            rows,stats=run(models,rs,match,mode)
            records.extend(rows)
            results.extend(stats)
            print(mode,[(a['subset'],a['correct'],a['bits'],a['p']) for a in stats if a['model']=='lexique'],flush=True)
    tag='controls' if controls else 'manuscript'
    iv.dump(OUT/'inventory.json',inventory)
    iv.write_csv(OUT/f'{tag}_predictions.csv',records)
    iv.write_csv(OUT/f'{tag}_scores.csv',results)


if __name__=='__main__':
    assert sys.argv[1:] in (['controls'],['manuscript'])
    main(sys.argv[1]=='controls')

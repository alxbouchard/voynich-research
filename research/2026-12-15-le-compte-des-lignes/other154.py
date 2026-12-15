"""Exact within-paragraph test on other sheets. The largest local group has 9! orders.
Convolve separate integer histograms. One common row assignment feeds both editions.
"""
from collections import Counter, defaultdict
from functools import lru_cache
import itertools, math
import numpy as np
from data154 import write,read

E=('ZL','IT')
RUNS=1000

@lru_cache(None)
def perms(k):
    assert 2<=k<=9
    return np.fromiter(itertools.chain.from_iterable(itertools.permutations(range(k))),
                       dtype=np.int8,count=math.factorial(k)*k).reshape(-1,k)

def count(seq):
    return sum(n*(n-1)//2 for n in Counter(seq).values())

def distribution(x,y):
    """x[t,j] = first two rows in triple t, edition j. y[t,j] = third row."""
    order=perms(len(x))
    z=x[None,:,:]+y[order]
    a=np.zeros((len(order),2),dtype=np.int16)
    for u,v in itertools.combinations(range(len(x)),2):
        a+=z[:,u]==z[:,v]
    # Independent count by per-value multiplicity on prescribed audit indices.
    for i in sorted(set(np.linspace(0,len(a)-1,min(30,len(a)),dtype=int))):
        for j in range(2):
            assert a[i,j]==count([int(x[t,j]+y[h,j]) for t,h in enumerate(order[i])])
    assert (order[0]==np.arange(len(x))).all()
    return a

def convolution(histograms):
    """Integer coefficients of the product, no rounding, no joint independence
    assumption between ZL and IT. One marginal tail is returned per edition."""
    probability=[1]
    for h in histograms:
        dest=[0]*(len(h)+len(probability)-1)
        for i,x in enumerate(h):
            if x:
                for j,y in enumerate(probability):
                    dest[i+j]+=x*y
        probability=dest
    partial=list(itertools.accumulate(probability[::-1]))[::-1]
    assert partial[0]==sum(probability)
    assert all(isinstance(x,int) for x in partial)
    return partial

def tables(q):
    data=defaultdict(list)
    for r in read('rows'):
        if r['usage']=='in' and r['quire']==q:
            data[r['paragraph']].append(r)
    out=[]
    for name,rows in data.items():
        k=len(rows)//3
        assert [int(r['position']) for r in rows]==list(range(1,4))*k
        assert [int(r['triple']) for r in rows]==[1+i//3 for i in range(3*k)]
        a=np.asarray([[int(r[e]) for e in E] for r in rows],dtype=np.int16).reshape(k,3,2)
        x=a[:,:2].sum(axis=1,dtype=np.int16)
        y=a[:,2,:]
        total=x+y
        target=np.sort(total,axis=0)[(k-1)//2]
        repl=target-x
        assert (repl>0).all()
        draw=[distribution(x,b) for b in (y,repl)]
        assert (draw[1][0]==math.comb(k,2)).all()
        freq=[[np.bincount(series[:,j]).tolist() for j in range(2)] for series in draw]
        out.append(dict(id=name,sheet=rows[0]['sheet'],k=k,draw=draw,h=freq,t=total,
                        rows=rows,delta=repl-y,y=y,repl=repl))
    return out

def run(q,cases):
    n=len(cases)
    rng=np.random.default_rng(154130 if q=='M' else 154200)
    denom=math.prod(math.factorial(z['k']) for z in cases)
    @lru_cache(None)
    def tails(mask):
        v=[convolution([c['h'][flag][j] for c,flag in zip(cases,mask,strict=True)])
           for j in range(2)]
        assert all(h[0]==denom for h in v)
        return v
    neg=(0,)*n
    ref=tails(neg)
    controls=[]
    for pos in (0,1):
        for trial in range(1,RUNS+1):
            if pos:
                active=set(rng.choice(n,size=(n+1)//2,replace=False).tolist())
                mask=tuple(int(i in active) for i in range(n))
            else:mask=neg
            h=tails(mask)
            score=[0,0]
            for c,flag in zip(cases,mask,strict=True):
                sample=c['draw'][flag]
                b=sample[0 if flag else int(rng.integers(len(sample)))]
                for j in range(2):score[j]+=int(b[j])
            p=[h[j][score[j]] for j in range(2)]
            controls.append(dict(quire=q,plant=pos,trial=trial,mask=''.join(map(str,mask)),
                 observed_ZL=score[0],observed_IT=score[1],tail_ZL=p[0],tail_IT=p[1],
                 permutations=denom,passed=int(max(p)*20<=denom)))
    hit=sum(x['passed'] for x in controls if x['plant'])
    false=sum(x['passed'] for x in controls if not x['plant'])
    ok=(hit>=800 and false<=70)
    print('Quire',q,'positive and null controls:',hit,false,'calibrated',ok,flush=True)
    par=[]
    pairs=[]
    lines=[]
    for c in cases:
        sums=c['t']
        r=dict(quire=q,sheet=c['sheet'],paragraph=c['id'])
        k=c['k']
        for i in range(k):
            orig=c['rows'][3*i:3*i+3]
            lines.append(dict(**r,triple=i+1,first=orig[0]['locus'],third=orig[2]['locus'],
                ZL=sums[i,0],IT=sums[i,1],ZL_last=c['y'][i,0],IT_last=c['y'][i,1],
                ZL_adjust=c['delta'][i,0],IT_adjust=c['delta'][i,1]))
        for i,l in itertools.combinations(range(k),2):
            pairs.append(dict(**r,a=i+1,b=l+1,match_ZL=int(sums[i,0]==sums[l,0]),
                              match_IT=int(sums[i,1]==sums[l,1])))
        full=c['draw'][0]
        par.append(dict(**r,k=k,pairs=math.comb(k,2),orders=len(full),
                  ZL=int(full[0,0]),IT=int(full[0,1]),sum_ZL=int(full[:,0].sum()),
                  sum_IT=int(full[:,1].sum())))
    summary,by_sheet,hist=[],[],[]
    for j,e in enumerate(E):
        for sheet in sorted(set(x['sheet'] for x in par)):
            lines0=[x for x in par if x['sheet']==sheet]
            by_sheet.append(dict(quire=q,edition=e,sheet=sheet,paragraphs=len(lines0),
                triples=sum(x['k'] for x in lines0),pairs=sum(x['pairs'] for x in lines0),
                ties=sum(x[e] for x in lines0),
                expected=format(sum(x['sum_'+e]/x['orders'] for x in lines0),'.8f')))
        tail=ref[j]
        t=sum(x[e] for x in par)
        assert t==sum(x['match_'+e] for x in pairs)
        assert t<=len(pairs) and 0<tail[t]<=denom
        ev=sum(x['sum_'+e]*(denom//x['orders']) for x in par)
        assert sum(tail[1:])==ev
        for k,(val,nxt) in enumerate(zip(tail,tail[1:]+[0],strict=True)):
            hist.append(dict(quire=q,edition=e,ties=k,weight=val-nxt,tail=val,n=denom))
        summary.append(dict(quire=q,edition=e,paragraphs=n,triples=len(lines),pairs=len(pairs),
                           positives=hit,negatives=false,calibrated=int(ok),equal=t,
                           expected=format(ev/denom,'.8f'),tail=tail[t],permutations=denom,
                           p=format(tail[t]/denom,'.10f'),maximum=len(tail)-1,min_tail=tail[-1],
                           significant=int(tail[t]*20<=denom)))
    return controls,lines,pairs,par,by_sheet,hist,summary

if __name__=='__main__':
    objects=[run(q,tables(q)) for q in ('M','T')]
    for k,name in enumerate(['other_power','triples','pairs','paragraphs','sheets','histogram','other']):
        write(name,itertools.chain.from_iterable(obj[k] for obj in objects))
    print(read('other'))

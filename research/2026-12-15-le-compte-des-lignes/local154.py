"""Exhaustive gap-order experiment. All ranks use the weak tail, even with ties."""
import itertools, math, statistics
from collections import Counter
from fractions import Fraction
import numpy as np
from data154 import PROFILE, UNITS, read, write

ALL=sorted(set(itertools.permutations(PROFILE)))
FULL=np.asarray(ALL,dtype=np.int32)
FIRST=FULL[:,0]==3
N=len(ALL)
ACTUAL=ALL.index(PROFILE)
WHICH=[('all',np.arange(N)),('first3',np.flatnonzero(FIRST))]
assert N==1512 and FIRST.sum()==840
NSTATS=2*2*len(UNITS)
LABELS=list(itertools.product(['before','after'],['equal','distance'],UNITS))
J=[(0,9),(1,10)]  # undelayed ZL and IT, either metric (then max across editions)
assert [[LABELS[i] for i in pair] for pair in J]==[
    [('before','equal',e),('before','distance',e)] for e in ('ZL','IT')]
TARGET=1000

def design():
    """Precompute same-size pairs. Only the first gap length changes under shift."""
    out=[]
    for shift in (0,1):
        lengths=FULL.copy()
        lengths[:,0]+=shift
        ends=lengths.cumsum(axis=1)
        assert (ends[:,-1]==28+shift).all()
        left,right=np.triu_indices(9,1)
        a,b=np.nonzero(lengths[:,left]==lengths[:,right])
        den=np.bincount(a)
        scale=math.lcm(*map(int,np.unique(den)))
        assert (scale%den==0).all()
        out.append((ends,a,left[b],right[b],np.cumsum(den)-den,den,scale))
    return out

PLAN=design()

def score(lines):
    """Return [series,36,1512], small is good. Common integer scale per score."""
    x=np.cumsum(lines,axis=-1,dtype=np.int32)
    parts=[]
    for ends,row,l,r,start,den,scale in PLAN:
        y=x[:,:,ends-1]
        sums=y.copy()
        sums[:,:,:,1:]-=y[:,:,:,:-1]
        dif=np.abs(sums[:,:,row,l]-sums[:,:,row,r])
        eq=np.add.reduceat((dif==0).astype(np.int32),start,axis=-1,dtype=np.int32)
        ab=np.add.reduceat(dif,start,axis=-1,dtype=np.int32)
        mul=(scale//den).astype(np.int32)
        parts.extend([-eq*mul,ab*mul])
    return np.concatenate(parts,axis=1)

def ranks(a):
    """Rank of the last tie, not average rank. Use right tails of ties exactly."""
    n=a.shape[-1]
    order=np.argsort(a,axis=-1)
    s=np.take_along_axis(a,order,axis=-1)
    v=np.arange(1,n+1,dtype=np.int32)
    z=np.broadcast_to(v,s.shape).copy()
    z[...,:-1][s[...,:-1]==s[...,1:]]=n
    z=np.minimum.accumulate(z[...,::-1],axis=-1)[...,::-1]
    res=np.empty_like(z)
    np.put_along_axis(res,order,z,axis=-1)
    return res

def rank_all(a):
    rank=ranks(a)
    best=rank.min(axis=1)
    # In each series count how many placements have any test this extreme.
    lookup=np.stack([np.cumsum(np.bincount(s,minlength=a.shape[-1]+1)) for s in best])
    adj=lookup[np.arange(len(a))[:,None,None],rank]
    gate=np.maximum(*(np.minimum(adj[:,i,:],adj[:,j,:]) for i,j in J))
    return rank,adj,gate

def matrix():
    return np.array([[int(x[unit]) for x in read('page')] for unit in UNITS],dtype=np.int32)

def positive(rng,source,idx,noisy):
    # Entire line vectors permuted together. Only EVA columns are intervened on.
    lines=source[:,np.r_[rng.permutation(28),28]].copy()
    ends=FULL[idx].cumsum()
    base=lines[:2].copy()
    for size in (2,3):
        stop=ends[FULL[idx]==size]
        x=np.array([base[:,j-size:j].sum(axis=1) for j in stop])
        target=np.sort(x,axis=0)[(len(x)-1)//2]
        delta=target-x
        if noisy:delta[rng.integers(len(x))]+=rng.choice([-1,1])
        lines[:2,stop-1]+=delta.T.astype(lines.dtype)
    assert (lines>0).all() and (np.ptp(lines[:2,:28],axis=-1)>0).all()
    return lines,abs(lines[:2]-base)

def calibration(source):
    rng=np.random.default_rng(154012)
    rows=[]
    for noisy in (0,1):
        batch=5
        for t in range(0,TARGET,batch):
            ids=rng.choice(WHICH[1][1],size=batch)
            examples=[positive(rng,source,i,noisy) for i in ids]
            a=score(np.stack([s for s,d in examples]))
            real=a[np.arange(batch),:,ids]
            # Five triples and two doubles: 11 matching pairs if perfect,
            # 6 matching, total distance 5 after the two single-step shifts.
            assert (real[:,[0,1]]==(-6 if noisy else -11)).all()
            assert (real[:,[9,10]]==(5 if noisy else 0)).all()
            if not noisy:assert (real[:,[0,1,9,10]]==a.min(-1)[:,[0,1,9,10]]).all()
            rows0=[]
            for j,(_,d) in enumerate(examples):
                rows0.append(dict(noisy=noisy,trial=t+j+1,order=''.join(map(str,ALL[ids[j]])),
                                  max_edit=int(d.max()),total_edit=int(d.sum()),
                                  changed_cells=int((d>0).sum())))
            for name,s in WHICH:
                v=a[:,:,s]
                _,adj,gate=rank_all(v)
                for j,h in enumerate(ids):
                    i=np.searchsorted(s,h)
                    assert s[i]==h
                    b=adj[j,:,i]
                    rows0[j].update({name+'_ZL':min(b[0],b[9]),name+'_IT':min(b[1],b[10]),
                                  name+'_gate':int(gate[j,i]*20<=len(s)),
                                  name+'_tied_EVA':int((v[j,[0,1,9,10]]==
                                        real[j,[0,1,9,10],None]).all(axis=0).sum())})
            for r in rows0:r['pass_both']=r['all_gate']*r['first3_gate']
            rows.extend(rows0)
        print('local control',noisy,sum(r['pass_both'] for r in rows if r['noisy']==noisy),
              'of',TARGET,flush=True)
    write('local_power',rows)

def second(lines):
    """Independent slow check. Generate orders by locating the 4, 5 and two 2s.
    Use slices and fractions, then use dictionaries for tied ranks."""
    found={}
    for four,five in itertools.permutations(range(9),2):
        for twos in itertools.combinations(sorted(set(range(9))-{four,five}),2):
            key=tuple(4 if i==four else 5 if i==five else 2 if i in twos else 3 for i in range(9))
            rec=[]
            for shift in (0,1):
                sizes=(key[0]+shift,)+key[1:]
                vals=[[],[]]
                for vec in lines:
                    by={}
                    i=0
                    for size in sizes:
                        by.setdefault(size,[]).append(sum(vec[i:i+size]))
                        i+=size
                    err=[abs(a-b) for v in by.values() for a,b in itertools.combinations(v,2)]
                    vals[0].append(Fraction(-err.count(0),len(err)))
                    vals[1].append(Fraction(sum(err),len(err)))
                rec+=vals[0]+vals[1]
            found[key]=rec
    assert sorted(found)==ALL
    return found

def check(a,ind,raw,adj,found):
    floor=np.full(len(ind),len(ind),int)
    for j in range(NSTATS):
        v=[found[ALL[i]][j] for i in ind]
        assert all(Fraction(int(x),PLAN[j//18][-1])==val for x,val in zip(a[j],v,strict=True))
        order={e:k for k,e in enumerate(sorted(v),1)}
        other=np.array([order[t] for t in v])
        assert np.array_equal(other,raw[j])
        floor=np.minimum(floor,other)
    cdf=[sum(h<=i for h in floor) for i in range(len(ind)+1)]
    assert np.array_equal(np.asarray(cdf)[raw],adj)

def boundaries(i):
    return set(FULL[i].cumsum()[:-1].tolist())

def evaluate(source):
    found=second(source.tolist())
    a=score(source[None,:,:])
    detail,orders,summary,edges=[],[],[],[]
    for name,s in WHICH:
        u=a[:,:,s]
        obs=int(np.searchsorted(s,ACTUAL))
        R,A,G=rank_all(u)
        raw,adj,gate=R[0],A[0],G[0]
        check(u[0],s,raw,adj,found)
        assert s[obs]==ACTUAL and gate[obs]==max(min(adj[i,obs] for i in j) for j in J)
        v=raw.min(axis=0)
        winner=adj.min(axis=0)
        n=len(s)
        assert (winner*20<=n).sum()*20<=n
        assert (gate*20<=n).sum()*20<=n
        summary.append(dict(universe=name,n=n,min_raw=v[obs],family=winner[obs],
                          EVA_gate=gate[obs],family_accept=int((winner*20<=n).sum()),
                          EVA_accept=int((gate*20<=n).sum()),other_equal_best=int((v==v[obs]).sum())-1,
                          better_best=int((v<v[obs]).sum()),EVA_pass=int(gate[obs]*20<=n)))
        for j,(pos,metric,unit) in enumerate(LABELS):
            den=int(PLAN[j//18][-2][ACTUAL])
            num=abs(found[PROFILE][j])*den
            assert num.denominator==1
            vals=u[0,j]
            detail.append(dict(universe=name,position=pos,score=metric,unit=unit,stat_sum=int(num),
                  pairs=den,better=int((vals<vals[obs]).sum()),tied=int((vals==vals[obs]).sum()),
                  raw=raw[j,obs],adjusted=adj[j,obs],n=n,best_rank=int(raw[j].min()),
                  best_value=abs(min(found[ALL[k]][j] for k in s))))
        for i,h in enumerate(s):
            orders.append(dict(universe=name,order=''.join(map(str,ALL[h])),observed=int(h==ACTUAL),
                          shared=len(boundaries(h)&boundaries(ACTUAL)),best=v[i],family=winner[i],
                          gate=gate[i],ZL_equal=raw[0,i],IT_equal=raw[1,i],ZL_distance=raw[9,i],
                          IT_distance=raw[10,i],which=' '.join('/'.join(LABELS[k]) for k in
                            np.flatnonzero(raw[:,i]==v[i]))))
        for label,var in [('any_rank',v),('EVA_gate',gate)]+[
                (LABELS[k][2]+'_'+LABELS[k][1],raw[k]) for k in (0,1,9,10)]:
            for mode,cut in [('optimum',var.min()),('at_least_observed',var[obs])]:
                rivals=s[var<=cut]
                counts=Counter(b for h in rivals for b in boundaries(h))
                for b in range(1,28):
                    edges.append(dict(universe=name,metric=label,mode=mode,n=len(rivals),
                                      cut_after=b,observed=int(b in boundaries(ACTUAL)),
                                      support=counts[b],forced=int(counts[b]==len(rivals))))
    write('ranks',detail)
    write('orders',orders)
    write('local',summary)
    write('boundaries',edges)
    print(summary)

def prediction(source):
    pred=[]
    windows=[]
    rows=read('page')
    ends=FULL[ACTUAL].cumsum()
    for label,s in zip(UNITS[:2],source[:2],strict=True):
        sums={i+1:int(s[stop-3:stop].sum()) for i,stop in enumerate(ends) if PROFILE[i]==3}
        for i,total in sums.items():
            y,n=Counter(x for j,x in sums.items() if j!=i).most_common(1)[0]
            assert n>2
            pred.append(dict(unit=label,block=i,mode=y,votes=n,seen=total,correct=int(total==y)))
        for i in range(26):
            windows.append(dict(unit=label,first=rows[i]['locus'],last=rows[i+2]['locus'],
                                marked=int(i+3 in ends[FULL[ACTUAL]==3]),total=int(s[i:i+3].sum())))
    write('predictions',pred)
    write('windows',windows)

if __name__=='__main__':
    source=matrix()
    calibration(source)
    evaluate(source)
    prediction(source)

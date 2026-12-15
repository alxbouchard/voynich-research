"""Recover the exact simulations, keep losses, then remove the selection on outcomes."""
from data132 import *
import itertools
def checked():
    z=(LG/'scripts/eseries_test.py').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(z)).encode()+b'\0'+z).hexdigest()=='d960be52e55b58e6510b7cab39a51bfd2d5a710d'
    import eseries_test
    return eseries_test.full_decompose
def groups():
    source=pages('IT')
    m=metadata()
    ids=sorted(source)
    strata=[''.join(m[k].get(u,'?') for u in 'ILH') for k in ids]
    w=np.array([len(source[k]) for k in ids],float)
    return source,m,ids,np.array(strata),w
def exp(p,k,n,rng):
    if k==0:return np.zeros((n,len(p)),bool)
    if k==len(p):return np.ones((n,len(p)),bool)
    y=rng.exponential(size=(n,len(p)))/p
    return y<=np.partition(y,k-1,axis=1)[:,k-1,None]
def power():
    src,m,ids,g,w=groups()
    rng=np.random.default_rng(seed('series'))
    baseline=rng
    outcomes=[]
    for subset in ['all','stratified']:
        blocks=[w] if subset=='all' else [w[g==t] for t,n in Counter(g).most_common(3)]
        k=24//len(blocks)
        assert min(map(len,blocks))>=k*2
        for condition in ['independent','coupled','exact12']:
            if condition=='exact12':
                rng=np.random.default_rng(seed('exact12'+subset))
            elif subset=='stratified':
                rng=baseline
            hit=bad=0
            for i in range(1000):
                actual=0
                rep=np.zeros(999,int)
                ref=rep.copy()
                for weight in blocks:
                    a=exp(weight,k,1000,rng)
                    b=exp(weight,k,1000,rng)
                    if condition!='independent':
                        keep=rng.choice(np.flatnonzero(a[0]),size=k//2,replace=False)
                        reset=weight.copy()
                        reset[keep if condition=='coupled' else a[0]]=0
                        j=rng.choice(len(weight),size=k//2,replace=False,p=reset/reset.sum())
                        b[0]=False
                        b[0,keep]=True
                        b[0,j]=True
                    actual+=int(np.sum(a[0]&b[0]))
                    part=a[1:]&b[1:]
                    rep+=part.sum(axis=1)
                    ref+=part[:,a[0]|b[0]].sum(axis=1)
                if condition=='exact12':assert actual==12
                hit+=int((1+np.sum(rep>=actual))<50)
                bad+=int((1+np.sum(ref>=actual))<50)
            outcomes.append(dict(model=subset,strata=' '.join(str(len(z)) for z in blocks),test=condition,
                                 experiments=1000,selected_only=bad,all_pages=hit,
                                 pass_gate=hit<=70 if condition=='independent' else hit>=800))
            print(outcomes[-1],flush=True)
    iv.write_csv(OUT/'series_power.csv',outcomes)
def families(src,ids):
    counts=Counter(w for p in src for w in src[p])
    split=checked()
    choices=defaultdict(dict)
    for w in counts:
        t=split(w)
        if t:
            key=t[:4]+t[5:]
            assert t[4] not in choices[key]
            choices[key][t[4]]=w
    sort=sorted(choices,key=lambda v:-sum(counts[w] for w in choices[v].values()))
    for key in sort:
        vals={k:w for k,w in choices[key].items() if counts[w]>=10}
        if len(vals)>1:
            yield vals
def holm(tab,name):
    rows=[r for r in tab if r[name]!='']
    last=0.
    for i,r in enumerate(sorted(rows,key=lambda d:d[name])):
        last=max(last,min(1.,r[name]*(len(rows)-i)))
        r['adj_'+name]=round(last,8)
def whole():
    src,m,ids,g,w=groups()
    subset={p:set(q) for p,q in src.items()}
    by={k:np.flatnonzero(g==k) for k in sorted(set(g))}
    assert len(ids)==225
    oracle=np.random.default_rng(42)
    probs=w/w.sum()
    report=[]
    order=defaultdict(lambda:[0,0,0])
    for i,members in enumerate(families(src,ids)):
        labels=list(members)
        idx=np.array([[z in subset[p] for p in ids] for z in members.values()])
        occupied=idx.any(axis=0)
        observed=int(np.sum(idx.sum(axis=0)>1))
        if 'e' in labels and 'ee' in labels:
            u,v=[labels.index(k) for k in ['e','ee']]
            two=int((idx[u]&idx[v]).sum())
        else:two=''
        legacy=[]
        fixed=[]
        for _ in range(1000):
            occ=np.zeros(len(w),np.int16)
            for n in idx.sum(axis=1):
                occ[oracle.choice(len(w),size=n,replace=False,p=probs)]+=1
            ok=occ>1
            fixed.append(np.count_nonzero(ok))
            legacy.append(np.count_nonzero(ok & occupied))
            assert fixed[-1]>=legacy[-1]
        rng=np.random.default_rng(seed('family'+str(i)))
        ns=9999
        more_rng=np.random.default_rng(seed('resolution'+str(i)))
        am=np.zeros(19999,int)
        sm=am.copy()
        for pos in range(0,len(am),500):
            nn=min(500,len(am)-pos)
            freq=np.zeros((nn,len(w)),np.int16)
            for n in idx.sum(axis=1):
                freq+=exp(w,n,nn,more_rng)
            common=freq>=2
            am[pos:pos+nn]=common.sum(axis=1)
            sm[pos:pos+nn]=common[:,occupied].sum(axis=1)
        assert np.all(sm<=am)
        strat=np.zeros(ns,int)
        pair=np.zeros(ns,int)
        for z,steps in by.items():
            sizes=idx[:,steps].sum(axis=1)
            if (sizes>0).sum()<2:continue
            recon=[exp(w[steps],n,ns,rng) for n in sizes]
            strat+=(np.sum(recon,axis=0)>1).sum(axis=1)
            if two!='':
                pair+=(recon[u]&recon[v]).sum(axis=1)
        r=dict(number=i+1,forms=' '.join(members.values()),pages=' '.join(map(str,idx.sum(axis=1))),
               union=int(occupied.sum()),observed=observed)
        for key,d in [('selected',legacy),('all',fixed),('restricted',sm),('whole',am),('matched',strat),('e_ee',pair)]:
            o=observed if key!='e_ee' else two
            r['exp_'+key]=round(float(np.mean(d)),5) if o!='' else ''
            r['above_'+key]=int((np.array(d)>=o).sum()) if o!='' else ''
            r['p_'+key]=round((1+int((np.array(d)>=o).sum()))/(1+len(d)),9) if o!='' else ''
            r['adj_p_'+key]=''
        r['obs_e_ee']=two
        assert r['p_selected']<=r['p_all']
        report.append(r)
        ranks={v:len(k) for k,v in members.items()}
        for p,v in src.items():
            y=[ranks[z] for z in v if z in ranks]
            for a,b in itertools.combinations(y,2):
                order[p][0 if a<b else 1 if a>b else 2]+=1
    assert len(report)==97 and sum(d['p_selected']<.05 for d in report)==72
    sums=[]
    for key in ['selected','all','restricted','whole','matched','e_ee']:
        val='p_'+key
        holm(report,val)
        study=[q for q in report if q[val]!='']
        ratios=[q['obs_e_ee' if key=='e_ee' else 'observed']/q['exp_'+key] for q in study if q['exp_'+key]>0]
        sums.append(dict(scheme=key,families=len(study),raw=sum(q[val]<.05 for q in study),
                         corrected=sum(q['adj_'+val]<.05 for q in study),usable_ratio=len(ratios),
                         median=round(float(np.median(ratios)),5)))
    iv.write_csv(OUT/'series.csv',report)
    iv.write_csv(OUT/'summary_series.csv',sums)
    print(sums,flush=True)
    ordrows=[]
    for p,(lo,hi,tied) in sorted(order.items()):
        ordrows.append(dict(page=p,sheet=m[p]['Q']+m[p]['B'],lang=m[p].get('L','?'),up=lo,down=hi,tied=tied))
    iv.write_csv(OUT/'orders.csv',ordrows)
    results=[]
    for lang in ['all','A','B','?']:
        inc=0
        dec=0
        votes=Counter()
        for q in ordrows:
            if lang=='all' or q['lang']==lang:
                votes[q['sheet']]+=q['up']-q['down']
                inc+=q['up']
                dec+=q['down']
        rng=np.random.default_rng(seed('pairing'+lang))
        truth=inc-dec
        s=np.array(list(votes.values()))
        p=(1+np.sum(np.abs(rng.choice([-1,1],(99999,len(s)))@s)>=abs(truth)))/100000
        results.append(dict(lang=lang,total=inc+dec,up=inc,down=dec,rank=round(truth/(inc+dec),7),sheets=len(s),
                          positive=int(np.sum(s>0)),negative=int(np.sum(s<0)),p=float(p)))
    iv.write_csv(OUT/'order_summary.csv',results)
    print(results,flush=True)
if __name__=='__main__':
    if sys.argv[1:]==['control']:power()
    elif sys.argv[1:]==['test']:whole()
    else:raise ValueError('control or test')

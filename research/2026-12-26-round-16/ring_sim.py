"""R16 E. Paired ordinal scores and independent circular shifts. No network."""
from inputs import OUT, json, sys, table
import numpy as np
from scipy.stats import rankdata

RINGS={'f71r':[(3,10),(4,5)],'f71v':[(1,10),(2,5)],'f72r1':[(3,10),(4,5)],
       'f72r3':[(2,11),(3,7)],'f72v3':[(1,18),(2,12)],'f72v2':[(1,18),(2,12)],
       'f73r':[(2,16),(3,10)],'f73v':[(2,16),(3,10)]}
COUNTS={f'{p}-{i}':n for p,r in RINGS.items() for i,n in r}


def norm(m):
    # Missing ranked values become 0 AFTER standardizing on observed entries.
    r=rankdata(m,axis=-1,method='average',nan_policy='omit')
    valid=np.isfinite(r)
    def avg(x):
        return np.nansum(x,axis=-1,keepdims=True)/np.maximum(1,valid.sum(axis=-1,keepdims=True))
    r=r-avg(r)
    return np.nan_to_num(r/np.maximum(np.sqrt(avg(r*r)),1.e-12))


def shift(dist,a,b,draws,rng):
    # Each array has a leading batch dimension, one row per book.
    nb=len(next(iter(dist.values())))
    res=np.zeros((nb,draws+1,2))
    x2=np.zeros((nb,1,1))
    y2=np.zeros((nb,1,2))
    for key,values in dist.items():
        n=values.shape[-1]
        x=norm(values)
        y=norm(np.stack([a[key],b[key]],axis=1))
        x2+=(x*x).sum(axis=-1)[:,None,None]
        y2+=(y*y).sum(axis=-1)[:,None,:]
        # roll to the right by k. Each rater shares the same k.
        dots=np.stack([np.einsum('bi,bdi->bd',np.roll(x,-k,axis=-1),y) for k in range(n)],axis=1)
        choices=rng.integers(n,size=(nb,draws+1))
        choices[:,0]=0
        res+=dots[np.arange(nb)[:,None],choices,:]
    res/=np.maximum(np.sqrt(x2*y2),1e-12)
    return res[:,0,:],(res>=res[:,:1,:]-1.e-12).mean(axis=1)


def simulate(struct,actual=False,save=True):
    rng=np.random.default_rng(162604+int(actual)*10)
    size=1000
    lines=[]
    for tag,corr,memory,moved in [('independent',0,0,0),('smooth',0,.78,0),
                                   ('off_one',.60,0,1),('moderate',.30,0,0),('strong',.60,0,0)]:
        dist={};a={};b={}
        for j,(key,mask) in enumerate(struct.items()):
            n=len(mask)
            def rnd():
                return rng.normal(size=(size,n))
            def smooth(x):
                return (x+memory*(np.roll(x,1,1)+np.roll(x,-1,1)))/np.sqrt(1+2*memory**2)
            geom=smooth(rnd())
            raw=np.exp(.25*geom)
            # head error SD = 4% of one average angular spacing, differences correlated.
            err=.04*rnd()
            dist[key]=np.maximum(.05,raw/raw.mean(axis=1,keepdims=True)+np.roll(err,-1,1)-err)
            u=corr*np.roll(geom,moved,1)+np.sqrt(1-corr**2)*smooth(rnd())
            level=6.1+.8*(j%2==0)+rng.normal(0,.6,(size,1))
            word=np.clip(np.rint(level+1.65*u),2,14)
            skip=np.broadcast_to(~np.asarray(mask,dtype=bool),word.shape) if actual else rng.random(word.shape)<.10
            def edition():
                v=word+rng.choice([-1,0,1],size=word.shape,p=[.12,.76,.12])
                return np.where(skip,np.nan,v)
            a[key]=edition();b[key]=edition()
        sc,p=shift(dist,a,b,999,rng)
        ok=((sc>=.22)&(p<=.01)).all(axis=1)
        out={'case':tag,'pass':int(ok.sum()),'n':size,'q05':np.quantile(sc,.05,axis=0).round(8).tolist(),
             'median':np.median(sc,axis=0).round(8).tolist(),'q95':np.quantile(sc,.95,axis=0).round(8).tolist()}
        lines.append(out)
    gate=(lines[-1]['pass']>=800 and max(i['pass'] for i in lines[:3])<=30)
    result={'rings':len(struct),'n':sum(map(len,struct.values())),'scenarios':lines,'gate':gate}
    if save:
        (OUT/('space_actual_calibration.json' if actual else 'space_calibration.json')).write_text(
              json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    print(simulate({k:[True]*n for k,n in COUNTS.items()}))

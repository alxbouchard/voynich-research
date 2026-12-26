"""R16. Coordinates only. No text model; subscript 0 is the left side."""
import numpy as np
from itertools import product
from pathlib import Path
from collections import defaultdict,Counter
import json, os, csv
from inputs import OUT,table,rows,sha
EPS=1.0e-12
def folder(): return Path(os.environ['R16_IMAGES'])
def dump(f,obj):
    (OUT/f).write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8')

def triple(y,height=None):
    """y shape (...,side,row). Eligibility does not select the sign of the residual."""
    y=np.asarray(y,dtype=np.float64)
    if y.shape[-2:]!=(2,3):raise ValueError(y.shape)
    a,b,c=y[...,0],y[...,1],y[...,2]
    m=(a+c)*.5; h=(c-a)*.5
    with np.errstate(invalid='ignore',divide='ignore'):
        d=(b-m)/h
    v=np.clip(d*10.,-1.,1.)
    valid=np.all(np.isfinite(y),axis=(-1,-2))&np.all((a<b)&(b<c),axis=-1)
    if height is not None:
        z=np.asarray(height)[...,None]
        valid &= np.all((h>=.008*z)&(h<=.060*z),axis=-1)
    small=np.all(np.abs(d)<=.4,axis=-1)
    close=np.ones_like(small)
    for sl,sr in product((-1,1),repeat=2):
        L=m[...,0]+sl*(b[...,0]-m[...,0]); R=m[...,1]+sr*(b[...,1]-m[...,1])
        dist=np.abs(L-R)
        for bound in (a,c):
            close &= (dist<np.abs(L-bound[...,1])) & (dist<np.abs(R-bound[...,0]))
    keep=valid&small&close
    return dict(ordered=valid,small=small,close=close,keep=keep,dl=d[...,0],dr=d[...,1],product=v[...,0]*v[...,1])

def result(rows_by_unit,*,resamples=20000):
    units=sorted(k for k,v in rows_by_unit.items() if len(v)>0)
    if not units:return dict(n=0,units=0,score=None,p=None)
    X=np.array([np.mean(rows_by_unit[k]) for k in units],dtype=float)
    vals=np.concatenate([rows_by_unit[k] for k in units]); n=len(units)
    s=float(X.mean())
    if n<=18:
        labels=np.arange(2**n,dtype=np.int64)
        dist=np.zeros_like(labels,dtype=float)
        for bit,x in enumerate(X):
            dist+=x*(1-2*((labels>>bit)&1))
        p=float(np.mean(dist/n>=s-EPS)); test='exact'; N=2**n
    else:
        N=199999; gen=np.random.default_rng(161226)
        w=gen.integers(0,2,size=(N,n),dtype=np.int8)*2-1
        p=float((1+np.count_nonzero((w@X)/n>=s-EPS))/(N+1));test='monte_carlo_plus_one'
    gen=np.random.default_rng(161227)
    boot=X[gen.integers(n,size=(resamples,n))].mean(axis=1)
    return dict(n=len(vals), units=n,score=s,p=p,signs=N,test=test,
                positive=int(np.sum(vals>0)),negative=int(np.sum(vals<0)),ties=int(np.sum(vals==0)),
                percentiles_95=np.quantile(boot,[.025,.975]).tolist(),
                values={str(k):[len(rows_by_unit[k]),float(m)] for k,m in zip(units,X)})

def describe(t):
    return dict(ordered=int(t['ordered']),small=int(t['small']),close=int(t['close']),keep=int(t['keep']),
                dl=round(float(t['dl']),9),dr=round(float(t['dr']),9),product=round(float(t['product']),9))

def gate_file(f):
    p=OUT/f
    return p.is_file() and json.loads(p.read_text())['passed'] is True

def ink_center(rect):
    """Input grayscale crop. Local contrast after clipping the extremes.
    Each occupied column supplies one vote shared between its strokes."""
    v=rect.astype(float)
    if not v.size: return float('nan')
    lo,hi=np.percentile(v,[5,80])
    if hi-lo<5: return float('nan')
    mass=np.minimum(np.maximum((hi-v)/(hi-lo)-.42,0.),.58)
    width=mass.sum(axis=0); valid=width>0
    if not valid.any():return float('nan')
    profile=(mass[:,valid]/width[valid]).sum(axis=1)
    t=np.cumsum(profile); half=t[-1]/2
    return (float(t.searchsorted(half-1e-10))+float(t.searchsorted(half+1e-10)))/2

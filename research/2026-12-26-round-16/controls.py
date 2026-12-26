"""Frozen positive/negative controls. No Voynich inputs are read."""
import struct,zlib,re,math
from statistics import median
import numpy as np
from geometry import OUT,folder,dump,describe,table,sha,result,triple,Counter,defaultdict,EPS
RAMUZ='cab5a2abd06e666ccd79029da014785630e2b9547e8d1f7409f299a9448c8933'

def ramuz_annotations():
    # File format follows study 91, re-parsed for x,y,w,h only. No extracted files.
    f=folder()/'favre.gt.zipfrag'
    if sha(f)!=RAMUZ:raise ValueError('Unexpected CFRAMUZ fragment')
    data=f.read_bytes(); index=0; pages={}
    while index<len(data):
        sig,_,flags,alg,_,_,crc,zsize,size,ns,ex=struct.unpack_from('<4sHHHHHIIIHH',data,index)
        index+=30
        if sig!=b'PK\x03\x04' or flags or alg!=8 or not 0<zsize<=size<50000:raise ValueError('header')
        name=data[index:index+ns].decode()
        idx=re.fullmatch(r'Ramuz_transcriptions/la_mort_du_grand_favre/GT_with_transcription/IS5337_2_005_00(4[12]\d)\.png\.txt',name)
        if not idx:raise ValueError('name')
        key=int(idx[1]); index+=ns+ex
        buf=zlib.decompress(data[index:index+zsize],-15); index+=zsize
        if zlib.crc32(buf)!=crc or len(buf)!=size or key in pages:raise ValueError('consistency')
        byline=defaultdict(list)
        for part in buf.decode().splitlines()[1:]:
            if not part.strip(): continue
            r=re.fullmatch(r'ID: \d+ x: (\d+) y: (\d+) w: (\d+) h: (\d+) wn: \d+ ln: (\d+) c: ?(.*)',part)
            if not r:raise ValueError('format')
            x,y,w,h,ln=map(int,r.groups()[:5])
            if any(t.isalpha() for t in r[6]) and w>0 and h>0:byline[ln].append((x,x+w,y+h/2))
        pages[key]=byline
    if sorted(pages)!=list(range(417,427)):raise ValueError('pages')
    return pages

def known():
    sample=ramuz_annotations()
    scores=defaultdict(list); derived=[]
    for page,lines in sorted(sample.items()):
        boxes=[b for line in lines.values() for b in line]
        middle=(min(b[0] for b in boxes)+max(b[1] for b in boxes))*.5
        kept={}
        for ln,words in lines.items():
            left=sorted([b for b in words if b[1]<=middle],key=lambda b:b[1])[-2:]
            right=sorted([b for b in words if b[0]>=middle])[:2]
            if len(left)==len(right)==2:
                kept[ln]=[median(t[2] for t in side) for side in [left,right]]
        for ln in sorted(kept):
            if not (ln-1 in kept and ln+1 in kept):continue
            pts=np.array([kept[i] for i in [ln-1,ln,ln+1]]).T
            t=triple(pts)
            derived.append(dict(page=page,central=ln,**describe(t)))
            if t['keep']:scores[page].append(float(t['product']))
    table(OUT/'ramuz.csv',derived)
    z=result(scores)
    z.update(candidates=len(derived),source_sha256=RAMUZ,
             passed=z['units']>=7 and z['n']>=40 and z['score']>0 and z['p']<=.05)
    dump('ramuz.json',z)
    print({k:v for k,v in z.items() if k!='values'})

def simulate(rng,mode,sizes,draws=1000):
    n=sum(sizes)
    # Shape book, triplet, side. Same signed irregularity only in the shared arm.
    shape=(draws,n,2)
    start=rng.normal(0,18 if mode=='offset' else 9,shape)
    step=100+rng.normal(0,6 if mode=='offset' else 3,shape)
    error=rng.normal(0,4,shape+(3,)); own=rng.normal(0,6,shape)
    common=rng.normal(0,9,(draws,n,1 if mode=='shared' else 2))
    grid=start[...,None]+step[...,None]*np.arange(3,dtype=float)
    grid[...,1]+=common
    pos=grid+error
    pos[...,1]+=own
    if mode=='shared':
        # Fill the same coordinates in a distinct temporal order, then view only the final page.
        cols=np.empty_like(pos)
        for side in (0,1):
            for i in (0,1,2):
                cols[...,side,i]=grid[...,side,i]+error[...,side,i]
                if i==1:cols[...,side,i]+=own[...,side]
        if not np.array_equal(cols,pos):raise ArithmeticError('guide equivalence')
    if mode=='rounded':pos=np.rint(pos/5)*5.
    t=triple(pos)
    # Empty units are omitted. Zero padding cancels from both sides of a sign test.
    bounds=np.cumsum([0]+list(sizes))[:-1]
    counts=np.add.reduceat(t['keep'].astype(int),bounds,axis=1)
    sums=np.add.reduceat(np.where(t['keep'],t['product'],0.),bounds,axis=1)
    X=sums/np.maximum(counts,1)
    observed=X.sum(axis=1); used=(counts>0).sum(axis=1)
    score=observed/np.maximum(used,1)
    # Independent Monte Carlo vectors per batch of 50 books.
    pp=[]
    for i in range(0,draws,50):
        signs=2*rng.integers(0,2,(9999,len(sizes)),dtype=np.int8)-1
        sims=(signs.astype(float)@X[i:i+50].T)
        pp.extend(((sims>=observed[i:i+50]-EPS*used[i:i+50]).sum(axis=0)+1)/10000)
    positives=(score>0)&(np.array(pp)<=.01)
    return dict(scen=mode,n=draws,detected=int(positives.sum()),min_units=int(used.min()),
                median_triplets=float(np.median(counts.sum(axis=1))),q05_q50_q95=np.quantile(score,[.05,.50,.95]).tolist(),
                same_result_if_one_column_after_another_on_common_guides=True if mode=='shared' else None),score,pp,counts.sum(axis=1)

def controls():
    rng=np.random.default_rng(161228)
    data=[];reports=[]
    for name in ['independent','offset','rounded','shared']:
        r,s,p,n=simulate(rng,name,[4]*20)
        data.extend(dict(scen=name,book=j+1,n=int(n[j]),score=round(float(s[j]),10),p=round(float(p[j]),4)) for j in range(len(s)))
        r['passed']=r['detected']>=800 if name=='shared' else r['detected']<=25
        print(r);reports.append(r)
    table(OUT/'simulation.csv',data)
    dump('simulation.json',dict(seed=161228,scenarios=reports,passed=all(r['passed'] for r in reports)))
if __name__=='__main__':
    known()
    controls()

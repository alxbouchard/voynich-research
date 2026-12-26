"""Register opposite faces with the centre withheld. Full-resolution normalised coordinates."""
from functools import lru_cache
from itertools import combinations
import math, os
from pathlib import Path
import sys
import cv2 as cv
import numpy as np
from inputs import rows,table,OUT,sha,HERE
from geometry import dump

cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
CAT={r['item']:r for file in ['images','additional','zodiac','astronomy'] for r in rows(OUT/(file+'.csv'))}
SIDE=1875
SCALE=2
HALF=54
OFFSETS=[(0,0),(90,-70),(-90,70)]

def to_ref(k,xy):
    return (np.array(xy,dtype=float)+.5)*(SIDE*SCALE/int(CAT[k]['height']))-.5

def native(k,xy):
    return (np.array(xy,dtype=float)+.5)*(int(CAT[k]['height'])/(SIDE*SCALE))-.5

def read(k):
    rec=CAT[k]
    path=Path(os.environ['R16_IMAGES'])/(k+'.jpg')
    if sha(path)!=rec['sha256']: raise ValueError('unexpected image '+k)
    a=cv.imread(str(path),cv.IMREAD_GRAYSCALE)
    if a.shape!=(int(rec['height']),int(rec['width'])): raise ValueError('shape '+k)
    return a

@lru_cache(maxsize=5)
def signal(k):
    a=read(k)
    g=cv.resize(a,None,fx=SIDE/a.shape[0],fy=SIDE/a.shape[0],interpolation=cv.INTER_AREA).astype(np.float32)
    d=cv.GaussianBlur(g,(0,0),5)-g
    signal=np.tanh(1.4*d/np.sqrt(cv.GaussianBlur(d*d,(0,0),5)+2))
    # Exclude the black surround from recto patches. No prior on ink pattern.
    return signal, g<31

def offsets():
    for i in range(-4,5):
        for j in range(-4,5):
            if max(abs(i),abs(j))>=2 and i*i+j*j<=19:
                yield 220*i,220*j

def tiles(a,b,ca,cb,allowed=None):
    # Return all tiles and their single best peak for each start window.
    A,black=signal(a)
    rawB,_=signal(b)
    B=rawB.copy()
    # Black out a square at the uncorrected prior, never at the true target.
    # A constant zero here is the mean after contrast normalisation.
    u0,v0=np.rint((cb-.5)/2).astype(int)
    B[max(0,v0-120):v0+121,max(0,u0-120):u0+121]=0
    h=HALF
    records=[[] for _ in OFFSETS]
    for i,(dx,dy) in enumerate(offsets()):
        x,y=np.rint((ca+[dx,dy]-.5)/2).astype(int)
        if x<h or y<h or x+h>A.shape[1] or y+h>A.shape[0]:continue
        if black[y-h:y+h,x-h:x+h].mean()>.04: continue
        da=np.array([2*x-.5,2*y-.5])-ca
        if allowed is not None and not allowed('recto',ca+da):continue
        q=np.ascontiguousarray(A[y-h:y+h,x-h:x+h][:,::-1])
        u,v=np.rint((cb+da*[-1,1]+.5)/2).astype(int)
        jx,jy=220,155
        x0,y0=max(0,u-h-jx),max(0,v-h-jy)
        x1,y1=min(B.shape[1],u+h+jx),min(B.shape[0],v+h+jy)
        if x1-x0<2*h+10 or y1-y0<2*h+10:continue
        M=cv.matchTemplate(B[y0:y1,x0:x1],q,cv.TM_CCOEFF_NORMED)
        for trial,(su,sv) in enumerate(OFFSETS):
            xx0=max(0,u+su//2-175-h-x0)
            yy0=max(0,v+sv//2-120-h-y0)
            xx1=min(M.shape[1],u+su//2+175-h-x0+1)
            yy1=min(M.shape[0],v+sv//2+120-h-y0+1)
            if xx1-xx0<10 or yy1-yy0<10:continue
            _,peak,_,(px,py)=cv.minMaxLoc(M[yy0:yy1,xx0:xx1])
            target=np.array([2*(px+xx0+x0+h)-.5,2*(py+yy0+y0+h)-.5])
            if allowed is not None and not allowed('verso',target):continue
            records[trial].append([*da,*target,float(peak),i])
    return records

def fit(tiles):
    # Each pair of sufficiently far-apart tiles proposes one rotation, scale and shift.
    if len(tiles)<8: return {'ok':False,'tried':len(tiles),'inliers':0},[]
    mat=np.array(tiles,dtype=float)
    src=-mat[:,0]+1j*mat[:,1]; dst=mat[:,2]+1j*mat[:,3]
    i,j=np.triu_indices(len(tiles),1)
    ok=abs(src[i]-src[j])>=440
    i,j=i[ok],j[ok]
    slope=(dst[i]-dst[j])/(src[i]-src[j])
    ok=(abs(abs(slope)-1)<=.085)&(abs(np.angle(slope))<=.08)
    delta=dst[i[ok]]-slope[ok]*src[i[ok]]
    slope=slope[ok]
    if not len(delta):return {'ok':False,'tried':len(tiles),'inliers':0},[]
    err=abs(slope[:,None]*src+delta[:,None]-dst)
    values=(err<=12).sum(axis=1)+.3*np.maximum(0,1-err/12).mean(axis=1)
    members=err[np.argmax(values)]<=12
    for lim in [12,10,10]:
        if members.sum()<3: break
        src0=src[members];dst0=dst[members]
        coef=np.vdot(src0-src0.mean(),dst0-dst0.mean())/(abs(src0-src0.mean())**2).sum()
        anchor=dst0.mean()-coef*src0.mean()
        miss=abs(coef*src+anchor-dst)
        members=miss<=lim
    if members.sum()<3:return {'ok':False,'tried':len(tiles),'inliers':int(members.sum())},[]
    q=mat[members]
    # Skip axis-adjacent centres for the orientation check.
    strict=set(2*int(x>0)+int(y>0) for x,y in q[:,:2] if abs(x)>5 and abs(y)>5)
    balance=bool((q[:,:2].min(axis=0)<-180).all() and (q[:,:2].max(axis=0)>180).all())
    med=float(np.median(miss[members]))
    accepted=bool(len(q)>=8 and len(strict)>=3 and balance and med<=6 and
                  abs(abs(coef)-1)<=.085 and abs(np.angle(coef))<=.08)
    result=dict(ok=accepted,tried=len(tiles),inliers=len(q),sectors=len(strict),balanced=balance,
                median=round(med,3),x=round(float(anchor.real),3),y=round(float(anchor.imag),3),
                k=round(float(coef.real),7),l=round(float(coef.imag),7))
    selected=[(int(row[5]),*np.round(row[:4],3),round(float(row[4]),5),round(float(d),3))
              for row,d in zip(q,miss[members])]
    return result,selected

def register(a,b,ca,cb,allowed=None):
    guesses=tiles(a,b,ca,cb,allowed)
    fits=[fit(group) for group in guesses]
    records=[r[0] for r in fits]
    close=all('x' in r for r in records)
    spread=None
    if close:
        spread=max(math.hypot(o['x']-t['x'],o['y']-t['y']) for o,t in combinations(records,2))
    ok=bool(all(r['ok'] for r in records) and close and spread<=10)
    return dict(accepted=ok,spread=None if spread is None else round(spread,3),
                solutions=records),fits[0][1]

def controls(which):
    cases=[r for r in rows(HERE/'apertures.csv') if r['role']==which]
    checks=[]
    for r in cases:
        f='f'+r['leaf']
        a=f+'r'
        ca=to_ref(a,[r['recto_x'],r['recto_y']])
        cb=np.array([2800-ca[0],ca[1]])
        for s in cases:
            b='f'+s['leaf']+'v'
            model,_=register(a,b,ca,cb)
            true=(s==r)
            dist=None
            if true and model['accepted']:
                ref=to_ref(b,[r['verso_x'],r['verso_y']])
                pred=model['solutions'][0]
                dist=round(math.hypot(*(ref-[pred['x'],pred['y']])),3)
            checks.append(dict(a=a,b=b,paired=true,accepted=model['accepted'],distance=dist,
                               inliers=[t['inliers'] for t in model['solutions']],spread=model['spread'],
                               median=model['solutions'][0].get('median')))
            if true or model['accepted']:print(checks[-1],flush=True)
    errors=[r['distance'] for r in checks if r['paired'] and r['accepted']]
    n_bad=sum(not r['paired'] and r['accepted'] for r in checks)
    close=sum(e<=15 for e in errors)
    passed=bool(which=='check' and len(cases)==6 and close>=5 and max(errors,default=0)<=25 and n_bad==0)
    dump('reg_'+which+'.json',dict(cases=checks,accepted_pairs=len(errors),correct_15=close,
         negatives=len(cases)*(len(cases)-1),incorrectly_accepted=n_bad,gate=passed if which=='check' else None))
    print('correct',close,'wrong',n_bad,'role',which,flush=True)
if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('development','check'):raise SystemExit('development | check')
    controls(sys.argv[1])

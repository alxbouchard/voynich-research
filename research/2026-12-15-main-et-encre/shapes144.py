"""Shape-only three-block comparison for preregistered candidates."""
from pathlib import Path
import csv, hashlib
from collections import Counter,defaultdict
import numpy as np
import cv2
cv2.setNumThreads(1)
if not __debug__: raise RuntimeError('assertions are required')
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
def checked(file,sha):
    data=file.read_bytes()
    assert hashlib.sha256(data).hexdigest()==sha,file
    return data
def write(name,rows):
    rows=list(rows)
    OUT.mkdir(exist_ok=True)
    with (OUT/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def read(name):
    with (OUT/(name+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))

def contrast(a):
    flat=np.sort(a.ravel())
    return float(flat[len(flat)*9//10])-float(flat[len(flat)//10])
def shape(a):
    """Photometric normalization followed by density and signed gradient pooling."""
    flat=np.sort(a.ravel())
    bg=float(flat[len(flat)*9//10])
    dark=float(flat[len(flat)//10])
    if bg-dark<12: return None
    f=np.clip((bg-a.astype(np.float32))/(bg-dark),0,1)
    f=cv2.resize(f,(24,24),interpolation=cv2.INTER_LINEAR)
    f=cv2.GaussianBlur(f,(5,5),.9)
    dx=cv2.Sobel(f,cv2.CV_32F,1,0,ksize=3)
    dy=cv2.Sobel(f,cv2.CV_32F,0,1,ksize=3)
    a=dx+dy
    b=dx-dy
    planes=np.stack((dx,dy,a*.70710678,b*.70710678))
    polar=np.maximum(np.concatenate((planes,-planes)),0)
    # The relative magnitudes depend on shape only. No box sizes are supplied.
    channels=np.concatenate((2*f[None,:,:],polar))
    out=channels.reshape(9,6,4,6,4).mean(axis=(2,4),dtype=np.float64).ravel()
    norm=float(np.linalg.norm(out))
    return out/norm if norm else None

def reference(groups):
    """Average within a sheet or writer, then across sheets with equal weight."""
    tmp=defaultdict(list)
    for group in groups:
        for name,values in group.items():
            if len(values):tmp[name].append(np.mean(values,axis=0))
    return {name:np.mean(rows,axis=0) for name,rows in tmp.items()}
def axis(g,h):
    return {z:((g[z]+h[z])*.5,2*(h[z]-g[z])/np.sum((h[z]-g[z])**2))
            for z in sorted(set(g)&set(h)) if np.sum((g[z]-h[z])**2)>1.e-13}
def projected(group,ax):
    return {z:float(np.dot(np.mean(group[z],axis=0)-center,d))
            for z,(center,d) in ax.items() if z in group and len(group[z])>=2}
def decision(scores,sign):
    if not scores:return 'short'
    g,m,d=[v*sign for v in scores]
    if g<=-.15 and d>=.15 and abs(m)>=.15:return '12' if m>0 else '18'
    return 'none'
def compare(g,m,d):
    cols=tuple(sorted(set(g)&set(m)&set(d)))
    if len(cols)<6: return cols,None
    scores=tuple(sum(min(2.,max(-2.,r[z])) for z in cols)/len(cols) for r in (g,m,d))
    return cols,scores
def unpack(out):
    if not out:return dict(G='',M='',D='')
    return {n:round(val,6) for n,val in zip('GMD',out)}
def judge(g,m,d):
    cols,vals=compare(g,m,d)
    fwd=decision(vals,1)
    rev=decision(vals,-1)
    return dict(classes=len(cols),**unpack(vals),forward=fwd,reverse=rev,
                alert=int(fwd.isdigit() or rev.isdigit()))
def invariance():
    r=np.random.default_rng(144)
    data=[{str(i):list(r.normal(size=(3,32))) for i in range(9)} for j in range(3)]
    a,b=map(lambda d:reference([d]),data[:2])
    x=projected(data[2],axis(a,b))
    y=projected(data[2],axis(b,a))
    z=projected({t:(v+v if t=='1' else v) for t,v in data[2].items()},axis(a,b))
    assert all(abs(x[j]+y[j])<1.e-10 and abs(x[j]-z[j])<1.e-10 for j in x)
    p=np.zeros((31,33),dtype='uint8')
    cv2.circle(p,(16,15),11,1,4)
    assert np.max(np.abs(shape(220-180*p)-shape(185-60*p)))<1.e-12
    assert contrast(220-180*p)==180 and contrast(185-60*p)==60
    assert decision((-.15,.15,.15),+1)=='12'
    assert decision((.15,.15,-.15),-1)=='18'
    assert decision((-.14,.15,.15),+1)=='none'
    assert decision((-.20,0,.20),+1)=='none'
    assert judge(x,x,x)['alert']==0
    short=judge({},x,x)
    assert short['forward']=='short' and not short['alert']

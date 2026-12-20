"""Test the high part of an initial at a fixed left edge. No character recognition.
Foreground detection, placement and sensitivity use the same path in all arms.
"""
from dataclasses import dataclass
import cv2
import numpy as np
from sites import RADIUS as R

SIZE=2*R+1
SHAPE=(SIZE,SIZE)

def component(binimg,area=10):
    n,tbl,stats,_=cv2.connectedComponentsWithStats(binimg.astype(np.uint8))
    ok=stats[:,4]>=area
    ok[0]=False
    return ok[tbl]

def prep(bgr):
    gray=cv2.cvtColor(bgr,cv2.COLOR_BGR2GRAY)
    g=cv2.GaussianBlur(gray,(5,5),1.1)
    pale=float(np.percentile(g,80))
    # Pigment and darker pen strokes are foreground. Keep the actual colour mask.
    color=cv2.GaussianBlur(bgr,(5,5),1.1).astype(np.int16)
    b,g0,r=np.moveaxis(color,2,0)
    stain=((g0-r>=7)|(b-r>=7)|(r-g0>=38)|((g0-b>41)&(r-g0<10)))
    def fg(delta):
        return component((g<=pale-delta)|stain,10)
    return fg(34),fg(25)

def local_mask(page,key,first=False):
    pts=page.ink(key,first)-np.array(page.base[key][:2])+R
    pts=pts[(pts>=0).all(1)&(pts<SIZE).all(1)]
    a=np.zeros(SHAPE,np.uint8)
    a[pts[:,1],pts[:,0]]=1
    return a

def upper(page,donor,h):
    # A native pixel stays a pixel. No rotation or scaling. Donor and target
    # share coordinates relative to left edge and baseline.
    a=local_mask(page,donor,True)
    a[int(R-round(h))+1:]=0
    return a>0

def dilate(a,n):
    return cv2.dilate(a.astype('uint8'),np.ones((2*n+1,2*n+1),'uint8'))>0

@dataclass
class Frame:
    bgr: np.ndarray
    assigned: np.ndarray
    foreground: np.ndarray
    strict: np.ndarray

def frame(page,wid,extra=None):
    a=page.crop(wid)
    erased=local_mask(page,wid)
    if extra is not None:
        extra(a,erased)
    ink,strict=prep(a)
    return Frame(a,erased,ink,strict)

def every_offset(mask,obs,dx=4,dy=6):
    """Overlap count at every integer offset, in native scan pixels."""
    y,x=np.where(mask)
    l,r=int(x.min()),int(x.max())+1
    t,b=int(y.min()),int(y.max())+1
    assert l>=dx and t>=dy and r+dx<=mask.shape[1] and b+dy<=mask.shape[0]
    v=cv2.matchTemplate(obs[t-dy:b+dy,l-dx:r+dx].astype("uint8"),
                       mask[t:b,l:r].astype("uint8"),cv2.TM_CCORR)
    assert np.max(np.abs(v-np.rint(v)))<.02
    return np.rint(v).astype(int)

def tallies(mask,frame):
    f=frame
    n=int(mask.sum())
    clean=f.foreground & ~dilate(f.assigned,2)
    tight=f.strict & ~dilate(f.assigned,1)
    grid=every_offset(mask,clean)
    b=every_offset(mask,tight)
    c=every_offset(mask,f.strict)
    return {'n':n,'nominal':int(grid[6,4]),'worst':int(grid.max()),'best':int(grid.min()),
            'strict':int(b.max()),'raw':int(c.max()),'raw0':int(c[6,4]),
            'sweep':int(np.sum(clean&envelope(mask)))}

def state(t):
    if t['sweep']==0:
        return 'free'
    if t['best']>=max(12,.025*t['n']):
        return 'contact'
    return 'uncertain'

def combine(ts):
    if not ts:
        return 'excluded'
    if all(state(t)=='free' for t in ts):
        return 'free'
    if all(state(t)=='contact' for t in ts):
        return 'contact'
    return 'uncertain'

def envelope(mask,dx=4,dy=6):
    footprint=np.ones((2*dy+1,2*dx+1),np.uint8)
    return cv2.dilate(mask.astype(np.uint8),footprint)>0

def extra_checks(mask,f,h):
    e=envelope(mask)
    tight=f.strict & ~dilate(f.assigned,1)
    core=f.foreground & ~dilate(f.assigned,2)
    head=e.copy()
    head[int(R-round(1.65*h))+1:]=False
    return dict(sweep_n=int(e.sum()),sweep=int(np.sum(core&e)),
        sweep_strict=int(np.sum(tight&e)),
        wide=int(np.sum(core&envelope(mask,6,9))),
        raw_n=int(np.sum(head)),raw_head=int(np.sum(head&f.strict)))

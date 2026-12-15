"""Image audit. Ignore all vertical hints for tall letters. Coordinates in 24ths of the local low body."""
import sys
from itertools import combinations
import numpy as np
import cv2
from sites146 import read,save,checked,YALE,MAPSHA,tab,defaultdict,io,zipfile,sha
cv2.setNumThreads(1)

def loadsmall(selected):
    lines={r['loc'] for r in selected}
    result=defaultdict(list)
    with zipfile.ZipFile(io.BytesIO(checked(YALE/'allen-glyph-map.zip',MAPSHA))) as z:
        for t in tab(z,'letters'):
            name=t['word_id'].rsplit('.w',1)[0]
            if name not in lines or t['eva'] not in {'o','e','a','i','c','h'}:continue
            x,y,X,Y=(int(t[k]) for k in ['x0','y0','x1','y1'])
            if 10<=Y-y<=45 and 5<=X-x<=63:
                result[name].append(((x+X-1)/2,Y-1,Y-y))
    return result

def refit(points):
    slopes=[(b-v)/(a-u) for (a,b,_),(u,v,_) in combinations(points,2) if abs(a-u)>=60]
    slope=float(np.clip(np.median(slopes),-.18,.18)) if slopes else 0.
    base=float(np.median([y-x*slope for x,y,_ in points]))
    return slope,base

def origin(r,bodies):
    x=float(r['x'])-.5
    items=sorted([(u-x,v,h) for u,v,h in bodies[r['loc']] if abs(u-x)<650],key=lambda z:abs(z[0]))[:14]
    if len(items)<3:return
    s,b=refit(items)
    good=[q for q in items if abs(q[1]-b-s*q[0])<=15]
    if len(good)>=3:
        items=good
        s,b=refit(items)
    h=float(np.median([z[2] for z in items]))
    err=np.median([abs(v-u*s-b) for u,v,_ in items])
    extra=max(min(u for u,_,_ in items),-max(u for u,_,_ in items),0.)
    if 12<=h<=37 and err<=.29*h and extra<=10*h:
        return x,b,s,h

C=60
X,Y=np.meshgrid(np.arange(-C,C+1),np.arange(134))
def patch(gray,param,horiz=1.,vert=1.):
    x,b,s,h=param
    dx=X*h/(24*horiz)
    u=x+dx
    v=b+s*dx-Y*h/(24*vert)
    # Reflect possible edge pixels to keep the same window size.
    return cv2.remap(gray,u.astype('f'),v.astype('f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)

GRID=np.arange(-42,43)
H=np.arange(10,38)
A=np.arange(-.35,.351,.05)
Z=np.rint(GRID[:,None,None]+C+A[None,:,None]*(H[None,None,:]-24)).astype(int)
L,R=np.triu_indices(len(GRID),k=8)
MASK=(R-L<=40)&(np.abs(GRID[L]+GRID[R])<=51)
L,R=L[MASK],R[MASK]
STD=np.arange(0,122)
FRACTIONS=np.linspace(.28,.72,7)
def bridge(a):
    a=cv2.GaussianBlur(a.astype('f'),(5,5),.92)
    dark,light=np.percentile(a[:55],[3,83])
    if light-dark<14:return
    ink=np.clip((light-a)/float(light-dark),0.,1.)
    # Window and aim depend only on the low bodies, never on ink onsets above.
    m=ink[H,Z].mean(axis=2)-.12*abs(A[None,:])
    j=m.argmax(axis=1)
    d=m[np.arange(len(j)),j]
    valley=np.minimum.reduce([d[(L+R)//2+i] for i in [-1,0,1]])
    score=d[L]+d[R]-.70*valley-.0045*abs(GRID[L]+GRID[R])-.26*abs(A[j[L]]-A[j[R]])
    m0=score.argmax()
    left,right=L[m0],R[m0]
    if min(d[left],d[right])<.35 or score[m0]<.66:return
    slopes=[A[j[u]] for u in (left,right)]
    # Avoid extrapolating independent axes beyond their observed common portion.
    s=np.mean(slopes)
    axes=np.array([GRID[u]+C+(STD-24)*s for u in (left,right)])
    center=np.rint(axes[0,:,None]*(1-FRACTIONS)+axes[1,:,None]*FRACTIONS).astype(int)
    cross=ink[STD[:,None],np.clip(center,0,2*C)]
    join=.75*cross.mean(1)+.25*cross.min(1)
    along=ink[STD[None,:,None],np.clip(axes.round().astype(int)[:,:,None]+np.arange(-3,4),0,2*C)].max(2)
    smooth=np.convolve(join,[.2,.6,.2],mode='same')
    heights=np.arange(26,108)
    previous=np.clip(heights[:,None]+np.arange(-12,-3),0,len(STD)-1)
    support=along[:,previous].mean(axis=2).min(0)
    valley2=join[previous].mean(1)
    credibility=smooth[heights]+.40*support-.36*valley2-.0029*heights
    best=credibility.argmax()
    level=heights[best]
    if smooth[level]<.34 or support[best]<.28:return
    v=np.maximum(0,smooth-.22)*(abs(STD-level)<=4)
    height=float(v@STD/v.sum())
    return (height, float(axes[0,level]-C),float(axes[1,level]-C))

def simulated(rng):
    # An image in low-body coordinates. Axis rows increase upwards.
    a=np.zeros((134,121),np.uint8)
    gap=rng.integers(13,27)
    x=C+int(rng.integers(-12,10))-gap//2
    ht=int(rng.integers(35,66))
    sl=rng.uniform(-.20,.20)
    width=int(rng.integers(2,6))
    def pt(i,j):return (int(round(i+j*sl)),int(j))
    def stroke(u,v):cv2.line(a,u,v,255,width,cv2.LINE_AA)
    for i in [x,x+gap]:
        stroke(pt(i,rng.integers(0,6)),pt(i,ht+9))
    stroke(pt(x,ht),pt(x+gap,ht))
    cv2.ellipse(a,pt(x+gap+7,ht+9),(7,9),12,0,360,235,width,cv2.LINE_AA)
    if rng.random()<.5:cv2.ellipse(a,pt(x-7,ht+9),(7,9),0,0,360,220,width,cv2.LINE_AA)
    for i in [x-18,x+gap+19]:cv2.ellipse(a,pt(i,12),(10,9),0,0,360,210,width,cv2.LINE_AA)
    a=np.clip(rng.uniform(186,228)-a.astype(float)*rng.uniform(.23,.60)+rng.normal(0,9,a.shape),0,255).astype('uint8')
    extra=a.copy()
    cv2.line(extra,(C-45,ht+28),(C+39,ht+23),75,4,cv2.LINE_AA)
    for j in range(3):
        u=int(rng.integers(C-28,C+28))
        cv2.line(extra,(u,ht+35),(u-6,ht+int(rng.integers(5,18))),80,3,cv2.LINE_AA)
    extra[ht+15:]=np.clip(extra[ht+15:].astype(float)+rng.normal(0,16,extra[ht+15:].shape),0,255)
    def warp(hx,hy):
        return cv2.remap(a,(C+X/hx).astype('f'),(Y/hy).astype('f'),cv2.INTER_LINEAR)
    return ht,[a,warp(1.,1.2),warp(1.2,1.),extra]
def ratio(u,v):
    if u and v:return f'{v[0]/u[0]:.8f}'
    return ''
def assess(rows,synthetic=False):
    assert len(rows)>=100
    items=[]
    for cond in ['stretch','width']+(['above'] if synthetic else []):
        r=[float(t[cond]) for t in rows if t[cond]!='']
        v=np.median(r) if r else 0.
        k=sum(t>1. for t in r)
        ok=(1.12<=v<=1.28 and k>=(.85 if synthetic else .75)*len(rows)) if cond=='stretch' else (.95<v<1.05)
        items.append(dict(source='constructed' if synthetic else 'photograph',condition=cond,N=len(rows),
                          paired=len(r),increased=k,median=f'{v:.8f}',ok=int(ok)))
    return items
def create():
    rng=np.random.default_rng(146005)
    rows=[]
    for i in range(400):
        ht,f=simulated(rng)
        a,b,c,d=map(bridge,f)
        rows.append(dict(id=i+1,known=ht,measured=f'{a[0]:.8f}' if a else '',
                         stretch=ratio(a,b),width=ratio(a,c),above=ratio(a,d)))
    save('synthetic_bridges',rows)
    print(assess(rows,True))
if __name__=='__main__':create()

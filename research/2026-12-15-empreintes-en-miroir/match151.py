"""Retrieve a candidate surface from the expected mirror image of a localized painted patch."""
from common151 import *
import math
def blur(a,s):
    return cv2.GaussianBlur(a,(0,0),s,borderType=cv2.BORDER_REPLICATE)
def patch(a):
    r,g,b=a.astype('int16').transpose(2,0,1)
    hit=((r<127)&(g<139)&(g>=r-7)&(b>r-14)&(b>=g-13)&(b>=42)).astype('uint8')
    nb,cls,st,_=cv2.connectedComponentsWithStats(hit)
    keep=st[:,-1]>=80
    keep[0]=False
    return keep[cls].astype(np.float32)
def stencil(a):
    u=np.pad(np.fliplr(patch(a)),32)
    smooth=blur(u,4.0)
    outline=blur((smooth>.17).astype('float32'),3.7)
    core=np.abs(2*(outline-.5))
    ring=1-core
    T=ring+.20*outline
    T=blur(T,2.6)
    T=T[::2,::2]
    T-=T.mean()
    return T
def pale(a):
    g=a.astype('float32').mean(2)
    base=blur(g,14)
    residual=base-blur(g,2.8)
    return np.clip(residual,-15,24)
def find(im,src,side,rect,T):
    x,y,w,h=rect
    xv=int(INDEX[src]['width']) if src.endswith('v') else im.width
    cx=xv+60-(x+w/2)
    cy=y+h/2+(-22 if src.endswith('v') else 22)
    h2,w2=T.shape
    x0=max(0,int(cx)-w2-180)
    x1=min(im.width,int(cx)+w2+180)
    y0=max(0,int(cy)-h2-154)
    y1=min(im.height,int(cy)+h2+154)
    if x1-x0<2*w2 or y1-y0<2*h2:return -1,-1,-1
    img=region(im,(x0,y0,x1-x0,y1-y0))
    z=pale(img)[::2,::2].copy()
    scale=cv2.boxFilter(z**2, cv2.CV_32F,(w2,h2),anchor=(0,0))
    t=cv2.matchTemplate(z,T,cv2.TM_CCORR)
    s=t/np.sqrt((scale[:t.shape[0],:t.shape[1]]+1.6**2)*T.size*np.sum(T**2))
    xmid=x0+w2+np.arange(t.shape[1])*2
    valid=(xmid>=95+w/2) if side=='r' else (xmid<=im.width-95-w/2)
    s[:,~valid]=-1
    _,best,_,(ix,iy)=cv2.minMaxLoc(s)
    return best,x0+2*ix+w2,y0+2*iy+h2

def groups(kind):
    return read(D/(kind+'.csv'))
def test(source_rows,phase,fold=False):
    queries=[]
    for row in source_rows:
        source=row['source']
        rect=tuple(int(row[t]) for t in ['x','y','w','h'])
        a=region(photo(source),rect)
        T=stencil(a)
        assert np.sum(patch(a))>200 and np.sum(T**2)>1
        queries.append((row,rect,T))
    records=[]
    surfaces=[]
    for page in FRONTS+BACKS:
        if fold and int(page[1:-1])>47:continue
        relevant=[j for j in queries if j[0]['source'][-1]!=page[-1]]
        if not relevant:continue
        im=photo(page)
        surfaces.append(page)
        for row,rect,T in relevant:
            score,a,b=find(im,row['source'],page[-1],rect,T)
            records.append(dict(id=row['id'],source=row['source'],candidate=page,score=fmt(score),x=a,y=b))
    write(phase+'_scores',records)
    return records,surfaces
def stats(rows,records,threshold=0):
    z=[]
    for r in rows:
        rr=sorted([x for x in records if x['id']==r['id']],key=lambda t:-float(t['score']))
        good=next(t for t in rr if t['candidate']==r['target'])
        other=next(t for t in rr if t!=good)
        rank=1+sum(float(t['score'])>=float(good['score']) for t in rr if t!=good)
        centers=[list(map(int,c.split())) for c in r['centres'].split('|') if c]
        err=min((math.hypot(float(good['x'])-x,float(good['y'])-y) for x,y in centers),default=float('inf'))
        size=math.sqrt(int(r['w'])*int(r['h']))
        top_size=float(good['score'])*size
        other_size=float(other['score'])*size
        ok=int(rank==1 and err<=50 and top_size>=threshold)
        z.append(dict(id=r['id'],source=r['source'],target=r['target'],n=len(rr),rank=rank,
               score=good['score'],x=good['x'],y=good['y'],err=fmt(err),nearest=other['candidate'],
               other_score=other['score'],scaled=fmt(top_size),other_scaled=fmt(other_size),
               accept=ok,bad_accept=int(other_size>=threshold)))
    return z
if __name__=='__main__':
    dev=groups('dev')
    data,surfaces=test(dev,'pilot',True)
    pil=stats(dev,data,52)
    write('pilot',pil)
    for row in pil:print(row)

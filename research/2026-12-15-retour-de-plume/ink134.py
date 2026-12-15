"""Evaluate a geometric tail measure against human masks. Never crop or export page images."""
from context134 import *
import cv2 as cv
from itertools import groupby
cv.setNumThreads(1)

def span(x,y):
    lo,hi=np.percentile(y,[1,99])
    if hi-lo<10: return None
    top=x[y<=lo+.35*(hi-lo)]
    bottom=x[y>=lo+.67*(hi-lo)]
    if min(len(top),len(bottom))<5: return None
    return round(float(np.median(bottom)-np.percentile(top,5)),3)

def sense(frame,box):
    x0,y0,x1,y1=map(int,box)
    a,b=max(x0-5,x1-117,0),max(y0-8,y1-94,0)
    roi=frame[b:y1+8,a:x1+6]
    if roi.size<50: return []
    g=cv.GaussianBlur(roi,(3,3),.78)
    dark,light=np.percentile(g,[3,80])
    if light-dark<20: return []
    votes=[]
    for fraction in (.36,.47,.58):
        th=float(light-fraction*(light-dark))
        mask=cv.morphologyEx((g<th).astype(np.uint8),cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(3,3)))
        n,label,stats,_=cv.connectedComponentsWithStats(mask,8)
        queue=[]
        for idx in range(1,n):
            xx,yy,w,h,area=map(int,stats[idx])
            dx=x1-(a+xx+w)
            dy=y1-(b+yy+h)
            if area<55 or not 17<=w<=110 or not 22<=h<=92: continue
            if not -6<=dx<=18 or not -8<=dy<=25: continue
            quality=abs(dx)+.4*abs(dy)+.1*max(0,35-h)
            queue.append((quality,idx))
        if queue:
            _,best=min(queue)
            ry,rx=np.where(label==best)
            vote=span(rx,ry)
            if vote is not None: votes.append(vote)
    return votes
def one(img,box,truth):
    votes=sense(img,box)
    take=len(votes)>=2 and max(votes)-min(votes)<=12
    p=float(np.median(votes)) if take else None
    return dict(x0=box[0],y0=box[1],x1=box[2],y1=box[3],truth=truth,votes=" ".join(map(str,votes)),
                estimate=p,error=round(p-truth,4) if take and truth is not None else None)
def ranks(values):
    ar=np.array(values)
    return (ar[:,None]>ar[None,:]).sum(axis=1)+.5*(ar[:,None]==ar[None,:]).sum(axis=1)
def evaluate(rows):
    ok=[r for r in rows if r["error"] is not None]
    errors=[abs(r["error"]) for r in ok]
    good=sum(e<=8 for e in errors)
    a,b=map(ranks,([r["estimate"] for r in ok],[r["truth"] for r in ok]))
    rho=round(float(np.corrcoef(a,b)[0,1]),7) if len(ok)>2 and min(np.ptp(a),np.ptp(b)) else 0.
    return dict(total=len(rows),returned=len(ok),reference_missing=sum(r["truth"] is None for r in rows),
                precise=good,coverage=len(ok)/len(rows),accuracy=good/max(1,len(ok)),
                rho=rho,mae=round(float(np.mean(errors)),4) if ok else None,
                passed=bool(len(ok)>=max(30,.75*len(rows)) and good>=.80*len(ok) and rho>=.70))
def synthetic(k):
    # Analytic stroke model. Separate masks represent paper, body strokes and a hooked final.
    r=np.random.default_rng(1340000+k)
    y,x=np.mgrid[0:112,0:224]
    h,w,s=r.uniform(34,62),r.uniform(24,66),r.uniform(-.21,.18)
    thickness=r.uniform(1.8,3.7)
    def stroke(pts,rad):
        ans=np.zeros_like(x,dtype=bool)
        for (a,b),(c,d) in zip(pts,pts[1:]):
            u=c-a
            v=d-b
            t=np.clip(((x-a)*u+(y-b)*v)/(u*u+v*v),0,1)
            ans|=(x-a-t*u)**2+(y-b-t*v)**2<=rad*rad
        return ans
    def point(u,v):
        return 183+u-s*v,88-v
    path=[point(-21,h*.36),point(-13,2),point(-7,2),point(-.6,h*.31),
          point(-1,h*.66),point(-w*.22,h*.95),point(-w*.64,h),point(-w,h*.88)]
    last=stroke(path,thickness)
    before=np.zeros_like(last)
    for j in range(int(r.integers(2,5))):
        p=-(35+j*int(r.integers(21,26)))
        before|=stroke([point(p-9,r.uniform(.33,.54)*h),point(p,r.uniform(-2,4))],thickness)
    if r.random()<.55:
        before|=stroke([point(-130,1),point(-126,h*.86),point(-115,h*.87),
                        point(-116,h*.57),point(-136,h*.34)],thickness)
    allink=last|before
    by,bx=np.where(allink)
    v,u=np.where(last)
    truth=span(u,v)
    box=(int(bx.min()),int(by.min()),int(bx.max()+1),int(by.max()+1))
    paper=r.uniform(170,223)+r.uniform(-12,12)*(x-112)/112+r.normal(0,7,x.shape)
    dark=r.uniform(42,114)
    img=np.clip(paper-allink*dark,0,255).astype(np.uint8)
    return dict(case=k,**one(img,box,truth))
def control():
    rows=[synthetic(k) for k in range(500)]
    response=evaluate(rows)
    iv.write_csv(OUT/"ink_checks.csv",rows)
    iv.dump(OUT/"ink_gate.json",response)
    print(response)
def target():
    assert json.loads((OUT/"ink_gate.json").read_text())["passed"]
    p=inventory()
    images,reg=archive("register")
    human=archive("traced")
    sites=sorted((reg[k]['image'],k) for k in human if re.search('aii?n$',reg[k]['eva']))
    assert len(sites)==51
    out=[]
    for name,group in groupby(sites,key=lambda v:v[0]):
        info=p[name]
        fn=Path(os.environ['YALE'])/(info['oid']+".jpg")
        if not fn.is_file(): fn=Path(os.environ['HUM'])/fn.name
        data=fn.read_bytes()
        assert sha256(data).hexdigest()==images[name]["sha256"]==info["sha256"]
        img=cv.imdecode(np.frombuffer(data,dtype=np.uint8),cv.IMREAD_GRAYSCALE)
        assert list(img.shape)==[int(info["height"]),int(info["width"])]
        for _,key in group:
            row=reg[key]
            assert row["trust"]=="owner-traced" and row["glyphs"][-1][0]=="n"
            y,x=np.divmod(np.array(human[key][-1]),img.shape[1])
            assert len(x)==row["glyphs"][-1][1]
            truth=span(x,y)
            out.append(dict(loc=key,image=name,oid=info['oid'],eva=row["eva"],**one(img,row["ink"],truth)))
    result=evaluate(out)
    iv.write_csv(OUT/"photographs.csv",out)
    iv.dump(OUT/"ink.json",result)
    print(result)
if __name__=="__main__":
    {"control":control,"target":target}[sys.argv[1]]()

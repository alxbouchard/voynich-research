"""Known-answer panels from online pen paths. Only the group identities are synthetic."""
from collections import defaultdict
from pathlib import Path
import csv,itertools,hashlib,os,random,zipfile
import numpy as np
from predict131 import infer,OUT,SHA,r
from boxes131 import match

def trajectories(data):
    lines=[]
    for line in data.decode('ascii').splitlines():
        if line=='START':
            lines.append([])
        elif ',' in line:
            x,y,_=line.split(',')
            lines[-1].append((float(x),-float(y)))
    return [np.array(v,dtype=float) for v in lines if v]

def trace(a):
    # Place the traced trajectory inside a 27 by 33 slot. Extremely narrow strokes
    # keep their narrower shape. No learned letter template, no class-specific rules.
    pts=np.concatenate(a)
    mid=(pts.max(0)+pts.min(0))*.5
    scale=np.array([22,28])/np.maximum(11.,np.ptp(pts,axis=0))
    scale=np.minimum(scale,1.75*scale.min())
    return [np.rint((z-mid)*scale+[13,16]).astype(np.int32) for z in a]

def design(keys,seed):
    rand=random.Random(seed)
    used=set()
    def fresh():
        while True:
            v=tuple(rand.choices(keys,k=4))
            if v not in used:
                used.add(v)
                return v
    for y in range(10):
        seq=[fresh() for _ in range(8)]
        i,j=sorted(rand.sample(range(8),2))
        for x,k in enumerate(seq):
            trial=rand.randrange(20)
            alt=(trial+rand.randint(1,19))%20
            if x==i:
                pair=(k,trial,alt)
            yield y,x,k,trial,pair if x==j else None

def page(paths,plan,condition):
    # Numerical rasterization of vector pen recordings. The local ground truth
    # is the bounding rectangle of the ink in the correct synthetic group.
    a=np.zeros((2450,1250),np.uint8)
    truth=[]
    for y,x,key,trial,pair in plan:
        if pair and condition!='unique':
            key,src,other=pair
            trial=src if condition=='same_trace' else other
        y0=771+y*50
        x0=51+x*146
        for h,s in enumerate(key):
            for line in paths[s][trial]:
                z=line+[x0+h*30,y0]
                r.cv.polylines(a,[z.astype(np.int32)],False,1,3)
        yy,xx=np.nonzero(a[y0:y0+34,x0:x0+118])
        b=[int(x0+xx.min()),int(y0+yy.min()),int(x0+xx.max()+1),int(y0+yy.max()+1)]
        truth.append((b,(y,x),key,trial))
    g=(225-148*a).astype(np.uint8)
    g=r.cv.GaussianBlur(g,(5,5),.8)
    return g,truth

def classify(found,truth):
    if not found:
        return 'abstain'
    keys=[match(z['box'],truth)[0] for z in found]
    if None in keys or keys[0][1]==keys[1][1]:
        return 'unmatched'
    if keys[0][1][0]!=keys[1][1][0]:
        return 'row'
    return 'exact' if keys[0][2]==keys[1][2] else 'different'

def main():
    assert r.digest(r.__file__)==SHA
    src=Path(os.environ['YALE'])/'strokes_evaluation.zip'
    assert r.digest(src)=='17185a39049e62d6e6a26070fa5c58e5ce7dbaff826a9f78595bdd7881d2070b'
    mapping=defaultdict(lambda:defaultdict(list))
    rows=[]
    with zipfile.ZipFile(src) as archive:
        for name in sorted(archive.namelist()):
            if not name.endswith('.txt'):
                continue
            _,alpha,k,_=name.split('/')
            mapping[alpha][k].append(trace(trajectories(archive.read(name))))
    assert len(mapping)==20
    for j,(alphabet,data) in enumerate(sorted(mapping.items())):
        assert all(len(v)==20 for v in data.values())
        plan=list(design(sorted(data),131711+j))
        for c in ['new_trace','same_trace','unique']:
            g,t=page(data,plan,c)
            assert len(set(q[2] for q in t))==(80 if c=='unique' else 70)
            z,_=infer(g)
            row=dict(alphabet=alphabet,condition=c,groups=z['groups'],lines=z['lines'],
                     prediction=classify(z['pair'],t),geometry=classify(z['geometry'],t),
                     score=z['score'],sha256=hashlib.sha256(g.tobytes()).hexdigest())
            rows.append(row)
    OUT.mkdir(exist_ok=True)
    with (OUT/'calibration.csv').open('w',newline='') as handle:
        w=csv.DictWriter(handle,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    for c in sorted({q['condition'] for q in rows}):
        print(c,*[Counter(q[k] for q in rows if q['condition']==c) for k in ['prediction','geometry']])
if __name__=='__main__':
    main()

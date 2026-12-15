"""Pixel-only stage. Run from the study folder after fetching the pinned JPEGs."""
from pathlib import Path
from collections import defaultdict
import sys, os, itertools, csv, math, json, hashlib
import recurrence as r

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'resultats'
SHA = '084416407de114b6559fdc63832d6b1cb31f614644c8a79130d576020e96ca81'

def metrics(a,b):
    return sum(t*abs(math.log(a[x]/b[x])) for x,t in [('width',1),('height',1),('area',.5)])

def rect(q):
    return dict(id=q['id'],box=q['box'],line=q['line'])

def compare(groups,top,p):
    byrow=defaultdict(list)
    for q in groups:
        byrow[q['line']].append(q)
    sizes=[]
    local=[]
    if top:
        a,b=[groups[int(j[1:])-1] for j in top['ids']]
        k=min(top['cuts'],key=lambda k:(abs(k-.22*p),k))
    for row,blocks in byrow.items():
        for x,y in itertools.combinations(blocks,2):
            cuts=set(x['cuts']).intersection(y['cuts'])
            if not cuts or x['box'][2]>y['box'][0]:
                continue
            sizes.append((metrics(x,y),x['id'],y['id'],x,y))
            if top and row==top['line'] and k in cuts and [x['id'],y['id']]!=top['ids']:
                local.append((metrics(x,a)+metrics(y,b),x['id'],y['id'],x,y))
    def pack(rows):
        if rows:
            return [rect(z) for z in min(rows)[3:]]
    return pack(sizes),pack(local)

def infer(g):
    meta,rr,rows,L,labels,s=r.detect(g)
    groups=r.candidates(meta,rows,L,labels,s)
    del L
    S=r.similarity(groups,meta['pitch'])
    ranked,_,cal=r.classify(groups,S,meta['pitch'],rows)
    top=ranked[0] if ranked else None
    ext=r.expand(top,groups,S,meta['pitch'],cal) if top else None
    geo,local=compare(groups,top,meta['pitch'])
    j=dict(shape=list(g.shape),pitch=meta['pitch'],lines=len(rows),groups=len(groups),
           ranked=len(ranked),pair=[rect(groups[int(i[1:])-1]) for i in top['ids']] if top else None,
           score=top['score'] if top else None,similarity=top['similarity'] if top else None,
           extension=[rect(q) for q in ext['core'] if q['id'] not in top['ids']] if ext else [],
           geometry=geo,local=local)
    return j,groups

def one(row):
    src=Path(os.environ['YALE'])/(row['oid']+'.jpg')
    assert r.digest(src)==row['sha256']
    g=r.cv.imread(str(src),r.cv.IMREAD_GRAYSCALE | r.cv.IMREAD_IGNORE_ORIENTATION)
    assert g.shape==(int(row['height']),int(row['width']))
    j,groups=infer(g)
    j['oid']=row['oid']
    # Optional temporary unlabelled coordinates only. Not used in the primary evaluation.
    if os.environ.get('ENCRE'):
        path=Path(os.environ['ENCRE'])/(row['oid']+'.json')
        keep=['id','line','box','width','height','area','cuts','body_y','confidence_boundary']
        path.write_text(json.dumps([{k:v[k] for k in keep} for v in groups],default=r.serial))
    return json.dumps(j,sort_keys=True,default=r.serial,separators=(',',':'),allow_nan=False)

if __name__=='__main__':
    assert r.digest(r.__file__)==SHA
    from concurrent.futures import ProcessPoolExecutor
    with (ROOT/'inventory.csv').open() as handle:
        roster=[q for q in csv.DictReader(handle) if q['subset'] in ('pilot','transfer')]
    assert len(roster)==180
    dest=OUT/'predictions.jsonl'
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=int(os.getenv('WORKERS','1'))) as pool,dest.open('w') as f:
        for i,res in enumerate(pool.map(one,roster)):
            print(res,file=f,flush=True)
            if (i+1)%15==0:
                print(i+1,'/',len(roster),flush=True)
    print(r.digest(dest),dest.name)

"""Cross-sheet paired context check. No use of ink or target lengths in the predictor."""
from collections import Counter,defaultdict
from dataclasses import dataclass
from pathlib import Path
from hashlib import sha256
import gzip,json,sys,csv,re,io,zipfile,random,os,unicodedata
import numpy as np
HERE=Path(__file__).resolve().parent
OUT=HERE/"resultats"
REF=HERE.parent/"2026-12-12-unites-de-lecture/references/allen-2026-11-22"
sys.path.insert(0,str(HERE.parent/"2026-12-12-initiales-masquees/src"))
import corpus as iv
if not __debug__: raise ValueError("turn on assertions")
def archive(f):
    file=REF/(f+".json.gz")
    assert sha256(file.read_bytes()).hexdigest()==dict(
        register="9db9364fcbf166c7720b25fcb2d1f9fde1e8709529d7fe3dbb989f1a3d61e5ab",
        traced="44ac00096f126d43a14ba81a84a8b0d6d4b5b664d9c6c5508b1b4adfb06bd0ec")[f]
    return json.load(gzip.open(file))
def inventory():
    return {t['page']:t for t in csv.DictReader((HERE.parent/'2026-12-15-encre-seule/inventory.csv').open())}
@dataclass(frozen=True)
class Centre:
    loc:str
    before:str
    after:str
@dataclass(frozen=True)
class Pair:
    block:str
    a:Centre
    b:Centre
def coded(c):
    return [c.before,c.after,c.before[:2],c.after[:2],c.before[-2:],c.after[-2:]]
def kmat(pairs):
    """Integer feature inner products, with held-out diagonal blocks set to zero."""
    x=np.array([coded(p.a)+coded(p.b) for p in pairs])
    h=np.array([p.block for p in pairs])
    other=h[:,None]!=h[None,:]
    g=np.zeros((len(pairs),len(pairs)),dtype=np.int16)
    for i in range(6):
        for j,u in [(i,-1),(i+6,1)]:
            for k,v in [(i,-1),(i+6,1)]:
                g+=(2 if i<2 else 1)*u*v*(x[:,j,None]==x[None,:,k])
        if i==1: words=(g*other).copy()
    return (g*other).astype(float),words.astype(float)
def raw_pairs(pairs,signs,just=False):
    output=[]
    for i,p in enumerate(pairs):
        tally=Counter()
        last=2 if just else 6
        for j,q in enumerate(pairs):
            if q.block==p.block: continue
            for mult,c in [(-1,q.a),(1,q.b)]:
                for k,s in enumerate(coded(c)[:last]):
                    tally[k,s]+=mult*signs[j]
        total=0
        for mult,c in [(-1,p.a),(1,p.b)]:
            for k,s in enumerate(coded(c)[:last]):
                total+=mult*signs[i]*(2 if k<2 else 1)*tally[k,s]
        output.append(total)
    return output
def points(values):
    return (values>0).sum(axis=-1)*2+(values==0).sum(axis=-1)
def test(pairs,seed):
    K,W=kmat(pairs)
    y=K.sum(axis=1)
    word=W.sum(axis=1)
    n=len(y)
    score=int(points(y))
    whole=int(points(word))
    rng=np.random.default_rng(seed)
    labels,ind=np.unique([p.block for p in pairs],return_inverse=True)
    def perm(j):
        extreme=0
        for _ in range(9):
            signs=(2*rng.integers(0,2,(1111,j))-1).astype(np.float64)
            if j!=n: signs=signs[:,ind]
            extreme+=int((points((signs@K)*signs)>=score).sum())
        return (extreme+1)/10000
    p=perm(n)
    q=perm(len(labels))
    ok=5*score>=6*n and 10*whole>=11*n and max(p,q)<=.025
    row=dict(blocks=len(labels),pairs=n,right=int((y>0).sum()),ties=int((y==0).sum()),wrong=int((y<0).sum()),
             accuracy=score/(2*n),whole=whole/(2*n),pairs_p=p,block_p=q,passed=bool(ok))
    return row,[(q.block,q.a.loc,q.b.loc,int(s),int(t)) for q,s,t in zip(pairs,y,word)]
def synthetic(n,inject):
    r=random.Random(13410+n)
    rows=[]
    for i in range(160):
        def term():
            return str(r.randrange(90))
        l,r1,u,v=term(),term(),term(),term()
        pick=r.randrange(2)
        if inject and pick:
            l,u="zeta","omicron"
        rows.append(Pair(str(i//8),Centre(str(i)+"a",l,r1),Centre(str(i)+"b",u,v)))
    return rows
def known():
    raw=(Path(os.environ['HUM'])/"meaningful.zip").read_bytes()
    assert sha256(raw).hexdigest()=="684edcf2a4e6abe08ce85b147c38d0e0dc5d48bd4d56cf81276c1251444342bd"
    z=zipfile.ZipFile(io.BytesIO(raw))
    for i,(name,t1,t2) in enumerate([("Modern - French - Literary","le","la"),
            ("Historical - Spanish - Literary","el","la"),("Modern - Italian - Literary","il","la")]):
        [path]=[p for p in z.namelist() if name in p]
        seq=re.findall(r"[^\W\d_]+",unicodedata.normalize("NFC",z.read(path).decode('utf-8-sig').lower()))
        pairs=[]
        left,right=[],[]
        # Consecutive non-overlapping batches, discard excess once a batch is full.
        for j in range(1,len(seq)-1):
            if seq[j] not in (t1,t2): continue
            (left if seq[j]==t1 else right).append(Centre(str(j),seq[j-1],seq[j+1]))
            if min(len(left),len(right))>=8:
                group=str(len(pairs)//8)
                pairs.extend(Pair(group,a,b) for a,b in zip(left,right))
                left,right=[],[]
                if len(pairs)==160: break
        assert len(pairs)==160
        yield path,pairs
def audit():
    from itertools import product
    ps=synthetic(1,True)[:4]+synthetic(2,True)[8:12]
    K,W=kmat(ps)
    for signs in product([1,-1],repeat=len(ps)):
        for k,word in [(K,False),(W,True)]:
            assert np.array_equal((k@np.array(signs))*np.array(signs),raw_pairs(ps,signs,word))
def control():
    audit()
    OUT.mkdir(exist_ok=True)
    runs=[]
    for i,(name,pairs) in enumerate(known()):
        r,v=test(pairs,134500+i)
        runs.append(dict(panel=name,rep=0,**r))
    print(runs,flush=True)
    for i in range(100):
        for inject in (False,True):
            r,v=test(synthetic(i,inject),134600+i)
            runs.append(dict(panel="signal" if inject else "null",rep=i,**r))
    iv.write_csv(OUT/"text_checks.csv",runs)
    a=sum(z["passed"] for z in runs[:3])
    b,c=[sum(r["passed"] for r in runs if r["panel"]==name) for name in ["signal","null"]]
    gate=dict(known=a,positive=b,negative=c,passed=a>=2 and b>=90 and c<=5)
    iv.dump(OUT/"text_gate.json",gate)
    print(gate)
def panel():
    it={x.loc:x for x in iv.read_ivt("IT-char")[0]}
    photos=inventory()
    _,reg=archive("register")
    bykey=defaultdict(lambda:[[],[]])
    totals=Counter()
    for line in iv.read_ivt("ZL-char")[0]:
        a=it.get(line.loc)
        for j,w in enumerate(line.words):
            if not w or not (m:=re.fullmatch("([a-z]*a)(ii?)n",w)): continue
            totals["zl"]+=1
            if not a or len(a.words)!=len(line.words) or w!=a.words[j]: continue
            totals["same"]+=1
            k=line.loc+".w"+str(j+1)
            g=reg.get(k)
            if not g or g['eva']!=w or photos[g["image"]]["subset"] in ("pilot","pilot-back","not-cached"): continue
            totals["scan"]+=1
            if not(line.pair(j-1) and line.pair(j)): continue
            totals["interior"]+=1
            bykey[line.sheet,line.page,line.hand,m[1]][m[2]=="ii"].append(
                Centre(k,line.words[j-1],line.words[j+1]))
    rows=[Pair(sh,a,b) for (sh,pg,h,w),(l,r) in sorted(bykey.items()) for a,b in zip(l,r)]
    totals["paired"]=len(rows)
    totals["short_pairs_max"]=sum(len(x)//2 for x,y in bykey.values())
    totals["short_pair_sheets_max"]=len({k[0] for k,v in bykey.items() if len(v[0])>=2})
    assert len(rows)==160
    return rows,totals
def target():
    assert json.loads((OUT/"text_gate.json").read_text())["passed"]
    ps,coverage=panel()
    r,v=test(ps,134739)
    assert raw_pairs(ps,[1]*len(ps))==[m[-2] for m in v]
    assert raw_pairs(ps,[1]*len(ps),True)==[m[-1] for m in v]
    iv.write_csv(OUT/"paired.csv",[dict(zip(("sheet","short","long","margin","whole_margin"),line)) for line in v])
    iv.dump(OUT/"context.json",dict(coverage=dict(coverage),result=r))
    print(coverage,r)
if __name__=="__main__":
    {"control":control,"target":target}[sys.argv[1]]()

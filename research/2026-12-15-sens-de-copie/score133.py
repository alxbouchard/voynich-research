"""Directed, line-local matching of two fragments with both margins removed."""
from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass
from math import sqrt,fsum
from functools import lru_cache
from itertools import permutations
from pathlib import Path
import os, random, sys, json
from java133 import HOME,BASE,OUT,PINS,sha,SEEDS,MODES
sys.path.insert(0,str(BASE.parent/"2026-12-12-initiales-masquees/src"))
import corpus as iv
if not __debug__:
    raise RuntimeError("Do not turn off the checks.")
THRESHOLD=2.326

@dataclass(frozen=True)
class Row:
    words: tuple
    breaks: tuple=()
    def edges(self):
        return [(a,b) for j,(a,b) in enumerate(zip(self.words,self.words[1:]),1)
                if a and b and j not in self.breaks]
def cuts(t):
    return [(t[:j],t[j:]) for j in range(2,len(t)-1)]
class Index:
    def __init__(self,row):
        self.left=p={}
        self.right=q={}
        self.whole=set(row.words)
        edges=row.edges()
        self.n=len(edges)
        if self.n<3: return
        for j,(u,v) in enumerate(edges):
            bit=1<<j
            for k in range(2,min(6,len(u))+1):
                a=u[:k]
                p[a]=p.get(a,0)|bit
            for k in range(2,min(6,len(v))+1):
                b=v[-k:]
                q[b]=q.get(b,0)|bit
    def match(self,segments):
        hits=base=0
        for a,b in segments:
            x=self.left.get(a)
            if x and (y:=self.right.get(b)):
                hits+=(x & y).bit_count()
                base+=x.bit_count()*y.bit_count()
        return hits/len(segments),base/(self.n*len(segments))
def page(rows,examples=None):
    """Pairs of lines at equal distances. Same first/last convention at both ends."""
    tab=[Index(row) for row in rows]
    prev=next_=null_prev=null_next=0.
    tests=skips=0
    for i,row in enumerate(rows):
        targets=[(j,t,cuts(t)) for j,t in enumerate(row.words) if t and 4<=len(t)<=8]
        for k in range(1,min(3,i,len(rows)-i-1)+1):
            above,below=tab[i-k],tab[i+k]
            if min(above.n,below.n)<3: continue
            for j,t,segments in targets:
                if t in above.whole or t in below.whole:
                    skips+=1
                    continue
                tests+=1
                u,bu=above.match(segments)
                v,bv=below.match(segments)
                prev+=u
                null_prev+=bu
                next_+=v
                null_next+=bv
                if examples is not None and (u or v):
                    examples(i,j,t,k,u-bu,v-bv)
    return (tests,prev,null_prev,next_,null_next,skips)
def total(seq):
    return tuple(map(fsum,zip(*seq)))
def delta(row):
    n,p,b,f,g,d=row
    return (p-b)-(f-g)
def summary(blocks):
    rows=list(blocks.values())
    n,p,b,f,g,d=total(rows)
    diffs=list(map(delta,rows))
    rms=sqrt(fsum(x*x for x in diffs))
    z=fsum(diffs)/rms if rms else 0.
    return dict(blocks=len(rows),tests=int(n),excluded=int(d),earlier=round(p,6),expected_earlier=round(b,6),
                later=round(f,6),expected_later=round(g,6),
                net1000=round(1000*fsum(diffs)/n,8) if n else "",Z=round(z,7),
                detect=int(z>=THRESHOLD),reverse=int(z<=-THRESHOLD))
def blocks29(lines):
    return {i//29:page(lines[i:i+29]) for i in range(0,len(lines)-28,29)}
def original(mode,seed,hashes):
    name=f"{mode}-{seed}"
    data=(HOME/"runs133"/(name+".txt")).read_bytes()
    assert sha(data)==hashes[name]
    rows=[Row(tuple(line.split())) for line in data.decode().splitlines()]
    assert len(rows)==1200
    return rows
def source():
    data=(BASE.parents[1]/"voynich_20261028/controls/generated/naibbe_ciphertext.txt").read_bytes()
    assert sha(data)=="0a513353388ab77af3650c2e9906bc8d5d9563f90bee3fa34ebc7f4089891f60"
    return data.decode().split()
def cipherlines(words,seed):
    start=random.Random(seed).randrange(len(words)-1189*9+1)
    return [Row(tuple(words[i:i+9])) for i in range(start,start+1189*9,9)]
def implant(rows,seed,kind):
    """Always sample donors from the PRE-intervention source. No recursive feedback."""
    rng=random.Random(seed)
    out=[]
    edits=0
    valid=[[pair for pair in r.edges() if min(map(len,pair))>=2] for r in rows]
    for i,line in enumerate(rows):
        choices=[h for h in range(max(0,i-3),i) if len(valid[h])>=3]
        seq=list(line.words)
        if choices:
            for j,t in enumerate(line.words):
                if not t or rng.random()>=.10: continue
                h=rng.choice(choices)
                edges=valid[h]
                rank=rng.randrange(len(edges))
                a,b=edges[rank]
                apart=edges[(rank+len(edges)//2)%len(edges)][1]
                # Independent second fragment from a line outside the tested six.
                far=valid[(h+len(rows)//2)%len(rows)]
                separate=rng.choice(far)[1] if far else "xy"
                # All three arms use common random numbers for the selected lengths.
                x,y=rng.random(),rng.random()
                if kind=="apart": b=apart
                if kind=="separate": b=separate
                left=2+int(x*(min(len(a),4)-1))
                right=2+int(y*(min(len(b),4)-1))
                seq[j]=a[:left]+b[-right:]
                edits+=int(seq[j]!=t)
        out.append(Row(tuple(seq),line.breaks))
    return out,edits
def audit():
    rng=random.Random(13321)
    atoms=['ab','ac','abb','baxx',None,'xy','abcd','abcd','cd','yyp']
    for j in range(200):
        row=Row(tuple(rng.choices(atoms,k=6)), (rng.randrange(1,6),))
        edges=row.edges()
        idx=Index(row)
        if idx.n<3: continue
        for t in ["abcd","abbcd","ababab","xyyyp"]:
            seg=cuts(t)
            def count(order):
                return sum(int(a.startswith(x) and b.endswith(y)) for x,y in seg
                           for (a,_),(_,b) in zip(edges,order))/len(seg)
            res=idx.match(seg)
            values=[count(z) for z in permutations(edges)]
            assert res[0]==count(edges) and abs(res[1]-fsum(values)/len(values))<1e-11
    rows=[Row(tuple(rng.choices(atoms,k=10)), (rng.randrange(1,10),)) for j in range(40)]
    a,b=page(rows),page(rows[::-1])
    assert a[0]==b[0] and abs(delta(a)+delta(b))<1e-11
    assert Row(("a",None,"b","c","d"),(3,)).edges()==[("c","d")]
    rows=[Row(("abx","zcd","ff","gg")),Row(("abcd",)),Row(("abx","gg","zcd","ff"))]
    assert abs(delta(page(rows))-1)<1e-10
    rows[2]=Row(("abcd","x","y","z"))
    assert page(rows)[0]==0 and page(rows)[5]==1
def control(seed):
    hashes=json.loads((OUT/"java.json").read_text())
    out=[]
    for mode in MODES:
        vals=blocks29(original(mode,seed,hashes))
        assert len(vals)==41
        out.append(dict(arm=mode,seed=seed,edits="",**summary(vals)))
    base=cipherlines(source(),seed)
    out.append(dict(arm="cipher",seed=seed,edits=0,**summary(blocks29(base))))
    for kind in ("adjacent","apart","separate"):
        parts=[implant(base[i:i+29],seed*100+i,kind) for i in range(0,len(base),29)]
        vals={i:page(lines) for i,(lines,_) in enumerate(parts)}
        out.append(dict(arm=kind,seed=seed,edits=sum(v for _,v in parts),**summary(vals)))
    return out
def gate(rows):
    count={}
    for arm in sorted({r['arm'] for r in rows}):
        rs=[r for r in rows if r['arm']==arm]
        assert len(rs)==50
        ratios=[r["net1000"] for r in rs]
        count[arm]=dict(detect=sum(r["detect"] for r in rs),reverse=sum(r["reverse"] for r in rs),
                        mean=round(fsum(ratios)/len(ratios),6),minimum=min(ratios),maximum=max(ratios))
    return dict(arms=count,
                timm=count["original"]["detect"]>=40 and count["original"]["reverse"]<=3 and
                     all(count[k]["detect"]<=3 for k in ("shift","replace")),
                injection=count["adjacent"]["detect"]>=45 and count["adjacent"]["reverse"]<=3 and
                     all(count[k]["detect"]<=3 for k in ("cipher","apart","separate")))
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    audit()
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows=[r for batch in pool.map(control,SEEDS) for r in batch]
    iv.write_csv(OUT/"controls.csv",rows)
    checks=gate(rows)
    iv.dump(OUT/"gates.json",checks)
    print(json.dumps(checks))

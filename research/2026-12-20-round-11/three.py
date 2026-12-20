"""Post-hoc diagnostic of fixed and variable mixtures with shared textual tails."""
import argparse
from collections import Counter, defaultdict
from itertools import product
from math import fsum, prod
from pathlib import Path
import random

from corpus import FILES, FAMILY, Site, check, dump, records, table

ORDER={"qo":0,"o":1,"y":2}
ROLES="DML"
GEN=("mid","half","line","by_quire","repetitions","moderate","strong")


def population(lines,mask=False,mode="base"):
    groups=defaultdict(lambda:{p:[] for p in ROLES})
    for a in lines:
        if a.pilot or not a.regular or a.currier not in ("A","B"):
            continue
        if a.hand not in "12345" or a.section not in "ABCHPSTZ":
            continue
        if mode=="one_break" and a.edges.count("D")>1:
            continue
        for j,w in enumerate(a.words):
            if not a.readable(j) or not (m:=FAMILY.fullmatch(w)):
                continue
            role=a.role(j)
            if role not in ROLES:
                continue
            prev="*" if j==0 else ("Y" if a.words[j-1].endswith("y") else "N")
            s=Site(a,j,role,m[2],"?" if mask else m[1],prev,int(j==len(a.words)-1))
            tags=(("Y","N") if role=="L" else (prev,)) if mode=="previous" else ("*",)
            for tag in tags:
                groups[s.key("Q")+(tag,)][role].append(s)
    return {k:tuple(v[c] for c in ROLES) for k,v in sorted(groups.items()) if all(v.values())}


def rank_difference(d,x):
    # Three counts in order qo, o, y.
    return ((d[1]*x[0]+d[2]*(x[0]+x[1]))-(x[1]*d[0]+x[2]*(d[0]+d[1])))/(sum(d)*sum(x))


def score(keys,ratings):
    parts=defaultdict(list)
    for k,(d,m,l) in zip(keys,ratings):
        parts[k[0]].append((rank_difference(d,m),rank_difference(d,l)))
    pairs=[r for g in parts.values() for r in g]
    def components(items):
        return [prod(1+0.60*t[j] for t in items) for j in (0,1)]
    mid,line=components(pairs)
    const=min(mid,line)
    grouped=prod(min(components(g)) for g in parts.values())
    flexible=prod(1+0.60*min(t) for t in pairs)
    check(flexible<=grouped+1e-7 and grouped<=const+1e-7,"Nesting")
    total=[fsum(r[j] for r in pairs) for j in (0,1)]
    drifts=[min((total[j]-fsum(r[j] for r in g))/(len(pairs)-len(g))
                for g in parts.values()) for j in (0,1)]
    return dict(mid=round(mid,9),line=round(line,9),fixed=round(const,9),
                quire=round(grouped,9),stratum=round(flexible,9),
                mean_M=round(total[0]/len(pairs),9),mean_L=round(total[1]/len(pairs),9),
                min_M=round(drifts[0],9),min_L=round(drifts[1],9),
                decision=int(const>=20 and min(drifts)>0))


def sample(rng,keys,design,arm):
    w={q:rng.random() for q in sorted({k[0] for k in keys})}
    out=[]
    for k,sizes in zip(keys,design):
        a,b=rng.uniform(-.075,.075),rng.uniform(-.075,.075)
        m,l=(.15+a,.38-a),(.22+b,.41-b)
        mix={"line":1,"mid":0,"by_quire":w[k[0]]}.get(arm,.5)
        d=tuple((1-mix)*x+mix*y for x,y in zip(m,l))
        if arm=="strong":
            d=(.72,.04)
        if arm=="moderate":
            d=(.45,.15)
        group=[]
        for n,(py,pq) in zip(sizes,(d,m,l)):
            counts=[0,0,0]
            first=None
            for i in range(n):
                r=rng.random()
                if i and arm=="repetitions" and rng.random()<.4:
                    token=first
                else:
                    token="y" if r<py else "qo" if r>=1-pq else "o"
                if i==0:
                    first=token
                counts[ORDER[token]]+=1
            group.append(tuple(counts))
        out.append(tuple(group))
    return out


def validate():
    for a,b in product(product(range(3),repeat=3),repeat=2):
        if not sum(a) or not sum(b):
            continue
        left=[i for i,n in enumerate(a) for _ in range(n)]
        right=[i for i,n in enumerate(b) for _ in range(n)]
        v=sum((x>y)-(x<y) for x in left for y in right)/len(left)/len(right)
        check(abs(v-rank_difference(a,b))<1e-12,"Pair implementation")
        c=tuple(x+y for x,y in zip(a,b))
        z=sum(a)/sum(c)
        check(abs(z*rank_difference(c,a)+(1-z)*rank_difference(c,b))<1e-12,
              "Mixture identity")


def calibrate(ed,lines,out):
    cells=population(lines,mask=True)
    keys=list(cells)
    sizes=[list(map(len,arms)) for arms in cells.values()]
    count, all_rows={},[]
    for idx,case in enumerate(GEN):
        rng=random.Random(111620262600+idx+(100 if ed=="IT" else 0))
        rows=[]
        for i in range(1000):
            val=score(keys,sample(rng,keys,sizes,case))
            rows.append(dict(scenario=case,repetition=i+1,**val))
        count[case]=dict(fixed=sum(r["decision"] for r in rows),
                         quire=sum(r["quire"]>=20 for r in rows),
                         stratum=sum(r["stratum"]>=20 for r in rows))
        all_rows.extend(rows)
    table(out,ed+"_controls.csv",all_rows)
    return dict(counts=count,strata=len(keys),D=sum(s[0] for s in sizes),
                gate=count["strong"]["fixed"]>=800 and
                max(count[t]["fixed"] for t in GEN[:5])<=50)


def observed(ed,lines,out):
    analysis={}
    for mode in ("base","previous","one_break"):
        cells=population(lines,mode=mode)
        ratings=[]
        rows=[]
        for k,arms in cells.items():
            counts=tuple(tuple(sum(s.prefix==v for s in arm) for v in ORDER)
                         for arm in arms)
            ratings.append(counts)
            if mode=="base":
                row=dict(quire=k[0],tail=k[1],currier=k[2],hand=k[3],section=k[4],
                         final=k[5],a_M=round(rank_difference(counts[0],counts[1]),9),
                         a_L=round(rank_difference(counts[0],counts[2]),9))
                for j,role in enumerate(ROLES):
                    row[role+"_loci"]=" ".join(s.ident for s in arms[j])
                    for prefix,i in ORDER.items():
                        row[role+"_"+prefix]=counts[j][i]
                rows.append(row)
        d=dict(strata=len(cells),tails=len({k[1] for k in cells}),
               quires=len({k[0] for k in cells}))
        for j,role in enumerate(ROLES):
            d[role]=dict(slots=sum(sum(g[j]) for g in ratings),
                         unique=len({s.ident for v in cells.values() for s in v[j]}))
            for prefix,i in ORDER.items():
                d[role][prefix]=round(fsum(g[j][i]/sum(g[j]) for g in ratings)/len(cells),9)
        if mode=="base":
            table(out,ed+"_cells.csv",rows)
            d["score"]=score(list(cells),ratings)
        analysis[mode]=d
    return analysis


def run(data,out,apply=False):
    validate()
    if not apply:
        out.mkdir(parents=True,exist_ok=False)
        d={ed:calibrate(ed,records(data,ed),out) for ed in FILES}
        dump(out,"controls.json",d)
        print(d)
        return
    import json
    d=json.loads((out/"controls.json").read_text("ascii"))
    check(all(d[e]["gate"] for e in FILES),"Stop at controls")
    results={ed:observed(ed,records(data,ed),out) for ed in FILES}
    dump(out,"diagnostic.json",results)
    print(results)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("data",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--apply",action="store_true")
    a=p.parse_args()
    run(a.data,a.out,a.apply)

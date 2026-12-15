"""Locked comparison and attribution of surviving/missing transitions."""
from collections import Counter,defaultdict
import csv
from dataclasses import replace
from fractions import Fraction
from itertools import groupby
from math import isclose
import numpy as np
from lines155 import read, retained, write, score, eligible, hit, OUT
from orders155 import Table, series, classify, binom, one_sided


def intersection(zl,it):
    # Keep a run only while each locus is admissible in both, in the same order.
    # Mask each non-agreeing border before permutation. Do not skip to a neighbour.
    lookup={x.loc:(i,j,x) for i,g in enumerate(it) for j,x in enumerate(g)}
    shared=[]
    for g in zl:
        active=[]
        last=(-1,-1)
        for x in g:
            i,j,y=lookup.get(x.loc,(-2,-2,None))
            if not y or i!=last[0] or j!=last[1]+1:
                if len(active)>=4:
                    shared.append(active)
                active=[]
            if y:
                assert (x.sheet,x.hand,x.page)==(y.sheet,y.hand,y.page)
                active.append(replace(x,first=x.first if x.first==y.first else "",
                                        last=x.last if x.last==y.last else ""))
            last=i,j
        if len(active)>=4:
            shared.append(active)
    return shared


def quarters(g,tag):
    for i in range(0,len(g)-3,4):
        block=g[i:i+4]
        swap=[block[0],block[2],block[1],block[3]]
        yield dict(data=tag,sheet=g[0].sheet,face=g[0].page,section=g[0].section,
            hand=g[0].hand,paragraph=g[0].par,loci=" ".join(x.loc for x in block),
            real=score(block),swap=score(swap),decision=classify(block))


def main():
    results,quads,sheets,items,joins,dist,gate=[],[],[],[],[],[],[]
    cal=list(csv.DictReader((OUT/"calibration.csv").open()))
    data={}
    for policy in ("strict","join","split"):
        for ed in ("ZL","IT"):
            rows=read(ed,policy)
            data[ed+"_B_"+policy]=retained(rows,"B")
            if policy=="strict":
                data[ed+"_A_strict"]=retained(rows,"A")
    data["both_B_strict"]=intersection(data["ZL_B_strict"],data["IT_B_strict"])

    for j,(name,runs) in enumerate(data.items()):
        print("Reading",name,flush=True)
        seed={"ZL_B_strict":155311,"IT_B_strict":155411}.get(name,155801+j*2)
        principal=name in ("ZL_B_strict","IT_B_strict")
        real=0
        count=0
        denom=0
        deltas=defaultdict(Fraction)
        bysheet=Counter()
        qs=[]
        for g in runs:
            val=score(g)
            real+=val
            count+=len(g)-1
            mu=Table([g]).mu
            sh=g[0].sheet
            bysheet[sh]+=val
            deltas[sh]+=val-mu
            qs.extend(quarters(g,name))
            for x,y in zip(g,g[1:]):
                ok=eligible(x.last,y.first)
                denom+=ok
                if principal:
                    joins.append(dict(data=name,sheet=sh,page=x.page,hand=x.hand,section=x.section,
                       paragraph=x.par,from_locus=x.loc,to_locus=y.loc,from_row=x.row,to_row=y.row,
                       last=x.last,first=y.first,eligible=int(ok),match=hit(x.last,y.first)))
            if principal:
                for rank,x in enumerate(g,1):
                    items.append(dict(data=name,sheet=sh,page=x.page,hand=x.hand,section=x.section,
                       paragraph=x.par,rank=rank,lines=len(g),locus=x.loc,source_row=x.row,
                       first=x.first,last=x.last,immobile=int(rank in (1,len(g)))))
        quads.extend(qs)
        wins=sum(q["decision"]==1 for q in qs)
        losses=sum(q["decision"]==-1 for q in qs)
        ties=len(qs)-wins-losses
        p_quad=binom(wins,losses)
        for mode in ("paragraph","page"):
            rseed=seed+int(mode=="page")
            samples,expected=series(runs,mode,rseed)
            tail,p=one_sided(samples,real)
            assert abs(samples.mean()-float(expected))<0.1+7*samples.std()/np.sqrt(len(samples))
            if mode=="paragraph":
                assert sum(deltas.values())==real-expected
                for sh,d in sorted(deltas.items()):
                    sheets.append(dict(data=name,sheet=sh,real=bysheet[sh],expected=round(float(bysheet[sh]-d),6),
                             excess=round(float(d),6),remaining_excess=round(float(real-expected-d),6)))
                if principal:
                    passed=all(x["joint_control_pass"]=="1" for x in cal if x["edition"]==name[:2])
                    crit=next(int(x["minimum_to_pass"]) for x in cal if x["edition"]==name[:2])
                    assert (real>=crit)==(p<=.025)
                    robust=min(real-expected-d for d in deltas.values())>0
                    gate.append(dict(data=name,calibration=int(passed),order_pass=int(p<=.025),
                         deletion_pass=int(robust),quad_pass=int(p_quad<=.025),
                         all_pass=int(passed and p<=.025 and robust and p_quad<=.025)))
            results.append(dict(data=name,pool=mode,seed=rseed,runs=len(runs),joins=count,
                usable_observed=denom,real=real,expected=round(float(expected),6),
                excess=round(float(real-expected),6),ratio=round(float(real/expected),6),
                mean=round(float(samples.mean()),6),sd=round(float(samples.std(ddof=1)),6),
                at_least=tail,draws=len(samples),p_upper=p,win=wins,loss=losses,abstain=ties,
                p_choice=round(p_quad,9)))
            for s,n in sorted(Counter(map(int,samples)).items()):
                dist.append(dict(data=name,pool=mode,score=s,frequency=n))
    assert len(gate)==2
    for key,table in (("lines",items),("joins",joins),("quadruples",quads),
        ("sheets",sheets),("orders",results),("distribution",dist),("decision",gate)):
        write(key,table)
    print((OUT/"orders.csv").read_text())
    print((OUT/"decision.csv").read_text())


if __name__=="__main__":
    main()

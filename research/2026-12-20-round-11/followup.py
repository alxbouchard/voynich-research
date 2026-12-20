"""Post-result stability diagnostics. No optimization and no new selection rule."""
from collections import Counter, defaultdict
from pathlib import Path
from itertools import product
from math import fsum, log2
import argparse

from corpus import FILES,check,dump,records,sites,strata,table
from locate import examples,one,summary
from matched import result


def whole_quire(values):
    # Independent sign symmetry across quires is a model, not a sampling guarantee.
    values=[x for x in values if abs(x)>1e-10]
    observed=fsum(values)
    totals=[fsum(s*x for s,x in zip(signs,values))
            for signs in product((-1,1),repeat=len(values))]
    return dict(informative=len(values),positive=sum(x>0 for x in values),
                flips=len(totals),at_least_observed=sum(t>=observed-1e-10 for t in totals))


def split_groups(sites_in, test, how):
    groups=defaultdict(lambda:([],[]))
    for s in sites_in:
        if how=="single" and s.line.edges.count("D")>1:
            continue
        if how=="not_final" and s.final:
            continue
        prev=s.line.words[s.j-1] if s.j else ""
        extra={"last_character":prev[-1:], "last_two":prev[-2:],
               "whole_previous":prev}.get(how,"")
        k=s.key(test)+(extra,)
        groups[k][0 if s.role==("D" if test=="Y" else "L") else 1].append(s)
    return {k:v for k,v in sorted(groups.items()) if all(v)}


def audit_variants(data, test, out):
    comparisons = []
    d = {}
    for ed,lines in data.items():
        members=list(sites(lines,test))
        cells=strata(members,test)
        sub={}
        for what in ["single","not_final"]+(
                ["last_character","last_two","whole_previous"] if test=="Y" else []):
            parts=split_groups(members,test,what)
            sub[what]=result(parts,test)
            if what=="whole_previous":
                for k,(a,b) in parts.items():
                    for t in a:
                        for other in b:
                            comparisons.append(dict(edition=ed,restart=t.ident,
                                ordinary=other.ident,previous=k[-1],tail=k[1],
                                after_gap=t.prefix,after_dot=other.prefix,
                                gap_file_row=t.line.row,dot_file_row=other.line.row))
        contribution=defaultdict(float)
        target="y" if test=="Y" else "qo"
        for k,(a,b) in cells.items():
            x=sum(s.prefix==target for s in a)
            y=sum(s.prefix==target for s in b)
            contribution[k[0]]+=(len(b)*x-len(a)*y)/(len(a)+len(b))
        sub["quire_sign_flips"]=whole_quire(list(contribution.values()))
        sub["quire_numerators"]={q:round(v,8) for q,v in sorted(contribution.items())}
        d[ed]=sub
    if comparisons:
        table(out,"exact_previous.csv",comparisons)
    return d


def audit_location(data,out):
    t={ed:{r.loc:r for r in examples(rows)} for ed,rows in data.items()}
    l={ed:{r.loc:r for r in rows} for ed,rows in data.items()}
    audit={}
    parts=[]
    for ed in FILES:
        other="IT" if ed=="ZL" else "ZL"
        groups=defaultdict(list)
        differences={c:defaultdict(float) for c in "BLH"}
        direct={c:Counter() for c in "BLH"}
        for loc,a in t[ed].items():
            b=t[other].get(loc)
            r=one(a)
            if b is None:
                k="excluded_in_other"
            elif (a.m,a.answers)!=(b.m,b.answers):
                k="different_size_or_index"
            elif a.indices!=b.indices:
                k="different_candidates"
            elif (l[ed][loc].words,l[ed][loc].edges)==(l[other][loc].words,l[other][loc].edges):
                k="equal_words_and_boundaries"
            else:
                k="same_candidates_different_text"
            parts.append(dict(edition=ed,locus=loc,subset=k))
            groups[k].append(r)
            for c in "BLH":
                correct=r["D_after"]==r["actual_after"]
                rival=r[c+"_after"]==r["actual_after"]
                direct[c][("both" if rival else "win") if correct else
                          ("loss" if rival else "neither")]+=1
                differences[c][a.q]+=log2(r["D_prob"]/r[c+"_prob"])
        by={k:summary(v) for k,v in groups.items()}
        audit[ed]=dict(partition=by,paired=direct,quire_sign_flips={
            c:whole_quire(list(v.values())) for c,v in differences.items()})
    table(out,"agreement.csv",parts)
    return audit


def run(folder,out):
    out.mkdir(parents=True,exist_ok=False)
    data={e:records(folder,e) for e in FILES}
    d={t:audit_variants(data,t,out) for t in ("Y","Q")}
    d["location"]=audit_location(data,out)
    dump(out,"scope.json",d)
    for test in d:
        for e in FILES:
            print(test,e,d[test][e]["quire_sign_flips"])


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("data",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    run(a.data,a.out)

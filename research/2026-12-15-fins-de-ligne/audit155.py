"""Check the primary results starting from the exported edges. Standard library only."""
from math import comb
from fractions import Fraction
from pathlib import Path
from collections import Counter,defaultdict
import csv
import re

D=Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("Run with assertions")


def table(name):
    with (D/"resultats"/(name+".csv")).open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))


def same(u,v):
    return int(u!=v and len(u)>2 and len(v)>2 and u[-2:]==v[-2:])


def check_fields(source,records):
    # Read each edge from the cited IVTFF row independently of the generator.
    f={"ZL":"ZL3b-n.txt","IT":"IT2a-n.txt"}[source[:2]]
    rows=(D.parents[1]/"voynich_20261028"/"data"/f).read_text(encoding="latin1").split("\n")
    def text(s):
        return s if s.isalpha() and s.islower() and s.isascii() else ""
    for r in records:
        key,s=rows[int(r["source_row"])-1].split(">",1)
        assert key.split(",")[0][1:]==r["locus"] and key.endswith("P0")
        s=s.strip().replace("<%>","").replace("<$>","").replace("<->",".").replace("<~>",".")
        s=re.sub(r"<.*?>","",s)
        s=re.sub(r"\[[^\]]+\]|\{[^}]+\}","?",s)
        assert (text(s.split(".")[0]),text(s.split(".")[-1]))==(r["first"],r["last"]),r


def link(u,v):
    return same(u["last"],v["first"])


def expect(blocks):
    # Count possible right suffixes, subtract identical words and self links.
    xs=[x for g in blocks for x in g[1:-1]]
    n=len(xs)
    right=Counter(x["first"] for x in xs if len(x["first"])>2)
    by_suffix=Counter(x["first"][-2:] for x in xs if len(x["first"])>2)
    def partners(x):
        u=x["last"]
        return by_suffix[u[-2:]]-right[u] if len(u)>2 else 0
    distinct=sum(partners(x)-link(x,x) for x in xs)
    ev=Fraction()
    for g in blocks:
        ends=partners(g[0])+sum(link(x,g[-1]) for x in xs)
        ev+=Fraction(ends,n)+Fraction((len(g)-3)*distinct,n*(n-1))
    return ev


def check(src):
    def keep(name):
        return [x for x in table(name) if x["data"]==src]
    lines=keep("lines")
    check_fields(src,lines)
    runs={}
    groups=defaultdict(list)
    for x in lines:
        runs.setdefault(x["paragraph"],[]).append(x)
    real=0
    wins=Counter()
    quads={q["loci"]:q for q in keep("quadruples")}
    jj={(q["from_locus"],q["to_locus"]):q for q in keep("joins")}
    for g in runs.values():
        groups[(g[0]["page"],g[0]["hand"])].append(g)
        assert len(g)>=4
        for a,b in zip(g,g[1:]):
            z=jj.pop((a["locus"],b["locus"]))
            assert a["hand"]==b["hand"] and int(z["match"])==link(a,b)
            assert (z["last"],z["first"])==(a["last"],b["first"])
            real+=link(a,b)
        for i in range(0,len(g)-3,4):
            a,b,c,d=g[i:i+4]
            normal=link(a,b)+link(b,c)+link(c,d)
            reverse=link(a,c)+link(c,b)+link(b,d)
            verdict=(normal>reverse)-(normal<reverse)
            q=quads.pop(" ".join(x["locus"] for x in (a,b,c,d)))
            assert (normal,reverse,verdict)==tuple(int(q[k]) for k in ("real","swap","decision"))
            wins[verdict]+=1
    assert not jj and not quads
    for row in keep("orders"):
        pool=row["pool"]
        mean=sum(expect([g]) for g in runs.values()) if pool=="paragraph" else sum(map(expect,groups.values()))
        assert round(float(mean),6)==float(row["expected"]) and real==int(row["real"])
        assert (wins[1],wins[-1],wins[0])==tuple(int(row[k]) for k in ("win","loss","abstain"))
        n=wins[1]+wins[-1]
        exact=sum(comb(n,i) for i in range(wins[-1]+1))/2**n
        assert round(exact,9)==float(row["p_choice"])
        distribution={int(r["score"]):int(r["frequency"]) for r in keep("distribution") if r["pool"]==pool}
        assert sum(distribution.values())==19999
        tail=sum(c for i,c in distribution.items() if i>=real)
        assert tail==int(row["at_least"]) and (1+tail)/20000==float(row["p_upper"])
    q=next(x for x in keep("orders") if x["pool"]=="paragraph")
    p=next(x for x in keep("decision"))
    assert int(p["order_pass"])==(float(q["p_upper"])<=.025)
    assert int(p["quad_pass"])==(float(q["p_choice"])<=.025)
    assert int(p["deletion_pass"])==all(float(x["remaining_excess"])>0 for x in keep("sheets"))
    assert int(p["all_pass"])==all(p[k]=="1" for k in ("order_pass","quad_pass","deletion_pass","calibration"))
    print(src,len(lines),"rows checked,",real,"hits,",wins[1],"correct,",wins[-1],"incorrect,",wins[0],"ties")


if __name__=="__main__":
    for src in ("ZL_B_strict","IT_B_strict"):
        check(src)
    for s in table("margins"):
        if s["source"]=="v4":continue
        arr=[r for r in table("pr_joins") if r["source"]==s["source"]]
        if s["stage"]!="published_join_selection":
            key={"paragraph_markers":"keep_par","markers_no_shared":"keep_noshared"}[s["stage"]]
            arr=[r for r in arr if r[key]=="1"]
        assert int(s["eligible"])==len(arr)
        assert int(s["matches"])==sum(same(r["left"],r["right"]) for r in arr)
        edition=s["source"].split("_")[0]
        file={"ZL":"ZL3b-n.txt","IT":"IT2a-n.txt"}[edition]
        hand={}
        for line in (D.parents[1]/"voynich_20261028"/"data"/file).read_text(encoding="latin1").splitlines():
            if not line.startswith("<f"):
                continue
            loc=line.split(">")[0].lstrip("<").split(",")[0]
            if "." not in loc:
                current=next(iter(re.findall(r"\$H=(.)",line)),"?")
            else:
                current=next(iter(re.findall(r"<@H=(.)>",line)),current)
                hand[loc]=current
        for f in ("global","page"):
            parts=defaultdict(list)
            for r in arr:
                key=(r["from_locus"].split(".")[0],hand[r["from_locus"]],hand[r["to_locus"]])
                parts[key if f=="page" else "all"].append(r)
            avg=Fraction()
            for group in parts.values():
                counts=Counter(r["left"][-2:] for r in group)
                avg+=Fraction(sum(counts[r["right"][-2:]] for r in group),len(group))
            assert round(float(avg),6)==float(s[f+"_expected"])
    print("Original and corrected marginal counts checked.")

"""Evaluate predeclared questions after the controls. Writes only to a new folder."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import argparse
import json

from corpus import FILES, INI, FAMILY, PLAIN, check, dump, records, sites, strata, table
from matched import result
from locate import NAMES, category, examples, multi, one, summary

CONTROL_SHA = "74bfbfe7ddc894932dbcdff92828651c3669e4e5404f235fa5d1b8ef0b812d5c"


def inventory(lines, out, ed):
    """Record full availability. A known first character is not a known word."""
    counts = Counter()
    details = []
    freq = defaultdict(Counter)
    for a in lines:
        status = "opening" if a.opening else "same_line" if a.locator=="=" else "continued"
        counts[status+"_lines"] += 1
        for j,w in enumerate(a.words):
            pos = a.role(j)
            initial = w[0] if w[0] in "abcdefghijklmnopqrstuvwxyz" else "?"
            complete = bool(PLAIN(w))
            if pos in ("D","U"):
                counts[status+"_"+pos] += 1
                details.append(dict(locus=a.loc,row=a.row,sheet=a.sheet,status=status,
                                    gap=pos,field=j+1,initial=initial,plain=int(complete),
                                    bare=int(initial in INI),usable=int(a.readable(j)),
                                    next_initial=a.words[j+1][0] if j<len(a.edges) and
                                    a.edges[j] in (".",",") and PLAIN(a.words[j+1]) else "-"))
            if pos=="C":
                continue
            if pos=="M" and j>=2 and a.edges[j-2]=="D":
                pos="W2"
            if complete:
                c = freq[status,pos]
                c["plain"] += 1
                c["bare"] += int(initial in INI)
                c["any"] += int(any(x in INI for x in w))
                c["second"] += int(len(w)>1 and w[1] in INI)
                c["bench_tall"] += int(w.startswith(("ckh","cth","cph","cfh")))
                c["ykt"] += int(w.startswith(("yk","yt")))
                c["okt"] += int(w.startswith(("ok","ot")))
                c["qokt"] += int(w.startswith(("qok","qot")))
    table(out,ed+"_interruptions.csv",details)
    table(out,ed+"_inventory.csv",[dict(status=u,position=v,**c) for (u,v),c in sorted(freq.items())])
    for k in ("opening","same_line","continued"):
        for pos in ("D","U"):
            subset=[r for r in details if r["status"]==k and r["gap"]==pos]
            counts[k+"_"+pos+"_unknown_initial"]=sum(s["initial"]=="?" for s in subset)
            counts[k+"_"+pos+"_bare"]=sum(s["bare"] for s in subset)
    return dict(counts)


def identity(s,test):
    return (s.ident, len(s.line.words),s.role,s.line.sheet,s.key(test),s.prefix)


def compare(data, test, out, controls):
    scored = {}
    both = {ed:list(sites(lines,test)) for ed,lines in data.items()}
    common = {identity(s,test) for s in both["ZL"]}&{identity(s,test) for s in both["IT"]}
    for ed, group in both.items():
        cells = strata(group,test)
        primary = result(cells,test,True)
        check(all(primary[k]==v for k,v in controls[ed][test]["design"].items()),
              "Support different from calibration")
        rows, sites_out = [],[]
        target = "y" if test=="Y" else "qo"
        for z,(k,(a,b)) in enumerate(cells.items(),1):
            q, tail,cur,hand,section,last,prev = k
            rows.append(dict(stratum=z,quire=q,tail=tail,currier=cur,hand=hand,
                             section=section,final=last,previous_y=prev,
                             first=len(a),second=len(b),
                             target_first=sum(s.prefix==target for s in a),
                             target_second=sum(s.prefix==target for s in b)))
            for arm in [a,b]:
                for s in arm:
                    sites_out.append(dict(stratum=z,id=s.ident,row=s.line.row,sheet=s.line.sheet,
                                          position=s.role,prefix=s.prefix,tail=tail,
                                          common=int(identity(s,test) in common)))
        table(out,f"{ed}_{test}_cells.csv",rows)
        table(out,f"{ed}_{test}_members.csv",sites_out)
        sensitivity = {}
        for variant in ("sheet","page","first_gap","distant","no_comma","common",
                        "A","B","k","t","o_qo"):
            if (variant=="o_qo" and test!="Q") or (variant=="distant" and test!="Y"):
                continue
            other = group
            by = "quire"
            if variant in ("sheet","page"):
                by = variant
            elif variant in ("A","B"):
                other = [s for s in group if s.line.currier==variant]
            elif variant in ("k","t"):
                other = [s for s in group if s.base[0]==variant]
            elif variant=="common":
                other = [s for s in group if identity(s,test) in common]
            else:
                other = list(sites(data[ed],test,variant=variant))
            sensitivity[variant] = result(strata(other,test,by),test)
        elig = Counter((s.role,s.prefix) for s in group)
        excluded = Counter((s.role,s.prefix) for s in group)
        for arms in cells.values():
            for arm in arms:
                for s in arm:
                    excluded[s.role,s.prefix]-=1
        flow = [dict(position=r,prefix=p,eligible=elig[r,p],
                     unmatched=excluded[r,p],matched=elig[r,p]-excluded[r,p])
                for r,p in sorted(elig)]
        scored[ed] = dict(primary=primary, sensitivity=sensitivity,flow=flow)
    scored["both"] = all(scored[e]["primary"]["pass"] for e in FILES)
    dump(out,test+".json",scored)
    return scored["both"]


def key_trial(t):
    return (t.loc,t.m,t.answers)


def locate(data,out,controls):
    audit = {ed:{} for ed in data}
    pools = {ed:list(examples(lines,audit=audit[ed])) for ed,lines in data.items()}
    common = {key_trial(t) for t in pools["ZL"]}&{key_trial(t) for t in pools["IT"]}
    shared = {(key_trial(t),t.indices) for t in pools["ZL"]}&{
        (key_trial(t),t.indices) for t in pools["IT"]}
    scored = {}
    for ed,ts in pools.items():
        check(dict(Counter(t.q for t in ts))==controls[ed]["location"]["design"],
              "Trial population changed")
        rows=[one(t) for t in ts]
        primary=summary(rows,True)
        variants = {
            "no_comma":[r for r in rows if not r["comma"]],
            "common":[r for r,t in zip(rows,ts) if key_trial(t) in common],
            "same_candidates":[r for r,t in zip(rows,ts) if (key_trial(t),t.indices) in shared],
            "inside":[one(t) for t in examples(data[ed],variant="inside")],
        }
        for cur in "AB":
            variants["group_"+cur] = [r for r in rows if r["group"]==cur]
        sensitivity = {k:summary(v) for k,v in variants.items()}
        sensitivity["multi"] = multi(examples(data[ed],variant="multi"))
        scored[ed]=dict(primary=primary,sensitivity=sensitivity,flow=audit[ed])
        table(out,ed+"_lines.csv",[{k:round(v,11) if isinstance(v,float) else v
                                    for k,v in r.items()} for r in rows])
        table(out,ed+"_candidates.csv",
              (dict(locus=t.loc,after=j,category=c,answer=int(j in t.answers),
                    **dict(zip(NAMES,weights))) for t in ts for j,c,weights in t.choices))
    scored["both"] = all(scored[e]["primary"]["pass"] for e in FILES)
    dump(out,"location.json",scored)
    return scored["both"]


def run(folder, control_file, out):
    check(sha256(control_file.read_bytes()).hexdigest()==CONTROL_SHA,"Control version mismatch")
    controls = json.loads(control_file.read_text("ascii"))
    out.mkdir(parents=True,exist_ok=False)
    data = {ed:records(folder,ed) for ed in FILES}
    decisions = {}
    dump(out,"inventory.json",{ed:inventory(v,out,ed) for ed,v in data.items()})
    for test in ("Y","Q","location"):
        if not controls["open"][test]:
            decisions[test] = "closed at controls"
        elif test=="location":
            decisions[test] = locate(data,out,controls)
        else:
            decisions[test] = compare(data,test,out,controls)
    dump(out,"decision.json",decisions)
    print(decisions)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("data", type=Path)
    p.add_argument("controls", type=Path)
    p.add_argument("out", type=Path)
    a=p.parse_args()
    run(a.data,a.controls,a.out)

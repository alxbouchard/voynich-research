"""Rebuild the Round 7 internal sample and export margins only. Offline."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from fractions import Fraction as F
import re
import csv
import json
import sys

BASE = Path(__file__).resolve().parent
ED = ("ZL","IT")
BOOK = "voynich_20261028/data/"
R7 = "research/2026-12-20-round-7/"
PINS = {
    "ZL": (BOOK+"ZL3b-n.txt","bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "IT": (BOOK+"IT2a-n.txt","7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
    "common": (R7+"data/common-loci.csv","2963425e690144b47e7c3c2b775ceb6d0d27c76c5e224b1363da3701ec5146b4"),
    "cells": (R7+"results/B/cells.csv","6e846841e98ad9a918d7552b519de8868adb1c731780c45a5f4a8fa81838fab5"),
    "totals": (R7+"results/B/effects.csv","29921953bceca408d954ee212f6e40b16fe1059810c175f8b70cd828ea5b63a6")
}


def check(test,label):
    if not test:
        raise ValueError("check failed: "+label)


def text(root,name):
    p,h=PINS[name]
    b=(root/p).read_bytes()
    check(sha256(b).hexdigest()==h,name+" digest")
    return b.decode("ascii")


def rows(root,name):
    return list(csv.DictReader(text(root,name).splitlines()))


def csvread(path):
    with path.open(encoding="ascii",newline="") as f:
        return list(csv.DictReader(f))


def put(path,items):
    items=list(items)
    check(len(items)>0,"empty table "+path.name)
    with path.open("x",encoding="ascii",newline="") as out:
        w=csv.DictWriter(out,list(items[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(items)


def save(path,d):
    with path.open("x",encoding="ascii",newline="\n") as f:
        json.dump(d,f,sort_keys=True,indent=2,allow_nan=False)
        f.write("\n")


@dataclass(frozen=True)
class Line:
    tag:str
    sheet:str
    hand:str
    role:str
    opening:bool
    ending:bool
    position:int
    source:int
    fields:tuple
    gaps:tuple
    rawfields:tuple


def parse(root,ed):
    lines={}
    meta={}
    pos=0
    for number,line in enumerate(text(root,ed).splitlines(),1):
        if not line.startswith("<f"):
            continue
        head,_,body=line.partition(">")
        if "." not in head:
            meta=dict(re.findall(r"\$([A-Z])=([^ >]+)",body))
            continue
        pos+=1
        for code,value in re.findall(r"<@([A-Z])=(.)>",body):
            meta[code]=value
        m=re.fullmatch(r"<(f\d+[rv]\d*\.\d+),([+*@])P0",head)
        if not m or meta.get("L")!="B":
            continue
        loc=m[1]
        content=re.sub(r"<![^>]*>","",body.strip()).replace("!","")
        if "<->" in content or "<~>" in content:
            continue
        clean=re.sub(r"<(?:[%$]|@[^>]*)>","",content)
        parts=re.split("([.,])",clean)
        raw=tuple(parts[::2])
        w=tuple(re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",v).replace("{","").replace("}","") for v in raw)
        if len(w)<2 or any(not re.fullmatch("[a-z]+",v) for v in w):
            continue
        check(loc not in lines,"duplicate "+loc)
        lines[loc]=Line(loc,meta["Q"]+meta["B"],meta.get("H","?"),m[2],"<%>" in content,
                        "<$>" in content,pos,number,w,tuple(parts[1::2]),raw)
    return lines


def strict(x,j):
    # j is the zero-based index of the right group.
    return (all(v=="." for v in x.gaps[max(0,j-2):j+1])
            and x.rawfields[j-1:j+1]==x.fields[j-1:j+1])


def events(root):
    source={e:parse(root,e) for e in ED}
    lines=[r for r in rows(root,"common") if r["used"]=="1"]
    check(Counter(r["role"] for r in lines)==Counter(wrap=1438,closure=399),"common mask")
    check(len(set(r["id"] for r in lines))==1837,"unique lines")
    outs=[]
    for ed in ED:
        for row in lines:
            loc=row["id"]
            panel,seq=loc.split(".")
            x=source[ed][loc]
            alt=source["IT" if ed=="ZL" else "ZL"][loc]
            check(x.sheet==alt.sheet and len(x.fields)==int(row[ed+"_n"]),"paired line "+loc)
            check(panel==row["panel"] and x.ending==(row["role"]=="closure"),"role "+loc)
            if not x.ending:
                after=source[ed][panel+"."+str(int(seq)+1)]
                check(not after.opening and after.role=="+" and after.position==x.position+1,"wrap "+loc)
            for j in range(1,len(x.fields)-1):
                a,b=x.fields[j-1:j+1]
                m=re.fullmatch(r"(qo|o)?([ktl][a-z]+)",b)
                if not m or a[-1] not in "nl":
                    continue
                agree=(x.gaps==alt.gaps and x.fields[j-1:j+1]==alt.fields[j-1:j+1]
                       and strict(x,j) and strict(alt,j))
                outs.append(dict(edition=ed,sheet=x.sheet,panel=panel,hand=x.hand,
                                 locus=loc,row=x.source,index=j+1,left=a,right=b,
                                 final=a[-1],core=m[2],prefix=m[1] or "-",strict_both=int(agree)))
    return outs


def strata(events):
    out=defaultdict(Counter)
    for r in events:
        out[(r["edition"],r["sheet"],r["panel"],r["core"])][r["final"],r["prefix"]]+=1
    return out


def margins(root):
    observed=strata(events(root))
    ref={(r["source"],r["sheet"],r["panel"],r["core"]):r
         for r in rows(root,"cells") if r["contrast"]=="I" and r["source"] in ED}
    check(observed.keys()==ref.keys(),"R7 exact sets")
    out=[]
    for key,counts in sorted(observed.items()):
        ed,sh,panel,core=key
        sums=[]
        for y in "nl":
            k=counts[y,"o"]+counts[y,"qo"]
            sums.extend((counts[y,"-"]+k,k))
        check(sums==[int(ref[key][k]) for k in ("a","u","b","v")],"R7 cell "+repr(key))
        an,a,bn,b=sums
        # There is no indication which side gets the o instances in the export.
        c=counts["n","o"]+counts["l","o"]
        if an and bn:
            out.append(dict(edition=ed,sheet=sh,panel=panel,core=core,
                            n_all=an,l_all=bn,n_pref=a,l_pref=b,o_total=c))
    return out,len(ref)


def support(rows):
    matched=[r for r in rows if r["n_pref"]*r["l_pref"]>0]
    good=[r for r in matched if 0<r["o_total"]<r["n_pref"]+r["l_pref"]]
    info=sorted({r["sheet"] for r in good})
    count=[sum(r[y+"_pref"] for r in matched) for y in "nl"]
    low=high=den=F(0)
    for r in matched:
        a,b,c=(r[v] for v in ("n_pref","l_pref","o_total"))
        den+=F(a*b,a+b)
        low+=max(0,c-b)-F(a*c,a+b)
        high+=min(a,c)-F(a*c,a+b)
    return dict(total_cells=len(rows),paired_cells=len(matched),informative_cells=len(good),
                n=count[0],l=count[1],sheet_ids=info,informative_sheets=len(info),
                min_sign_tail=str(F(1,2**len(info))),overlap=str(den),
                low_pp=round(float(100*low/den),6) if den else None,
                high_pp=round(float(100*high/den),6) if den else None,
                sufficient=min(count)>=40 and len(good)>=15 and len(info)>=6)


def build(root,out):
    marg,checked=margins(root)
    by_ed={ed:support([r for r in marg if r["edition"]==ed]) for ed in ED}
    out.mkdir(exist_ok=False)
    put(out/"margins.csv",marg)
    save(out/"support.json",dict(checked_R7_cells=checked,readings=by_ed))
    print("Round 7 cells checked",checked)
    for ed,r in by_ed.items():
        print(ed,r["n"],r["l"],r["informative_cells"],r["informative_sheets"],
              r["low_pp"],r["high_pp"],r["sufficient"])


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("python3 -I -B frame.py REPO NEW_FOLDER")
    build(Path(sys.argv[1]),Path(sys.argv[2]))

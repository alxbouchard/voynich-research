"""Optional check on GC2a-n in its own alphabet. Never transfer gap labels."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import re

from corpus import check, records, dump, RECORD, PLAIN

GC_HASH = "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f"


def check_source(path):
    raw=path.read_bytes()
    check(sha256(raw).hexdigest()==GC_HASH, "Wrong GC release")
    lines=raw.decode("ascii").splitlines()
    items={}
    for n,l in enumerate(lines,1):
        m=RECORD.fullmatch(l)
        if not m or m[4]!="P0":
            continue
        loc=m[1]+"."+m[2]
        check(loc not in items,"Repeated line")
        items[loc]=(n,m[3],re.sub(r"<[!@$][^>]*>","",m[5]))
    return items


def eligible(pair):
    a,b=pair
    return (b and a.regular and b.regular and set(a.edges)<=set(".")
            and set(b.edges)<=set(".") and len(a.words)==len(b.words))


def pairs(zl,it,gc,pilot):
    """Examine only ordinary text, without an interruption in any edition."""
    for a in zl:
        b=it.get(a.loc)
        if a.pilot!=pilot or not eligible((a,b)) or a.loc not in gc:
            continue
        _,loc,text=gc[a.loc]
        if loc not in "+@*" or re.search(r"<|,",text):
            continue
        ws=text.split(".")
        if len(ws)!=len(a.words):
            continue
        for w,u,v in zip(a.words,b.words,ws):
            if w==u and PLAIN(w) and re.fullmatch(r"[a-zA-Z0-9]+",v):
                yield w,v


def run(data,path,out):
    gc=check_source(path)
    zl=records(data,"ZL")
    it={a.loc:a for a in records(data,"IT")}
    summary={"hash":GC_HASH, "P0":len(gc),
             "marked":sum(t.count("<->") for n,l,t in gc.values()),
             "misaligned":sum(t.count("<~>") for n,l,t in gc.values())}
    check(summary["P0"]==3885 and summary["marked"]==0 and summary["misaligned"]==0,
          "Review GC support before any transfer")
    chars={"y":"9","o":"o","qo":"4o"}
    for pilot in (True,False):
        p=list(pairs(zl,it,gc,pilot))
        eva=re.compile(r"(qo|o|y)([kt]).+")
        mapping={k:Counter() for k in "kt"}
        for w,v in p:
            if (m:=eva.fullmatch(w)) and v.startswith(chars[m[1]]) and len(v)>=len(chars[m[1]])+2:
                mapping[m[2]][v[len(chars[m[1]])]]+=1
        if pilot:
            second={k:max(sorted(table),key=table.get) for k,table in mapping.items()}
            check(len(set(second.values()))==2,"Distinct letters")
        gc_family=re.compile(r"(4o|o|9)(["+re.escape("".join(second.values()))+r"]).+")
        match={}
        for letter, code in (chars|second).items():
            j=1 if letter in chars else 2
            fwd=rev=both=0
            for w,v in p:
                m=eva.fullmatch(w)
                g=gc_family.fullmatch(v)
                present=bool(m and m[j]==letter)
                other=bool(g and g[j]==code)
                fwd+=int(present)
                rev+=int(other)
                both+=int(present and other)
            match[letter]=dict(code=code,eva_count=fwd,v101_count=rev,agree=both,
                               passes=min(fwd,rev)>=20 and 5*both>=4*max(fwd,rev))
        summary["pilot" if pilot else "other"]={"pairs":len(p),"agreement":match}
    summary["map_pass"]=all(s["passes"] for k in ("pilot","other")
                            for s in summary[k]["agreement"].values())
    summary["transfer"]="stopped_no_GC_gap_markers"
    dump(out,"gc.json",summary)
    print(summary)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("data",type=Path)
    p.add_argument("gc",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    run(a.data,a.gc,a.out)

"""ASCII metadata inventory and Currier-initial consistency. No new significance tests."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re

from corpus import INI, PAGE, PLAIN, PILOT, RECORD, check, dump, records, table

PINS = {"CD2a":"edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5",
        "FG2a":"a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06"}


def other_text(folder,ed):
    raw=(folder/(ed+"-n.txt")).read_bytes()
    check(sha256(raw).hexdigest()==PINS[ed], "Version "+ed)
    result={}
    for number,l in enumerate(raw.decode("ascii").splitlines(),1):
        if l.startswith("#") or not l:
            continue
        if PAGE.match(l):
            q=re.search(r"\$Q=([A-Z])",l)[1]
            continue
        m=RECORD.fullmatch(l)
        check(m is not None, ed+" format")
        if m[4]!="P0":
            continue
        loc=m[1]+"."+m[2]
        check(loc not in result,loc)
        t=re.sub(r"<[!@$][^>]*>","",m[5])
        opening=t.startswith("<%>")
        fields=re.split(r"(<->|<~>|[.,])",t.removeprefix("<%>"))
        result[loc]=(q,number,opening,fields[::2],
                     tuple({"<->":"D","<~>":"U"}.get(k,k) for k in fields[1::2]))
    return result


def cross(pairs, char, code):
    # Forward and reverse comparison, restricted to aligned P0 text.
    n=sum(k for (x,y),k in pairs.items() if x in char)
    m=sum(k for (x,y),k in pairs.items() if y in code)
    good=sum(k for (x,y),k in pairs.items() if x in char and y in code)
    return dict(code=code,total_EVA=n,total_CD=m,agree=good,
                passes=min(n,m)>=20 and 5*good>=4*max(n,m))


def align(cd,zl,it,pilot):
    pairs=Counter()
    for loc,(q,n,start,ws,edges) in cd.items():
        a,b=zl.get(loc),it.get(loc)
        if (q in PILOT)!=pilot or not a or not b:
            continue
        if set(edges)-{"."} or edges!=a.edges or edges!=b.edges:
            continue
        for x,y,z in zip(a.words,b.words,ws):
            if x==y and PLAIN(x) and re.fullmatch("[A-Z0-9]+",z):
                pairs[x[0],z[0]]+=1
    return pairs


def run(data,folder,out):
    cd=other_text(folder,"CD2a")
    fg=other_text(folder,"FG2a")
    zl={x.loc:x for x in records(data,"ZL")}
    it={x.loc:x for x in records(data,"IT")}
    result={}
    for k,lines in (("CD",cd),("FG",fg)):
        counts=Counter()
        for q,n,start,ws,edges in lines.values():
            if not start and "D" in edges:
                counts[q]+=edges.count("D")
        result[k]=dict(p0=len(lines),marked=sum(e.count("D") for *_,e in lines.values()),
                       continuation_by_quire=counts,
                       misaligned=sum(e.count("U") for *_,e in lines.values()))
    check(not result["FG"]["marked"] and len(result["CD"]["continuation_by_quire"])==5,
          "Availability changed")
    for pilot in (True,False):
        pairs=align(cd,zl,it,pilot)
        if pilot:
            codes={c:max(sorted({y for x,y in pairs if x==c}),key=lambda z:pairs[c,z])
                   for c in INI}
        result["pilot" if pilot else "other"]={
            "pairs":sum(pairs.values()), **{c:cross(pairs,c,codes[c]) for c in codes},
            "combined":cross(pairs,INI,"".join(sorted(set(codes.values()))))}
    keep=[]
    for loc,(q,n,start,ws,edges) in cd.items():
        if "D" not in edges:
            continue
        a,b=zl.get(loc),it.get(loc)
        for i,e in enumerate(edges):
            if e!="D":
                continue
            z=ws[i+1][0]
            shared=bool(a and b and start==a.opening==b.opening and
                        len(edges)==len(a.edges)==len(b.edges) and all(
                        (e if e in "DU" else ".")==
                        (x if x in "DU" else ".")== (y if y in "DU" else ".")
                        for e,x,y in zip(edges,a.edges,b.edges)))
            row=dict(loc=loc,source_row=n,field=i+2,opening=int(start),
                     CD=z,candidate=int(z in codes.values()),same_layout=int(shared),
                     ZL=a.words[i+1][0] if shared and PLAIN(a.words[i+1]) else "-",
                     IT=b.words[i+1][0] if shared and PLAIN(b.words[i+1]) else "-")
            keep.append(row)
    table(out,"currier.csv",keep)
    for key,start in (("continuation",0),("opening",1)):
        rows=[r for r in keep if r["opening"]==start]
        result[key]=dict(n=len(rows),candidates=sum(r["candidate"] for r in rows),
                         unknown=sum(r["CD"]=="?" for r in rows),
                         matched_layout=sum(r["same_layout"] for r in rows),
                         candidates_at=[r["loc"] for r in rows if r["candidate"]])
    dump(out,"other.json",result)
    print(result)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("data",type=Path)
    p.add_argument("folder",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    run(a.data,a.folder,a.out)

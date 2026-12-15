"""Recompute the published Suf2 diagnostic and audit exactly which joins it used.

All PR values are numeric reference data from marceloadryao, PR 7, 5b9e144,
resultats/summary.json (Git blob 75dc2a1ac7536b888852a4094fd0c2617c9c0a06).
Only rounded values known before the audit are asserted. See METHODS.md.
"""
from collections import Counter,defaultdict
from fractions import Fraction
import json
import re
import sys
import numpy as np

from lines155 import HERE,FILES,Line,read,getfile,eligible,hit,write,OUT

REF = {
    "ZL_B": (82,22869,1.2237,14.81,1.2082,3.30),
    "IT_B": (82,22584,1.2138,12.60,1.1646,1.97),
    "ZL_A": (114,10772,1.4408,13.64,1.2587,2.63),
    "v4": (83,23039,0.9429,-3.12,0.8486,-2.49)
}


def original(ed,lang):
    # Re-create the contributor's reader including its treatment of gaps.
    by_number = {x.row:x for x in read(ed)}
    out = []
    for n,line in enumerate(getfile(ed).decode("utf8","ignore").splitlines(),1):
        if n not in by_number:
            continue
        x=by_number[n]
        if x.lang!=lang or x.code[1]!="P":
            continue
        m=re.match(r"^<(f\d+[rv]\d*)\.(\d+),([^>]+)>\s+(.*)$",line)
        if not m:
            continue
        assert x.loc == m[1]+"."+m[2]
        text=re.sub(r"<[^>]*>","",m[4])
        text=re.sub(r"\[([^:\]]+):[^\]]*\]",r"\1",text)
        text=re.sub(r"@\d+;|[{}]","",text)
        words=[re.sub("[^a-z]","",p.lower()) for p in re.split(r"[.,\s]+",text) if "?" not in p]
        words=[w for w in words if w]
        if words:
            out.append((x,words))
    return out


def v4():
    # These are the existing project scripts on main, not imported PR files.
    folder=HERE.parent/"2026-12-19-fabrication"
    sys.path.insert(0,str(folder))
    import fabriquer3 as three
    import fabriquer4 as four
    settings=json.loads((folder/"REGLAGES4.json").read_text())
    mp,bank,_,marks=four.section("B",settings["reserve"])
    three.CHAINE.clear()
    three.CHAINE.update(three.apprendre(bank))
    pages=four.fabriquer(mp,bank,settings,marks,graine=42)
    out=[]
    p=0
    for j,pg in enumerate(pages):
        tag="gen"+str(j)
        assert len(pg)==len(mp[j])
        for i,line in enumerate(pg):
            assert line and all(re.fullmatch("[a-z]+",s) for s in line)
            start = i==0 or mp[j][i][1]
            p+=int(start)
            x=Line(tag+"."+str(i),len(out)+1,tag,"sim",tag,"sim","B","@P0" if start else "+P0","",p)
            out.append((x,line))
    return out


def issue(x,y):
    if x.ends or y.starts or x.par!=y.par:
        return "different_paragraph"
    if x.same or y.same:
        return "touches_shared_line"
    if x.code[1:]!="P0" or y.code[1:]!="P0":
        return "non_P0"
    if x.hand!=y.hand:
        return "hand_change"
    if not x.par:
        return "unpaired"
    return "other"


def adjacent(data):
    same=[]
    cross=[]
    prev=None
    for x,words in data:
        same.extend((x,x,a,b) for a,b in zip(words,words[1:]) if eligible(a,b))
        if prev and prev.page==x.page and x.code[0] not in "@*":
            a,b=last,words[0]
            if eligible(a,b):
                cross.append((prev,x,a,b))
        prev,last=x,words[-1]
    return same,cross


def expected(pairs,by_page=False):
    # Exact permutation mean of the right suffix list with a fixed left list.
    strata=defaultdict(list)
    for x,y,a,b in pairs:
        key=(x.page,x.hand,y.hand) if by_page else None
        strata[key].append((a[-2:],b[-2:]))
    total=Fraction(0)
    for group in strata.values():
        l,r=map(Counter,zip(*group))
        total+=Fraction(sum(l[k]*r[k] for k in l),len(group))
    return float(total)


def summary(src,stage,pairs):
    count=sum(hit(a,b) for x,y,a,b in pairs)
    base=expected(pairs)
    local=expected(pairs,True)
    return dict(source=src,stage=stage,eligible=len(pairs),matches=count,
                global_expected=round(base,6),global_ratio=round(count/base,6),
                page_expected=round(local,6),page_ratio=round(count/local,6))


def as_pr(pairs,rng):
    a,b=map(np.array,zip(*[(u[-2:],v[-2:]) for _,_,u,v in pairs]))
    score=int((a==b).sum())
    null=np.array([np.count_nonzero(a==rng.permutation(b)) for i in range(40)])
    return score,round(float(null.mean()),4),round(float(score/null.mean()),4),round(float((score-null.mean())/null.std(ddof=1)),2)


def main():
    check=[]
    audit=[]
    changes=[]
    sources=[(ed+"_"+lang,original(ed,lang)) for ed in FILES for lang in ("B","A")]
    sources.append(("v4",v4()))
    for src,data in sources:
        rng=np.random.default_rng(42)
        same,cross=adjacent(data)
        n_pages=len({x.page for x,_ in data})
        n_words=sum(len(w) for x,w in data)
        tested=[n_pages,n_words]
        for label,arr in [("intra",same),("across",cross)]:
            obs,mean,r,z=as_pr(arr,rng)
            check.append(dict(source=src,place=label,pages=n_pages,tokens=n_words,eligible=len(arr),
                observed=obs,mean40=mean,ratio40=r,z40=z,reference_available=int(src in REF)))
            tested.extend([r,z])
        if src in REF:
            assert tuple(tested)==REF[src],(src,tested,REF[src])
        audit.append(summary(src,"published_join_selection",cross))
        if src=="v4":
            continue
        subset=[]
        clean=[]
        for x,y,a,b in cross:
            status=issue(x,y)
            within=status!="different_paragraph" and bool(x.par)
            if within:
                subset.append((x,y,a,b))
            if within and not x.same and not y.same:
                clean.append((x,y,a,b))
            changes.append(dict(source=src,from_locus=x.loc,to_locus=y.loc,line1=x.row,line2=y.row,
                left=a,right=b,match=hit(a,b),mark1=x.code,mark2=y.code,end_marker=int(x.ends),
                start_marker=int(y.starts),reason=status,keep_par=int(within),
                keep_noshared=int(within and not x.same and not y.same)))
        audit.append(summary(src,"paragraph_markers",subset))
        audit.append(summary(src,"markers_no_shared",clean))
    write("replication",check)
    write("margins",audit)
    write("pr_joins",changes)
    print((OUT/"replication.csv").read_text())
    print((OUT/"margins.csv").read_text())


if __name__=="__main__":
    main()

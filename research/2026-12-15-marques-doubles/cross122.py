"""Weaker upper bound from single-symbol counts, plus local interval witnesses.
This calculation never enumerates multi-marker sets.
"""
from targets122 import *
from recopy122 import sets,windows


def single(groups):
    budget=len(groups)//100
    starts=Counter(w[0] for w in groups)
    allcounts=Counter(''.join(groups))
    seen=Counter()
    for w in groups:
        seen.update(set(zip(w,w[1:])))
    allowed=[]
    for marker in sorted(allcounts):
        if starts[marker]>budget or seen[marker,marker]>budget:
            continue
        req=[x for x in allcounts if seen[x,marker]>budget]
        if len(req)>9:
            continue
        optional=0
        for b in req:
            plain=sum(b in w.replace(b+marker,'_') for w in groups)
            optional+=plain>budget
        if optional<=3:
            allowed.append(marker)
    top=sorted(allowed,key=lambda c:(-allcounts[c],c))[:4]
    return ''.join(top),sum(allcounts[m] for m in top)


def verify():
    orig=read('bounds.csv')
    rows=[]
    for tr,field,level,n,groups,first,last in strata():
        for way in ('right','left'):
            seq=groups if way=='right' else [g[::-1] for g in groups]
            syms=sum(map(len,seq))
            top,qty=single(seq)
            ref=orig[len(rows)]
            assert [ref[f] for f in ('transcription','stratum','level','direction')]==[tr,field,level,way]
            assert int(ref['exact'])<=int(ref['upper'])<=qty
            rows.append(dict(transcription=tr,stratum=field,level=level,direction=way,
                        signs=top,count=qty,symbols=syms,percent=round(100*qty/syms,6)))
    assert len(rows)==len(orig)
    write('independent.csv',rows)
    # Post-measure check: can a single fully concordant page contradict a common marker?
    by=defaultdict(list)
    for tr,l,row in sets():
        if tr=='ZI-char' and all(row):
            by[l.page].append((l.loc,row,l.breaks))
    results=[]
    totals=[]
    for page,obs in by.items():
        spans=list(windows(obs))
        if not spans:
            continue
        admitted=sorted(set.intersection(*(set(s) for a,b,s,v in spans)))
        totals.append(dict(page=page,nwindows=len(spans),common=''.join(admitted)))
        if not admitted:
            ex=next((comb for k in (2,3) for comb in itertools.combinations(spans,k)
                     if not set.intersection(*(set(s) for a,b,s,v in comb))),None)
            assert ex
            for loc,j,s,w in ex:
                results.append(dict(page=page,locus=loc,start=j+1,groups='.'.join(w),signs=s))
    write('same_page.csv',totals)
    write('same_examples.csv',results)
    print(len(rows),'bounds,',len(totals),'pages,',len(set(r['page'] for r in results)),'failures')


if __name__=='__main__':
    verify()

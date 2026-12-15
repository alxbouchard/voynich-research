"""Independent production of the candidate relations and exact optima by elimination."""
from relations153 import *

def alternate_parse(pairs,blocks,m):
    result={}
    for j,block in blocks.items():
        t=set()
        for x in pairs[j]:
            abc=sorted(set(x))
            for lengths in itertools.product(range(1,2 if m=='stream' else 3),repeat=len(abc)):
                sizes=dict(zip(abc,lengths))
                cuts=list(itertools.accumulate([0]+[sizes[a] for a in x]))
                n=cuts[-1]
                for w in block:
                    if m=='word' and len(w)!=n:continue
                    for p in range(len(w)+1-n):
                        assignments={(s,w[p+l:p+r]) for s,l,r in zip(x,cuts,cuts[1:])}
                        if len(assignments)==len(abc):t.add(tuple(sorted(assignments)))
        result[j]=t
    return result

def alternate_max(rows):
    # Eliminate a sign used by several rows. A choice without a shared sign
    # never needs a constrained value for that sign. Variables interact only
    # through equality, so any otherwise unlisted value is dominated.
    @lru_cache(maxsize=100000)
    def branch(family):
        good=sum(() in v for v in family)
        family=tuple(v for v in family if v and () not in v)
        if len(family)<=1:return good+len(family)
        sizes=Counter(x for v in family for x in {a for y in v for a,b in y})
        pivot,count=max(sizes.items(),key=lambda it:(it[1],it[0]))
        if count==1:return good+len(family)
        common={a for a,n in sizes.items() if n>1}
        if len(common)<len(sizes):
            def strip_private(v):
                return tuple(sorted({tuple((a,b) for a,b in y if a in common) for y in v}))
            return good+branch(tuple(strip_private(v) for v in family))
        choices=Counter(b for v in family for y in v for a,b in y if a==pivot)
        best=0
        for b in sorted(choices,key=lambda s:(-choices[s],s)):
            new=[]
            for v in family:
                val={tuple((a,d) for a,d in y if a!=pivot) for y in v if all(a!=pivot or d==b for a,d in y)}
                if val:new.append(tuple(sorted(val)))
            if len(new)>best:best=max(best,branch(tuple(new)))
            if best==len(family):break
        return good+best
    ans=branch(tuple(tuple(sorted(v)) for v in rows.values()))
    branch.cache_clear()
    return ans

def smaller(rows,subset):
    return {i:rows[i] for i in subset}

def verify_independent(labels,targets,m,rows):
    check=alternate_parse(labels,targets,m)
    assert {i:set(a) for i,a in rows.items()}==check
    return check

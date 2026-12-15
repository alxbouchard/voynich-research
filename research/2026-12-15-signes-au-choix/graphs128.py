"""Exact certificates on the pair exclusions, using only Python standard library."""
from functools import cache
from itertools import combinations


def bits(mask):
    while mask:
        v=mask&-mask
        mask^=v
        yield v.bit_length()-1


def components(m,graph):
    while m:
        reach=m&-m
        m^=reach
        c=reach
        while reach:
            t=reach&-reach
            rest=graph[t.bit_length()-1]&m
            c|=rest
            m^=rest
            reach=(reach^t)|rest
        yield c


def maximum_clique(graph,w):
    @cache
    def best(m):
        if not m:
            return 0,0
        # Minimum degree first. A universal vertex with positive weight must be taken.
        available=list(bits(m))
        deg=[((graph[i]&m).bit_count(),i) for i in available]
        top,i=max(deg)
        if top==len(deg)-1:
            cost,c=best(m^(1<<i))
            return cost+w[i],c|(1<<i)
        _,i=min(deg)
        a,b=best(m^(1<<i))
        if sum(w[j] for j in bits(graph[i]&m))+w[i]<=a:
            return a,b
        x,y=best(m&graph[i])
        return max((a,b),(x+w[i],y|(1<<i)))
    out=best((1<<len(w))-1)
    best.cache_clear()
    return out


def color(graph,clique):
    # Exact first feasible k. The clique fixes the first colours up to renaming.
    n=len(graph)
    taken=list(bits(clique))
    waiting=((1<<n)-1)^clique
    for k in range(len(taken),n+1):
        groups=[1<<j for j in taken]+[0]*(k-len(taken))
        def solve(m):
            if not m:
                return groups[:]
            def options(i):
                return [j for j,t in enumerate(groups) if not t&graph[i]]
            j=min(bits(m),key=lambda i:(len(options(i)),-(m&graph[i]).bit_count(),i))
            for b in options(j):
                used=groups[b]
                groups[b]|=1<<j
                sol=solve(m^(1<<j))
                if sol:
                    return sol
                groups[b]=used
                if not used:
                    break
            return []
        result=solve(waiting)
        if result:
            return result
    raise RuntimeError()


def matching(graph,cert=True):
    size=len(graph)
    m=(1<<size)-1
    @cache
    def solve(s):
        if s.bit_count()<=1:
            return ()
        sub=list(components(s,graph))
        if len(sub)>1:
            return sum((solve(c) for c in sub),())
        a=min(bits(s),key=lambda i:(s&graph[i]).bit_count())
        left=s^(1<<a)
        possible=s.bit_count()//2
        best=()
        for b in bits(graph[a]&left):
            pair=((a,b),)+solve(left^(1<<b))
            if len(pair)>len(best):
                best=pair
                if len(best)==possible:
                    return best
        if (graph[a]&left).bit_count()>1 and left.bit_count()//2>len(best):
            alt=solve(left)
            if len(alt)>len(best):
                best=alt
        return best
    pairs=solve(m)
    def odd(s):
        return sum(c.bit_count()%2 for c in components(s,graph))
    removed=0
    if cert and odd(m)<size-2*len(pairs):
        # Neighbours of vertices exposable by some maximum matching.
        loose=sum(1<<i for i in bits(m) if len(solve(m^(1<<i)))==len(pairs))
        for i in bits(loose):
            removed|=graph[i]
        removed&=m^loose
    solve.cache_clear()
    n_odd=odd(m^removed)
    if cert:
        assert size-2*len(pairs)==n_odd-removed.bit_count()
    return pairs,removed,n_odd


def bounds(mass,rows,mode,full=True):
    alphabet=''.join(sorted(mass))
    w=[mass[i] for i in alphabet]
    n=len(w)
    graph=[0]*n
    for r in rows:
        if int(r[mode]):
            a=alphabet.index(r['a'])
            b=alphabet.index(r['b'])
            graph[a]|=1<<b
            graph[b]|=1<<a
    allpairs=(1<<n)-1
    complement=[allpairs^t^(1<<i) for i,t in enumerate(graph)]
    number,clique=maximum_clique(graph,[1]*n)
    def name(m):
        return ''.join(alphabet[i] for i in bits(m))
    result=dict(signs=n,letters=sum(w),incompatible=sum(g.bit_count() for g in graph)//2,
                distinct=number,witness=name(clique))
    if not full:
        return result
    amount,high=maximum_clique(graph,w)
    groups=color(graph,clique)
    pairs,removed,odd=matching(complement)
    assert (all(graph[i]&(1<<j) for s in (high,clique) for i,j in combinations(bits(s),2))
        and sum(w[i] for i in bits(high))==amount and clique.bit_count()==number)
    assert len({j for pair in pairs for j in pair})==2*len(pairs)
    assert all((1<<j)&complement[i] for i,j in pairs)
    assert sum(groups)==allpairs and sum(g.bit_count() for g in groups)==n
    assert all(not g&graph[i] for g in groups for i in bits(g))
    result.update(min_groups=len(groups),coloring=' '.join(map(name,groups)),mass=amount,mass_witness=name(high),
                at_most=sum(w)-amount,share=round((sum(w)-amount)/sum(w),9),pairs=len(pairs),
                matching=' '.join(alphabet[a]+alphabet[b] for a,b in pairs),
                cut=name(removed),components_odd=odd,minimum_for_two=n-len(pairs))
    return result

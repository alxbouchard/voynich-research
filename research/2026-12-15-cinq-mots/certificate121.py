"""Independent solution count from incidence columns for the no-hole case."""
from herbal121 import *


def cert(groups,hints,mode):
    seen=defaultdict(list)
    for rank,g in enumerate(groups,1):
        if '*' in g and mode=='clean':
            continue
        if len(g)==len(set(g)):
            seen[bag(g)].append(rank)
    def cols(words):
        return sorted(tuple(x in w for w in words) for x in set(''.join(words)))
    def align(words,roots):
        return all(len(set(a)&set(b))==len(set(x)&set(y))
            for a,x in zip(words,roots) for b,y in zip(words,roots))
    goal=cols(hints)
    order=(2,3,1,4,0)
    vals=tuple(hints[i] for i in order)
    count=0
    accepted=[]
    def visit(words):
        nonlocal count
        n=len(words)
        if n==len(vals):
            assert cols(words)==cols(vals)
            row=tuple(words[order.index(i)] for i in range(n))
            count+=math.prod(len(seen[g]) for g in row)
            accepted.append(row)
            return
        for g in sorted(seen):
            if g in words or len(g)!=len(vals[n]):
                continue
            ext=words+(g,)
            if align(ext,vals[:n+1]) and cols(ext)==cols(vals[:n+1]):
                visit(ext)
    visit(())
    mult=math.prod(math.factorial(v) for v in Counter(goal).values())
    assert mult==2
    return len(accepted),count,mult,sorted(accepted)


def main():
    tab={(x['test'],x['star']):x for x in h.read(OUT/'fits.csv')}
    groups_by_page=defaultdict(list)
    for x in h.read(OUT/'inputs.csv'):
        groups_by_page[x['test']].append(x['group'])
    res=[]
    placements=[]
    for name,groups in groups_by_page.items():
        assert len(groups)==72
        for mode in ('literal','clean'):
            n,p,m,rows=cert(groups,HINTS,mode)
            x=tab[name,mode]
            assert (n,p,n*m,p*m)==tuple(int(x[k]) for k in ('coordinates','placements','keys','placements_with_keys'))
            sol=matches(groups,HINTS,mode)
            assert sorted(set(coords for coords,k in sol))==rows
            res.append(dict(test=name,star=mode,coordinates=n,placements=p,keys=n*m))
            if name=='G-OM':
                for row in rows:
                    pos=[[str(j+1) for j,g in enumerate(groups) if bag(g)==b] for b in row]
                    for loc in itertools.product(*pos):
                        placements.append(dict(star=mode,ranks=' '.join(loc),
                                groups=' '.join(groups[int(k)-1] for k in loc),
                                extra=next(iter(set(row[3])-set(row[2])))))
    assert all(p['extra']=='9' for p in placements)
    h.write(OUT/'audit.csv',res)
    h.write(OUT/'main_positions.csv',placements)
    print(len(res),'cross-checks with full incidence signatures. OK')


if __name__=='__main__':
    main()

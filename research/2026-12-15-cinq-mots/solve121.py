"""Exact order-free, position-free local constraints. No vocabulary or ranking."""
import sys,itertools,math,random,hashlib,os,re
from collections import Counter,defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
sys.path.insert(0,str(HERE.parent/'2026-12-14-cle-hebraique'))
import hebrew118 as h
from hebrew118 import bag
HINTS=tuple('הצר איכר אור אויר אש'.split())
SIZES=tuple(map(len,HINTS))
SEED=1211512
assert SIZES==(3,4,3,4,2) and len(set(''.join(HINTS)))==8


def options(groups,hints,mode='literal'):
    assert mode in ('literal','clean','holes')
    assert all(len(set(w))==len(w) for w in hints)
    assert len({bag(w) for w in hints})==len(hints)
    # Ranks 1 based. Equal bags get an exact multiplicity, not extra keys.
    sites=defaultdict(list)
    for i,g in enumerate(groups,1):
        if '*' in g and mode=='clean':
            continue
        signed=bag(g.replace('*','') if mode=='holes' else g)
        if len(signed)==len(set(signed)):
            sites[bag(g)].append(i)
    choices=[]
    for w in hints:
        choices.append([(b,tuple((b.replace('*','') if mode=='holes' else b)))
                        for b in sorted(sites) if len(b)==len(w)])
    return sites,choices


def solve(groups,hints,mode='literal',inject=True,start=None):
    """Yield bag ranks and partial code->letter maps, exactly once.

    Unreadable positions ('holes') can supply any residual letters with
    no consistency requirement. Every visible sign is still deterministic.
    """
    sites,pools=options(groups,hints,mode)
    key={} if start is None else dict(start)
    used=set(key.values())
    if inject and len(used)!=len(key):
        return
    chosen=['']*len(hints)
    # Select a fixed search order, preferring nested constraints.
    order=[]
    seen=set()
    while len(order)<len(hints):
        i=min((i for i in range(len(hints)) if i not in order),
              key=lambda j:(-len(seen.intersection(hints[j])),len(pools[j])*math.factorial(len(hints[j])),j))
        order.append(i)
        seen.update(hints[i])
    def visit(t):
        if t==len(order):
            yield tuple(chosen),tuple(sorted(key.items()))
            return
        i=order[t]
        w=hints[i]
        if inject and mode!='holes':
            needed={s for s,c in key.items() if c in w}
        else:
            needed=set()
        for b,symbols in pools[i]:
            if chosen.count(b)>=len(sites[b]) or not needed.issubset(symbols):
                continue
            left=list(w)
            new=[]
            for s in symbols:
                if s in key:
                    c=key[s]
                    if c not in left:
                        break
                    left.remove(c)
                else:
                    new.append(s)
            else:
                free=[c for c in left if not inject or c not in used]
                if len(free)<len(new):
                    continue
                chosen[i]=b
                for vals in itertools.permutations(free,len(new)):
                    for s,v in zip(new,vals):
                        key[s]=v
                    if inject:
                        used.update(vals)
                    yield from visit(t+1)
                    for s in new:
                        del key[s]
                    if inject:
                        used.difference_update(vals)
                chosen[i]=''
    yield from visit(0)


def fmt(key):
    return ' '.join(f'{s}={c}' for s,c in key)


def matches(groups,hints,mode='literal',start=None):
    return sorted(solve(groups,hints,mode,True,start))


def stats(groups,hints,pairs,mode='literal'):
    sites,_=options(groups,hints,mode)
    locs=sorted({loc for loc,key in pairs})
    keys=sorted({key for loc,key in pairs})
    count=lambda a:math.prod(math.perm(len(sites[b]),m) for b,m in Counter(a).items())
    pos=[sorted({i for loc in locs for i in sites[loc[j]]}) for j in range(len(hints))]
    fixed=sorted(set.intersection(*(set(k) for k in keys))) if keys else []
    assert len(set(pairs))==len(pairs)
    return dict(keys=len(keys),coordinates=len(locs),placements=sum(map(count,locs)),
                placements_with_keys=sum(count(loc) for loc,k in pairs),
                pairs=len(pairs),forced_positions=sum(len(x)==1 for x in pos),
                forced_values=len(fixed),mapping=fmt(fixed)),pos,keys


def predict(groups,hints,keys):
    """Return one row per new and fully determined sign bag. No completion."""
    if not keys:
        return
    maps=[dict(k) for k in keys]
    common=set.intersection(*(set(k) for k in maps))
    trained=set(map(bag,hints))
    seen=set()
    for rank,g in enumerate(groups,1):
        if '*' in g or bag(g) in seen or not common.issuperset(g):
            continue
        seen.add(bag(g))
        poss={bag(''.join(key[c] for c in g)) for key in maps}
        if len(poss)==1 and not poss.intersection(trained):
            yield rank,poss.pop()


def check(groups,hints,pair,mode='literal',inject=True):
    loc,key=pair
    tab=dict(key)
    if inject:
        assert len(set(tab.values()))==len(tab)
    assert len(loc)==len(hints) and not Counter(loc)-Counter(map(bag,groups))
    for b,w in zip(loc,hints):
        assert any(bag(g)==b for g in groups)
        assert len(b)==len(w)
        if mode=='clean':
            assert '*' not in b
        x=Counter(tab[s] for s in b if not (s=='*' and mode=='holes'))
        assert not x-Counter(w)
        assert mode=='holes' or x==Counter(w)

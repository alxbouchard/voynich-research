"""All injections of repeated roles, including the minimum cost with opaque cells."""
from corpus143 import BITS, SIGNS, books
from collections import Counter, defaultdict
from functools import lru_cache


def domains(roles,words,exclusive=False):
    return {r:tuple(w for w,z in sorted(words.items()) if z==s or (not exclusive and z&s==s))
            for r,s in roles.items()}


@lru_cache(maxsize=65000)
def receive(options,forbidden=None):
    # An augmenting-path maximum matching. For feasibility, k words per role suffice
    # for k roles. One extra word covers a single excluded candidate.
    pair={}
    def find(i,visited):
        for w in options[i]:
            if w==forbidden or w in visited:
                continue
            visited.add(w)
            if w not in pair or find(pair[w],visited):
                pair[w]=i
                return True
        return False
    return sum(find(i,set()) for i in range(len(options)))


def keep(options):
    k=len(options)
    return tuple(tuple(o[:k+1]) for o in options)


def match(dom):
    opts=keep(tuple(dom.values()))
    return receive(opts)


def admissible(dom):
    items=list(dom)
    if match(dom)!=len(items):
        return {r:() for r in items}
    out={}
    for r in items:
        other=keep(tuple(dom[t] for t in items if t!=r))
        out[r]=tuple(w for w in dom[r] if receive(other,w)==len(other))
    return out


def count_match(dom):
    # Process words only once, attaching each to at most one role.
    inv=defaultdict(int)
    for i,options in enumerate(dom.values()):
        for word in options:
            inv[word]|=1<<i
    dp=[1]+[0]*((1<<len(dom))-1)
    for role_mask in inv.values():
        for mask in range(len(dp)-1,-1,-1):
            if dp[mask]:
                rest=role_mask & ~mask
                while rest:
                    bit=rest & -rest
                    dp[bit|mask]+=dp[mask]
                    rest-=bit
    return dp[-1]


def result(dom):
    maximum=match(dom)
    n=count_match(dom)
    good=admissible(dom)
    assert (n>0)==(maximum==len(dom))==all(good.values())
    forced={r:ww[0] for r,ww in good.items() if len(ww)==1}
    assert (n==1)==(len(forced)==len(dom))
    return dict(maximum=maximum,complete=int(n>0),solutions=n,forced=len(forced)),good


def missing(mask,word,editions,words):
    return tuple((e,s) for e in editions for s,m in BITS.items()
                 if mask&m and not words[e].get(word,0)&m)


def wildcard(roles,words,cap,book):
    """One signature is a set of (edition,sign) repairs charged to a role.

    Each signature needs at most k lexical alternatives. k - 1 other roles
    cannot use them all. A fresh never-seen word is legal too.
    """
    editions=books(book)
    assert len(roles)>0
    bank=sorted(set().union(*(words[e] for e in editions)))
    bank+=['#'+str(i+1) for i in range(len(roles))]
    cost={}
    for r,m in roles.items():
        ways=defaultdict(list)
        for w in bank:
            bad=missing(m,w,editions,words)
            if all(cap.get(v,0)>0 for v in bad) and len(ways[bad])<len(roles):
                ways[bad].append(w)
        if not ways:
            return None,{}
        cost[r]=sorted((len(bad),bad,w) for bad,candidates in ways.items() for w in candidates)
    keys=sorted(cost,key=lambda r:(len(cost[r]),r))
    bound=[0]*(len(keys)+1)
    for i in reversed(range(len(keys))):
        bound[i]=bound[i+1]+cost[keys[i]][0][0]
    best,bestsol=10**6,{}
    use=Counter()
    taken=set()
    active={}
    def dfs(i,total):
        nonlocal best,bestsol
        if total+bound[i]>=best:
            return
        if i==len(keys):
            best,bestsol=total,dict(active)
            return
        r=keys[i]
        for n,bad,w in cost[r]:
            if total+n+bound[i+1]>=best:
                break
            if w in taken or any(use[v]>=cap[v] for v in bad):
                continue
            active[r]=(w,bad)
            taken.add(w)
            use.update(bad)
            dfs(i+1,total+n)
            use.subtract(bad)
            taken.remove(w)
            del active[r]
    dfs(0,0)
    if not bestsol:
        return None,{}
    assert len(set(w for w,bad in bestsol.values()))==len(roles)
    assert best==sum(len(bad) for w,bad in bestsol.values())
    assert all(missing(roles[r],w,editions,words)==bad for r,(w,bad) in bestsol.items())
    assert all(n<=cap[v] for v,n in Counter(v for w,bad in bestsol.values() for v in bad).items())
    return best,bestsol

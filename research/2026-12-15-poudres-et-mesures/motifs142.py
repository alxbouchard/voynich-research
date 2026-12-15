"""Necessary conditions only. No dictionary, key, word lengths or spacing supplied."""
from collections import Counter, defaultdict
from itertools import chain
from bisect import bisect_left
from functools import lru_cache

NEED=(5,2,1)
if not __debug__:raise RuntimeError("Use normal Python with assertions")


def witness(lists,amounts):
    """Place the disjoint intervals; one list for each class, sorted by end.
    An interval stores start, exclusive end and the amount. For C there may
    be different amount lengths, so index by *end* and scan to a fit.
    """
    if any(len(lst)<k for lst,k in zip(lists,NEED)):return None
    ends=[[p[1] for p in lst] for lst in lists]
    @lru_cache(None)
    def best(a,b,c):
        if not a+b+c:return 0,()
        winner=None
        for j,v in enumerate((a,b,c)):
            if not v:continue
            prev=best(a-(j==0),b-(j==1),c-(j==2))
            if prev is None:continue
            pos=bisect_left(ends[j],prev[0]+1)
            while pos<len(lists[j]) and lists[j][pos][0]<prev[0]:pos+=1
            if pos==len(lists[j]):continue
            start,end,q=lists[j][pos]
            if not winner or winner[0]>end:
                winner=end,prev[1]+((start,end,j,q),)
        return winner
    w=best(*NEED)
    if w is None:return None
    hits=w[1]
    if amounts is None:
        amounts=tuple(next(q for _,_,k,q in hits if j==k) for j in range(3))
    return amounts,hits


def spaced(words,free=False):
    """Exactly two fields per dose. '?' is never present in the observations.
    None is an invalid field. Wildcard replacements may equal fresh classes."""
    freq=Counter(words)
    unknown=freq.pop(None,0) if free else 0
    if not free:freq.pop(None,0)
    units=[s for s,n in freq.items() if n+unknown>=8]
    if unknown>=8:units.append('?u')
    for u in units:
        pairs=defaultdict(list)
        for i,(a,b) in enumerate(zip(words,words[1:])):
            if (b==u or (free and b is None)) and (a is not None or free):pairs[a].append(i)
        if sum(map(len,pairs.values()))<8:continue
        wild=pairs.pop(None,[])
        options=sorted(pairs)
        if wild:options+=['?a','?b','?c']
        def make(q):
            return [(t,t+2,q) for t in sorted(pairs.get(q,[])+wild)]
        for a in options:
            if len(pairs.get(a,[]))+len(wild)<5:continue
            for b in options:
                if b==a or len(pairs.get(b,[]))+len(wild)<2:continue
                for c in options:
                    if c in (a,b):continue
                    hit=witness([make(q) for q in (a,b,c)],(a,b,c))
                    if hit:
                        yield u,hit
                        break
                else:continue
                break
            else:continue
            break


def deficit(ws):
    freq=Counter(ws)
    missing=freq.pop(None,0)
    val=sorted(freq.values(),reverse=True)+[0,0,0]
    deficit=sum(max(0,r-n) for r,n in zip(NEED,val))
    return missing,val[0],deficit


def fits(starts,width,need=8):
    end=0
    for s in starts:
        if s>=end:
            end=s+width
            need-=1
            if not need:return True
    return False


def bases(s,minimum,prev,cap=None):
    """Occurrences as starts. Every longer solution has a shorter prefix.
    Width prev is a bound only; any barriers are checked at verification."""
    if len(s)<8*(minimum+prev):return
    options=defaultdict(list)
    for i in range(prev,len(s)-minimum+1):
        w=s[i:i+minimum]
        if '|' not in w:options[w].append(i)
    n=minimum
    while options:
        nxt=defaultdict(list)
        for w,idx in options.items():
            if len(idx)<8 or not fits(idx,n+prev):continue
            yield w,idx
            if n==cap:continue
            for i in idx:
                if i+n<len(s) and s[i+n]!='|':nxt[w+s[i+n]].append(i)
        n+=1
        options=nxt


def arbitrary(s,u,idx):
    """Suffices to keep amounts up to three characters: for a longer
    amount at least one of its last 1,2,3 characters differs from both
    other amounts. Replacing it everywhere cannot create an overlap."""
    before=Counter(s[i-1] for i in idx if s[i-1]!='|')
    if not before or max(before.values())<5 or sum(before.values())<8:return None
    avail=defaultdict(list)
    by_start={}
    for i in idx:
        opts=[]
        for m in range(1,min(3,i)+1):
            a=s[i-m:i]
            if a[0]=='|':break
            avail[a].append((i-m,i+len(u),a))
            opts.append(a)
        by_start[i]=opts
    for a,lst in avail.items():
        if len(lst)<5:continue
        for b,pair in avail.items():
            if a==b or len(pair)<2:continue
            if len(set(x[1] for x in chain(lst,pair)))<7:continue
            single=[]
            for i,opts in by_start.items():
                for q in opts:
                    if q!=a and q!=b:
                        single.append((i-len(q),i+len(u),q))
                        break
            hit=witness([lst,pair,single],None)
            if hit:return hit
    return None


def strokes(s,r,idx):
    """For a common tail R, both XXR copies must have a tandem repeat.
    The upper bound follows from fitting five R, one XR and two XXR."""
    upper=(len(s)-8*len(r))//5
    if upper<1:return
    doubles=defaultdict(list)
    for i in idx:
        for n in range(1,min(i//2,upper)+1):
            if s[i-n]!=s[i-2*n]:continue
            x=s[i-n:i]
            if '|' in x or x!=s[i-2*n:i-n]:continue
            doubles[x].append((i-2*n,i+len(r),x+x))
    for x,pair in doubles.items():
        if len(pair)<2:continue
        amounts=('',x+x,x)
        single=[(i-len(x),i+len(r),x) for i in idx if i>=len(x) and s[i-len(x):i]==x]
        if len(single)<3:continue
        zero=[(i,i+len(r),'') for i in idx]
        hit=witness([zero,pair,single],amounts)
        if hit:yield x,hit


def continuous(s,model,cap=None,one=False):
    prior=1 if model=='U' else 0
    found=set()
    for w,starts in bases(s,2-prior,prior,cap):
        if one and len(w) in found:continue
        if model=='U':
            hit=arbitrary(s,w,starts)
            if hit:
                yield w,'',hit
                found.add(len(w))
        elif model=='R':
            for x,hit in strokes(s,w,starts):
                yield w,x,hit
                found.add(len(w))
                if one:break
        else:raise ValueError


def verify(seq,suffix,hit,model,x='',free=False):
    amounts,hits=hit
    assert len(set(amounts))==3 and len(hits)==8
    assert tuple(Counter(j for _,_,j,q in hits)[j] for j in range(3))==NEED
    if model=='R':assert amounts==('',x+x,x) and x and len(suffix)>=2
    else:assert all(amounts)
    prev=0
    for start,end,j,q in hits:
        assert q==amounts[j] and 0<=prev<=start<end<=len(seq)
        if model=='pair':
            assert end-start==2
            assert all(t==v or (t is None and free) for t,v in zip(seq[start:end],(q,suffix)))
        else:
            assert '|' not in q+suffix and seq[start:end]==q+suffix
        prev=end
    return True

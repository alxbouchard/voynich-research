"""Blind synthetic encodings and independent finite oracles. Does not read the Voynich paragraphs."""
from itertools import permutations, combinations, product
from motifs142 import *
from support142 import BASE, read, write, random


def challenge():
    # Per copy, 100 recodings plus the original normalized quantities.
    for copy in read(BASE/'poids.csv'):
        order=tuple(map(len,copy['symbolic_amounts'].split()))
        assert Counter(order)=={1:5,2:1,3:2} and copy['unit']=='lot'
        for trial in range(101):
            rng=random.Random(1421700+trial+(copy['copy']=='P')*10000)
            abc='abcdeghijklmnopqrstuvxyz'
            def fresh(n):return ''.join(rng.choices(abc,k=n))
            if not trial:
                u='lot'
                q={1:'j',2:'ij',3:'iij'}
                x='i'
            else:
                u=fresh(1+trial%6)
                x=fresh(rng.randint(1,4)) if trial%2 else None
                if x:
                    last=fresh(rng.randint(1,4))
                    q={n:x*(n-1)+last for n in (1,2,3)}
                else:
                    q={n:fresh(n+trial%5) for n in (1,2,3)}
            # Without additional observations on the names, insert only synthetic separators.
            hidden=[]
            seq=[];merged=[]
            for i,n in enumerate(order):
                fillers=[fresh(rng.randint(1,9)) for _ in range(rng.randint(1,3))] if trial else [chr(97+i)]
                seq+=fillers
                merged+=fillers
                hidden.append((sum(map(len,seq)),n))
                seq.extend([q[n],u])
                merged.append(q[n]+u)
            # Reverse all characters, including those within each token.
            backward=(trial%4 in (1,2))
            def rotate(ws):return [w[::-1] for w in ws[::-1]] if backward else ws
            presented=rotate(seq)
            directions={'+':presented,'-':[t[::-1] for t in presented[::-1]]}
            methods={k:dict(spaced(ws)) for k,ws in directions.items()}
            by_view={k:{(w,t):h for w,t,h in continuous(''.join(ws),'U')} for k,ws in directions.items()}
            by_strokes={k:{(w,t):h for w,t,h in continuous(''.join(ws),'R')} for k,ws in directions.items()}
            answer='-' if backward else '+'
            view=directions[answer]
            s=''.join(view)
            emitted=methods[answer]
            assert verify(view,u,emitted[u],'pair')
            assert deficit(rotate(rotate(merged)))[2]==0
            results=by_view[answer]
            assert verify(s,u,results[u,''],'U')
            # Independently certify the injected positions, even if a different witness was returned.
            true=[(i,i+len(q[n]+u),{1:0,3:1,2:2}[n],q[n]) for i,n in hidden]
            assert verify(s,u,((q[1],q[3],q[2]),true),'U')
            count_r=None
            if x:
                possible=by_strokes[answer]
                r=q[1]+u
                assert verify(s,r,possible[r,x],'R',x)
                count_r=len(possible)
            yield dict(copy=copy['copy'],trial=trial,reverse=int(backward),
                       amount1=q[1],amount2=q[2],amount3=q[3],unit=u,stroke=x,
                       unit_ok=1,pair_ok=1,merged_ok=1,stroke_ok=1 if x else '',
                       units_same_direction=len(results),tails_same_direction=count_r,
                       units_both_directions=sum(map(len,by_view.values())),
                       strokes_both_directions=sum(map(len,by_strokes.values())),
                       pair_both_directions=sum(map(len,methods.values())))


def can_place(qs,target):
    """Oracle. Enumerate each distinct order of the *entire* prescribed blocks.
    Earliest start dominates for an exact block in any one order."""
    def dfs(p,rest):
        if not sum(rest):return True
        for j,k in enumerate(rest):
            if not k:continue
            end=p+len(qs[j])
            while end<=len(target):
                block=target[end-len(qs[j]):end]
                if all(t is None or t==a for t,a in zip(block,qs[j])):break
                end+=1
            if end>len(target):continue
            left=list(rest);left[j]-=1
            if dfs(end,left):return True
        return False
    return dfs(0,list(NEED))


def oracle_words(ws):
    vocab=set(ws)-{None}
    if None in ws:vocab.update(('?a','?b','?c','?u'))
    for u in vocab:
        if sum(w==u or w is None for w in ws)<8:continue
        for a,b,c in permutations(vocab,3):
            rules=[(x,u) for x in (a,b,c)]
            if any(sum((y==x or y is None) and (z==u or z is None)
                       for y,z in zip(ws,ws[1:]))<n for (x,u),n in zip(rules,NEED)):continue
            if can_place(rules,ws):return True
    return False


def oracle_free(s,u):
    # No truncation of amounts. Generate possible longer suffixes literally.
    candidates=set()
    for j in range(len(s)):
        if s.startswith(u,j):
            for a in range(j-1,-1,-1):
                if s[a]=='|':break
                candidates.add(s[a:j])
    if s.count(u)<8:return False
    for a in candidates:
        if s.count(a+u)<5:continue
        for b in candidates-{a}:
            if s.count(b+u)<2:continue
            for c in candidates-{a,b}:
                if 8*len(u)+5*len(a)+2*len(b)+len(c)>len(s):continue
                if can_place([a+u,b+u,c+u],s):return True
    return False


def oracle_tally(s,r):
    if s.count(r)<8:return set()
    xs={s[i:j] for i in range(len(s)) for j in range(i+1,len(s))
        if s.startswith(r,j) and '|' not in s[i:j]}
    return {x for x in xs if s.count(x+x+r)>=2 and s.count(x+r)>=3
            and can_place([r,x+x+r,x+r],s)}


def finite():
    rng=random.Random(142852)
    for j in range(240):
        codes=('a','b','c') if j%2 else ('a','ba','cba')
        q=['a']*5+[codes[1]]*2+[codes[2]]
        rng.shuffle(q)
        unit=rng.choice(('a','d','z'))
        w=list(chain.from_iterable((v,unit) for v in q))
        if j%3==2:rng.shuffle(w)
        for k in range(j%5):w[rng.randrange(len(w))]=None
        if j%7==1:w.pop()
        if j%7==3:w[rng.randrange(len(w))]='d'
        if j%7==6:w.insert(rng.randrange(len(w)),'a')
        if j==0:w=[None]*16
        if j==1:w=['a']*16
        if j==2:w=list('ab'*7)
        if j==3:w=list('ab'*5+'cb'*2+'db')
        if j==4:w=list('ab'*5+'cb'*2+'db');w[-1]=None
        found=bool(list(spaced(w,True)))
        assert found==oracle_words(w)
        for u,cert in spaced(w,True):assert verify(w,u,cert,'pair',free=True)
        s=''.join(t or '|' for t in w)
        if j%4==0:s=''.join(rng.choices('ab',k=17+j%11))
        if j%4==1:s=''.join('x'*(n-1)+'ab' for n in rng.sample((3,3,2,1,1,1,1,1),8))
        if j%4==2:s=''.join('a'*(n-1)+'ab' for n in rng.sample((3,3,2,1,1,1,1,1),8))
        if j%9==4:s=s.replace('ab','ac',1)
        if j==6:s='a'*22
        if j==7:s='a'*20
        if j==8:s=('xx'+'zzaq')*5+('zy'+'zzaq')*2+'qzzaq'
        if j==9:s='abcdefghijk'
        if j==10:s='aaaz'*2+'az'*5+'aaz'
        for m in ['U','R']:
            observed=set()
            for u,x,cert in continuous(s,m):
                assert verify(s,u,cert,m,x)
                observed.add((u,x))
            expected=set()
            for length in range(1 if m=='U' else 2,len(s)//8+1):
                for u in sorted({s[k:k+length] for k in range(len(s)-length+1)}):
                    if '|' in u:continue
                    if m=='U':
                        if oracle_free(s,u):expected.add((u,''))
                    else:
                        for x in oracle_tally(s,u):expected.add((u,x))
            assert observed==expected,(j,w,s,m,observed,expected)
            yield dict(test=j,kind=m,fields='.'.join(t or '?' for t in w),free=s,
                       pair_free=int(found),witnesses=len(observed),correct=1)


if __name__=='__main__':
    items=list(challenge())
    write('codes',items)
    print('two normalizations and',len(items)-2,'new encodings passed',flush=True)
    oracles=list(finite())
    write('petits_cas',oracles)
    print('oracles',len(oracles),flush=True)

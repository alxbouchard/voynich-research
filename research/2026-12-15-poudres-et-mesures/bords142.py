"""Post hoc check. Are contacts between word edges driving the count?"""
from motifs142 import *
from support142 import *
from itertools import accumulate, combinations

def edges(seq):
    return set(accumulate(len(v or '|') for v in seq))


def sites(y,edge,r,x,maximal=False):
    records=[]
    for i in range(len(y)-len(r)+1):
        if not y.startswith(r,i):continue
        for j,k in enumerate([0,2,1]):
            start=i-k*len(x)
            end=i+len(r)
            if start<0 or y[start:i]!=x*k:continue
            if maximal and start>=len(x) and y[start-len(x):start]==x:continue
            cuts=tuple(a-start for a in range(start+1,end) if a in edge)
            records.append((start,end,j,int(bool(cuts)),cuts))
    return sorted(records)


def cost(pool):
    @lru_cache(None)
    def opt(z,a,b,c):
        if not a+b+c:return (0,())
        if z>=len(pool):return (9,())
        best=opt(z+1,a,b,c)
        v=pool[z]
        j=v[2]
        if (a,b,c)[j]:
            nxt=z+1
            while nxt<len(pool) and pool[nxt][0]<v[1]:nxt+=1
            k,suffix=opt(nxt,a-(j==0),b-(j==1),c-(j==2))
            if k+v[3]<best[0]:best=k+v[3],(v,)+suffix
        return best
    return opt(0,*NEED)


def brute(pool):
    # Choose the five tails, two doubles and one single directly.
    bins=[[x for x in pool if x[2]==i] for i in range(3)]
    best=9
    for a in combinations(bins[0],5):
        for b in combinations(bins[1],2):
            for c in bins[2]:
                p=sorted(a+b+(c,))
                if all(u[1]<=v[0] for u,v in zip(p,p[1:])):
                    best=min(best,sum(q[3] for q in p))
    return best


def tests():
    rng=random.Random(142221)
    for n in range(100):
        x='x'*(1+n%2)
        r='q'+'r'*rng.randint(3,6)
        doses=[x*j+r for j in rng.sample((0,0,0,0,0,1,2,2),8)]
        for split in [False,True]:
            groups=['a']
            for block in doses:
                k=rng.randrange(1,len(block))
                groups+=( [block[:k],block[k:]] if split else [block] )+['a']
            if n%2:groups=[q[::-1] for q in reversed(groups)]
            u=''.join(groups)
            e=edges(groups)
            if n%2:u,e=u[::-1],{len(u)-a for a in e}|{len(u)}
            for strict in (False,True):
                pool=sites(u,e,r,x,strict)
                low,hits=cost(pool)
                assert low==brute(pool)==8*int(split)
                yield dict(test=n,kind='given',orientation='-' if n%2 else '+',cut=int(split),
                           maximal=int(strict),min_crossings=low if low<9 else 'NA')
        # Random completions produce missing, overlapping and ambiguous alternatives.
        y=''.join('x'*rng.randint(0,3)+r for _ in range(rng.randint(7,10)))
        e={j for j in range(len(y)) if rng.random()<.25}
        for strict in (False,True):
            pool=sites(y,e,r,x,strict)
            low,hits=cost(pool)
            assert low==brute(pool)
            yield dict(test=n,kind='random',orientation='+',cut='',maximal=int(strict),
                       min_crossings=low if low<9 else 'NA')


def real():
    possible=defaultdict(set)
    for row in read(OUT/'solutions.csv'):
        if row['model']=='R' and len(row['unit_or_R'])>=4:
            possible[row['edition'],int(row['paragraph'])].add((row['direction'],row['unit_or_R'],row['bar']))
    for meta,_,lines in load():
        all_set=possible[meta['edition'],meta['paragraph']]
        groups=words_list(lines)
        for sign,r,x in sorted(all_set):
            assert (sign,r[:4],x) in all_set
            seq=groups if sign=='+' else [g[::-1] if g else None for g in groups[::-1]]
            s=''.join(v or '|' for v in seq)
            e=edges(seq)
            pool=sites(s,e,r,x)
            low,sol=cost(pool)
            assert low<9
            k,_=cost(sites(s,e,r,x,True))
            def string(v):
                a,b,j,_,cuts=v
                return ''.join(('·' if i in cuts else '')+t for i,t in enumerate(s[a:b]))
            yield dict(**meta,direction=sign,tail=r,stroke=x,min_crossings=low,
                       maximal_min_crossings=k if k<9 else 'NA',
                       certificate=' '.join(string(v) for v in sol),
                       offsets=' '.join(f'{v[0]+1}-{v[1]}' for v in sol))


def has_four(s):
    # Existence at length 4 is equivalent to existence at any length >=4.
    # Extra letters can be dropped from the right of every copy of R.
    if len(s)<37:return False
    options=defaultdict(list)
    for i in range(len(s)-3):
        w=s[i:i+4]
        if '|' not in w:options[w].append(i)
    for w,starts in options.items():
        if len(starts)<8 or not fits(starts,4):continue
        if next(strokes(s,w,starts),None) is not None:return True
        rev=[len(s)-i-4 for i in starts[::-1]]
        if next(strokes(s[::-1],w[::-1],rev),None) is not None:return True
    return False


def layout(ws,k):
    options=defaultdict(list)
    for i,w in enumerate(ws):
        if w:options[('',w[0],w[-1],w[0]+w[-1],w[:2]+w[-1])[k]].append(i)
    bins=[v for v in options.values() if len({ws[i] for i in v})>1]
    return [(idx,[ws[i] for i in idx]) for idx in bins]


def run():
    write('controles_bords',tests())
    rows=list(real())
    write('bords',rows)
    book=list(load())
    check=[]
    for ed in ('IT','ZL'):
        expected={x['paragraph'] for x in rows if x['edition']==ed}
        data=[[w or '|' for w in words_list(j)] for m,_,j in book if m['edition']==ed]
        assert {i+1 for i,v in enumerate(data) if has_four(''.join(v))}==expected
        methods=['free','first','last','both','first2_last']
        for k,name in enumerate(methods):
            rng=random.Random(204200+k+(100 if ed=='IT' else 0))
            valid=sum(w!='|' for ws in data for w in ws)
            bins=[layout([w if w!='|' else None for w in ws],k) for ws in data]
            movable=sum(len(ids) for b in bins for ids,_ in b)
            group=[v.copy() for v in data]
            sample=[]
            for trial in range(1,500):
                count=diff=0
                for g,orig,part in zip(group,data,bins):
                    for ids,vals in part:
                        rng.shuffle(vals)
                        for i,w in zip(ids,vals):
                            g[i]=w
                            diff+=w!=orig[i]
                    count+=has_four(''.join(g))
                sample.append(count)
                check.append(dict(edition=ed,method=name,trial=trial,fields=valid,movable=movable,changed=diff,
                                  found=count,real=len(expected)))
            ys=sorted(sample)
            print(ed,name,len(expected),movable,valid,sum(sample)/499,ys[12],ys[249],ys[486],
                  sum(y>=len(expected) for y in ys),flush=True)
    write('bords_permutations',check)


if __name__=='__main__':run()

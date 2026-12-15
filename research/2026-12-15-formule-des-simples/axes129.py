"""Exact two-axis coverage, branch bounds, and blind four-cell retrieval."""
from data129 import *


def masks(rows,wild):
    d=defaultdict(int)
    anygap=both=0
    for j,row in enumerate(rows):
        b=1<<j
        k=row.count(None) if wild else 0
        if k>=2:
            both|=b
        if k:
            anygap|=b
        for x in row:
            if x!=None:
                d[x]|=b
    return dict(d),anygap,both


def axes(rows,wild):
    # Within each incidence-equivalence class four representatives suffice.
    d,g,h=masks(rows,wild)
    nd=defaultdict(list)
    for x in sorted(d):
        nd[d[x]].append(x)
    ids=[x for a in nd.values() for x in a[:4]]
    assert len(ids)>=4
    if g:
        return conditional(d,ids,g,h)
    options=[]
    for x,y in itertools.combinations(ids,2):
        u=d[x]|d[y]
        options.append(((u|g).bit_count(),u,x,y))
    options.sort(reverse=True)
    best=-1
    checks=0
    for i,(m,a,x,y) in enumerate(options):
        if m<=best:
            break
        for j in range(i+1,len(options)):
            n,b,z,t=options[j]
            if n<=best:
                break
            if z==x or z==y or t==x or t==y:
                continue
            checks+=1
            covered=(a&b)|((a|b)&g)|h
            if covered.bit_count()>best:
                best=covered.bit_count()
                witness=x,y,z,t
                selected=covered
    assert best>=0 and checks
    return best,witness,selected,checks,len(options),options[0][0]


def conditional(d,ids,g,h):
    """Fix one side first. Only the unsatisfied one-gap and reachable zero-gap rows remain."""
    any_one=g&~h
    best=-1
    checks=0
    total=math.comb(len(ids),2)
    maximum=0
    sides=[]
    for x,y in itertools.combinations(ids,2):
        a=d[x]|d[y]
        bound=(a|g).bit_count()
        maximum=max(maximum,bound)
        base=(a&any_one)|h
        live=(a&~g)|(any_one&~a)
        assert not base&live and bound==base.bit_count()+live.bit_count()
        sides.append((base.bit_count(),bound,base,live,x,y))
    sides.sort(reverse=True)
    peak=max((d[w]&~h).bit_count() for w in ids)
    for fixed,bound,base,live,x,y in sides:
        if fixed+2*peak<=best:
            break
        if bound<=best:
            continue
        eligible=[((d[u]&live).bit_count(),d[u]&live,u) for u in ids if u!=x and u!=y]
        first=max(eligible)[0]
        if fixed+2*first<=best:
            continue
        eligible.sort(reverse=True)
        for i,(n,a,u) in enumerate(eligible):
            if fixed+2*n<=best:
                break
            for j in range(i+1,len(eligible)):
                m,b,v=eligible[j]
                if fixed+n+m<=best:
                    break
                checks+=1
                value=fixed+(a|b).bit_count()
                if value>best:
                    best=value
                    winner=x,y,u,v
                    bits=base|a|b
    assert best>=0 and checks and best==bits.bit_count()
    return best,winner,bits,checks,total,maximum


def simple(rows,choice,wild):
    a,b,c,d=choice
    bits=0
    for i,u in enumerate(rows):
        empty=u.count(None) if wild else 0
        need=int(a not in u and b not in u)+int(c not in u and d not in u)
        if need<=empty:
            bits|=1<<i
    return bits


def limit(rows,wild):
    count=Counter(w for r in rows for w in set(r) if w is not None)
    hist=sorted(count.values(),reverse=True)
    free=sum(min(2,r.count(None)) for r in rows) if wild else 0
    sums=[0,*itertools.accumulate(hist)]
    def upper(k):
        return min(len(rows),(free+sums[min(k,len(hist))])//2)
    def minimum(x,y):
        for k in range(2,len(hist)+1):
            if y*upper(k)>=x*len(rows):
                return k
        return 'none'
    return dict(free=free,minimum50=minimum(1,2),minimum67=minimum(2,3),minimum80=minimum(4,5),
             **{'u'+str(k):upper(k) for k in range(2,13)})


def bounds(seq,key):
    rows=[x.words[:12] for x in seq]
    report=[]
    cases=[]
    for wild in (False,True):
        top,choice,mask,checked,total,one=axes(rows,wild)
        check=simple(rows,choice,wild)
        limits=limit(rows,wild)
        assert mask==check and top==check.bit_count()<=limits['u4']
        witness=' '.join(map(str,choice))
        report.append(dict(sample=key,wild=int(wild),n=len(rows),top=top,rate=round(top/len(rows),7),
                     witness=witness,best_single=one,checked=checked,possible_sides=total,**limits))
        for j,unit in enumerate(seq):
            left,right=[next((i+1 for i,v in enumerate(rows[j]) if v in vals),'') for vals in
                       (choice[:2],choice[2:])]
            cases.append(dict(sample=key,wild=int(wild),item=unit.item,first=left,second=right,
                         missing=rows[j].count(None),covered=int(mask>>j&1)))
    return report,cases


def encode(seq,seed):
    ids=sorted({w for r in seq for w in r.words if w is not None})
    num=list(range(1,len(ids)+1))
    random.Random(seed).shuffle(num)
    f=dict(zip(ids,num,strict=True))
    return [tuple(f[w] if w is not None else None for w in r.words) for r in seq],{i:w for w,i in f.items()}


def triples(row):
    for j,(a,c,b) in enumerate(zip(row,row[1:],row[2:])):
        if a!=None and b!=None and c!=None and len({a,c,b})==3:
            yield a,c,b,j


def choose(rows):
    branches=defaultdict(lambda:defaultdict(dict))
    for j,u in enumerate(rows):
        for a,c,b,_ in triples(u):
            t=branches[c][a]
            t[b]=t.get(b,0)|(1<<j)
    scores=Counter()
    best=(0,0,0)
    winners=[]
    for c,d in branches.items():
        left=sorted(a for a,v in d.items() if len(v)>=2)
        for x,y in itertools.combinations(left,2):
            for z,t in itertools.combinations(sorted((d[x].keys()&d[y].keys())-{x,y}),2):
                assert len({x,y,z,t,c})==5
                u,v,w,q=d[x][z],d[x][t],d[y][z],d[y][t]
                f=[h.bit_count() for h in (u,v,w,q)]
                score=(min(f),(u|v|w|q).bit_count(),sum(f))
                scores[score]+=1
                if score>best:
                    winners=[]
                    best=score
                if score==best:
                    winners.append((x,y,c,z,t))
    return (winners[0] if len(winners)==1 else None),best,scores.total(),len(winners)


def locate(row,rule):
    if not rule:
        return []
    x,y,c,z,t=rule
    return [(j+1,int(a==y)*2+int(b==t)) for a,d,b,j in triples(row) if c==d and a in (x,y) and b in (z,t)]


def summary(rows,rule):
    vals=[locate(row,rule) for row in rows]
    counts=[sum(any(i==j for k,i in p) for p in vals) for j in range(4)]
    return sum(bool(v) for v in vals),counts


def count(rows,rule):
    x,y,c,z,t=rule
    n=0
    for u in rows:
        i=1
        while True:
            try:
                i=u.index(c,i,len(u)-1)
            except ValueError:
                break
            if u[i-1] in (x,y) and u[i+1] in (z,t):
                n+=1
                break
            i+=1
    return n


def shufflecols(rows,rng):
    a=[list(v) for v in rows]
    for i in range(max(map(len,rows))):
        b=[j for j,row in enumerate(rows) if len(row)>i]
        vals=[rows[j][i] for j in b]
        rng.shuffle(vals)
        for j,w in zip(b,vals,strict=True):
            a[j][i]=w
    return a


def permtest(rows,rule,seed):
    rng=random.Random(seed)
    top=count(rows,rule)
    assert top==summary(rows,rule)[0]
    bypos=list(zip(*rows)) if len({len(row) for row in rows})==1 else None
    hist=[]
    for i in range(9999):
        a=[list(r) for r in rows]
        for r in a:
            rng.shuffle(r)
        if bypos:
            b=[list(c) for c in bypos]
            for c in b:
                rng.shuffle(c)
            c=list(zip(*b))
        else:
            c=shufflecols(rows,rng)
        hist.append((count(a,rule),count(c,rule)))
        if i<8:
            assert hist[-1]==(summary(a,rule)[0],summary(c,rule)[0])
    return tuple((sum(i>=top for i in t)+1,max(t),round(sum(t)/len(t),5),Counter(t)) for t in zip(*hist))


def attempt(seq,cut,name,seed,offset=0):
    allwords,decode=encode(seq,seed)
    main=[u[offset:offset+12] for u in allwords]
    full=[len(u)==24 for u in allwords]
    a=main[:cut]
    b=main[cut:]
    rule,score,n,ties=choose(a)
    hit,cells=summary(b,rule)
    good_rows=[i for i in range(cut,len(seq)) if full[i]]
    opening,second=(summary([allwords[i][j:j+12] for i in good_rows],rule)[0] for j in [0,12])
    assert not rule or summary(a,rule)[0]==score[1]
    if rule:
        phrase=' '.join(decode[x] for x in rule)
        checks=permtest(b,rule,seed+100)
        pw,pc=(r[0]/10000 for r in checks)
    else:
        phrase=''
        pw=pc=''
        checks=[]
    result=dict(sample=name,fit=len(a),check=len(b),options=n,ties=ties,weakest=score[0],
         fit_covered=score[1],cell_sum=score[2],rule=phrase,matched=hit,
         **dict(zip(('xz','xt','yz','yt'),cells,strict=True)),paired=len(good_rows),
         lead=opening,later=second,within_p=pw,column_p=pc,
         counts_pass=int(bool(rule and min(cells)>0 and 4*hit>=len(b))),
         full_pass=int(bool(rule and min(cells)>0 and 4*hit>=len(b) and pw<=0.005 and pc<=0.005
                       and (offset>0 or opening>second))))
    hist=[]
    for mode,r in zip(['within','column'],checks):
        for k,v in sorted(r[3].items()):
            hist.append(dict(sample=name,mode=mode,matches=k,count=v))
    positions=[]
    for j,(u,unit) in enumerate(zip(main,seq,strict=True)):
        hits=locate(u,rule)
        for start,k in hits:
            positions.append(dict(sample=name,portion='fit' if j<cut else 'check',item=unit.item,
                position=start+offset,cell=('xz','xt','yz','yt')[k],
                words=' '.join(decode[x] for x in u[start-1:start+2])))
    return result,hist,positions

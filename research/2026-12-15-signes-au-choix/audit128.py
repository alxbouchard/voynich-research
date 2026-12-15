"""Read only raw page words and the saved evidence columns. Rebuild the bounds independently."""
from application128 import inputs,OUT,h,fp
import collections,itertools,math
from decimal import Decimal as D,localcontext
from fractions import Fraction as F


def word_count(u,v,w,test):
    a=w.count(u)
    b=w.count(v)
    if a+b==0:
        return 0,0
    if test.startswith('len<='):
        yes=len(w)<=int(test[5:])
    elif test.startswith('len='):
        yes=len(w)==int(test[4:])
    elif test.startswith('other='):
        yes=test[-1] in w
    elif test=='multiple':
        yes=a+b>1
    elif test in ('start','end'):
        token=w[0] if test=='start' else w[-1]
        return int(token==u),int(token==v)
    else:
        direction,letter=test.split('=')
        assert direction in ('left','right')
        positions=zip(w[1:],w) if direction=='left' else zip(w,w[1:])
        return aggregate([(int(i==u),int(i==v)) for i,j in positions if (j if j not in (u,v) else '*')==letter])
    return (a,b) if yes else (0,0)


def aggregate(seq):
    return sum(r[0] for r in seq),sum(r[1] for r in seq)


def check(r,cache):
    a,b=r['a'],r['b']
    total_a=int(r['na'])
    total_b=int(r['nb'])
    count=total_a+total_b
    rows=[]
    exp=collections.Counter()
    for name in ['bag','position']:
        test=r[name+'_test']
        mu=F(0)
        x=y=0
        for d in cache:
            left=d.get(a,{})
            right=d.get(b,{})
            if not left and not right:
                continue
            g=sum(n for n,_ in left.values())
            k=sum(n for n,_ in right.values())
            j=h1=0
            for w,(_,m) in (left|right).items():
                z1,z2=word_count(a,b,w,test)
                j+=z1*m
                h1+=z2*m
            x+=j
            y+=h1
            mu+=F(g*(j+h1),g+k)
        assert int(r[name+'_a'])==x and int(r[name+'_b'])==y
        assert abs(float(mu)-float(r[name+'_mean_a']))<1.e-7
        if name=='bag' and (a,b)==('C','O'):
            rows.append((x,y,float(mu)))
        with localcontext() as ctx:
            ctx.prec=60
            def error(s,k,f):
                # KL term split symmetrically into two products.
                q=D(f.numerator)/D(f.denominator)
                px=D(s)
                return sum(val*(val.ln()-mean.ln()) for val,mean in [(px,q),(D(k)-px,D(k)-q)] if val)
            top=D(0)
            for t,m,r0,p0 in [(x,total_a,x+y,mu),(y,total_b,x+y,F(x+y)-mu)]:
                for val,j,expected in [(t,r0,p0),(m-t,count-r0,m-p0)]:
                    top=max(top,error(val,min(m,j),expected))
            assert abs(top-D(r[name+'_L']))<D('0.0000001')
            exp[name]=top>D(280016000).ln()
    # Exact check of the equal-frequency Chernoff decision without logarithms.
    fair=(2*total_a)**total_a * (2*total_b)**total_b > 280016000*(count**count)
    assert exp['bag']==bool(int(r['bags']))
    assert (exp['bag'] or exp['position'])==bool(int(r['ordered']))
    assert (exp['bag'] or fair)==bool(int(r['fair_bags']))
    assert (exp['bag'] or exp['position'] or fair)==bool(int(r['fair_ordered']))
    return fair


def audit_graph(r,counts,edges):
    def split(t):
        return [set(z) for z in t.split()]
    letters=set(counts)
    def subset(z):
        return len(z)==len(set(z)) and set(z)<=letters
    def uniform(seq,status):
        return all((frozenset(p) in edges)==status for p in itertools.combinations(seq,2))
    assert int(r['letters'])==sum(counts.values()) and int(r['signs'])==len(counts)
    assert int(r['incompatible'])==len(edges)
    assert int(r['distinct'])==len(r['witness']) and subset(r['witness']) and uniform(r['witness'],True)
    assert subset(r['mass_witness']) and uniform(r['mass_witness'],True)
    assert sum(counts[c] for c in r['mass_witness'])==int(r['mass'])==int(r['letters'])-int(r['at_most'])
    coloring=split(r['coloring'])
    assert all(uniform(q,False) for q in coloring)
    assert sorted(''.join(r['coloring'].split()))==sorted(letters)
    assert len(coloring)==int(r['min_groups'])==int(r['distinct'])
    match=split(r['matching'])
    assert all(uniform(q,False) and len(q)==2 for q in match)
    assert subset(''.join(r['matching'].split()))
    cut=set(r['cut'])
    remaining=letters-cut
    odd=0
    while remaining:
        queue={remaining.pop()}
        group=queue.copy()
        while queue:
            u=queue.pop()
            bigger={j for j in remaining if frozenset((u,j)) not in edges}
            group.update(bigger)
            queue.update(bigger)
            remaining-=bigger
        odd+=len(group)%2
    assert odd==int(r['components_odd']) and len(match)==int(r['pairs'])
    assert len(letters)-len(match)==int(r['minimum_for_two'])
    assert len(letters)-2*len(match)==odd-len(cut)


def main():
    summaries=h.read(OUT/'witnesses.csv')
    pairs=h.read(OUT/'pairs.csv')
    pages=h.read(OUT/'pages.csv')
    from graphs128 import bounds
    reports=[]
    extras=[]
    example=[]
    for tag,pg in inputs():
        saved=[r for r in pages if r['sample']==tag]
        assert [(r['page'],r['sha256']) for r in saved]==[(p,fp(ws)) for p,ws in pg.items()]
        cache=[]
        counts=collections.Counter()
        for page,ws in pg.items():
            grouped=collections.defaultdict(dict)
            for w,f in collections.Counter(ws).items():
                for s,b in collections.Counter(w).items():
                    grouped[s][w]=(b*f,f)
                    counts[s]+=b*f
            cache.append(grouped)
            if tag=='RK43':
                num=[sum(w.count(x) for w in ws) for x in ('C','O')]
                in9=[sum(w.count(x) for w in ws if '9' in w) for x in ('C','O')]
                example.append(dict(page=page,C=num[0],O=num[1],C_with_9=in9[0],O_with_9=in9[1],
                        expected_C=round(num[0]*sum(in9)/sum(num),8)))
        rows=[r for r in pairs if r['sample']==tag]
        assert len(rows)==math.comb(len(counts),2)
        for r in rows:
            assert int(r['na'])==counts[r['a']] and int(r['nb'])==counts[r['b']]
            r['freq']=int(check(r,cache))
        for r in (s for s in summaries if s['sample']==tag):
            edges={frozenset((p['a'],p['b'])) for p in rows if int(p[r['mode']])}
            audit_graph(r,counts,edges)
        # Diagnostic made after the paper: how much comes from counts alone?
        fr=bounds(counts,rows,'freq')
        audit_graph(fr,counts,{frozenset((p['a'],p['b'])) for p in rows if p['freq']})
        extras.append(dict(sample=tag,**fr))
        for mode in ['bags','ordered','fair_bags','fair_ordered']:
            dropped=[r for r in rows if int(r[mode])==0]
            partners=set(''.join(q['a']+q['b'] for q in dropped))
            largest=max(dropped,key=lambda q:min(int(q['na']),int(q['nb'])),default=None)
            reports.append(dict(sample=tag,mode=mode,checked=len(rows),surviving=len(dropped),
                 isolated=len(counts)-len(partners),alone=''.join(sorted(set(counts)-partners)),
                 largest='' if not largest else largest['a']+largest['b'],
                 minority=0 if not largest else min(int(largest['na']),int(largest['nb']))))
        print(tag,len(rows),fr['minimum_for_two'],flush=True)
    h.write(OUT/'diagnostic.csv',extras)
    h.write(OUT/'contrast.csv',example)
    h.write(OUT/'checked.csv',reports)


if __name__=='__main__':
    main()

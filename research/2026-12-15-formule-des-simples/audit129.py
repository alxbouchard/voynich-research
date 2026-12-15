"""Verify the maximum independently with sets and no mask reduction. Audit the windows."""
from data129 import *


def verify_primary(rows,gold):
    # Any table tying the optimum must already cover that many pages with
    # either side alone even if every damaged field is allowed to repair it.
    gaps={r['item'] for r in rows if '?' in r['first'].split()}
    assert len(gaps)<=1
    index=defaultdict(set)
    pages={}
    for r in rows:
        u=r['first'].split()
        assert len(u)==12 and u.count('?')<=1
        pages[r['item']]=set(u)-{'?'}
        for w in pages[r['item']]:
            index[w].add(r['item'])
    options=[]
    for p,q in itertools.combinations(index,2):
        v=index[p]|index[q]
        if len(v|gaps)>=gold:
            options.append(({p,q},v))
    ties=[]
    checked=0
    for (a,u),(b,v) in itertools.combinations(options,2):
        if a&b:
            continue
        checked+=1
        both=u&v
        value=len(both)+sum(bool((a|b)&pages[p]) and p not in both for p in gaps)
        assert value<=gold
        if value==gold:
            ties.append((' '.join(sorted(a)),' '.join(sorted(b)),len(both)))
    assert any(y==gold for u,v,y in ties)
    assert checked>0
    return len(index),len(options),checked,ties


def check_selection(rows):
    # Distinct triples form bipartite graphs at each center.
    for key in sorted({r['source'] for r in rows}):
        p=[r for r in rows if r['source']==key and r['portion']=='fit']
        assert len(p)==45
        matrix=defaultdict(lambda:defaultdict(set))
        for r in p:
            u=r['first'].split()
            for i in range(1,11):
                a,b,c=u[i-1:i+2]
                if len({a,b,c})==3 and '?' not in (a,b,c):
                    matrix[b][a].add(c)
        for m in matrix.values():
            for a,b in itertools.combinations(m,2):
                assert len(m[a]&m[b])<2


def semantic(rows):
    # Post hoc. Spelling sets, not disambiguated readings or a new test.
    output=[]
    for name,l,r in [
        ('Latin',('frigida','calida'),('sicca','humida')),
        ('French-small',('chauz','froiz'),('ses','moiste')),
        ('French-expanded',('chauz','chaut','chaude','chaudes','froiz','froit','froide','froides'),
            ('seche','seiche','ses','sec','secs','seches','seiches','moiste','moistes','moites'))]:
        seq=rows['tac' if name=='Latin' else 'circa']
        cases=0
        contiguous=0
        for u in seq:
            words=u.words[:12]
            cases+=int(any(z in l for z in words) and any(z in r for z in words))
            contiguous+=int(any(z in l and e=='et' and y in r for z,e,y in zip(words,words[1:],words[2:])))
        output.append(dict(control=name,notices=len(seq),both=cases,with_et=contiguous,
                       left=' '.join(l),right=' '.join(r)))
    write(OUT/'spelling.csv',output)


def frequencies(rows):
    # Any k known choices together can contribute at most the sum of the k most frequent.
    results=[]
    for line in read(OUT/'ceilings.csv'):
        tag,part=line['sample'].split('/')
        pool=[u for u in rows if u['source']==tag and
           (part=='all' or (part=='hand2' and u['hand']=='2') or
            (u['hand']=='1' and (part=='main' or u['portion']==part)))]
        assert len(pool)==int(line['n'])
        free=bool(int(line['wild']))
        a,b,c,d=line['witness'].split()
        assert len({a,b,c,d})==4
        freq=Counter()
        k=0
        occ=0
        for u in pool:
            s=u['first'].split()
            n=min(2,s.count('?')) if free else 0
            k+=n
            w=set(s)-{'?'}
            freq.update(w)
            occ+=int(bool(w&{a,b}))+int(bool(w&{c,d}))+n>=2
        assert k==int(line['free']) and occ==int(line['top'])
        for z in range(2,13):
            bound=min(len(pool),(k+sum(n for x,n in freq.most_common(z)))//2)
            assert bound==int(line['u'+str(z)])
        if part=='main' and not free:
            results.extend(dict(sample=tag,word=u,faces=n) for u,n in sorted(freq.items(),key=lambda t:(-t[1],t[0])))
    write(OUT/'frequency.csv',results)


def main():
    out=read(OUT/'openings.csv')
    main=[r for r in out if r['source']=='IT-strict' and r['hand']=='1']
    n=next(int(c['top']) for c in read(OUT/'ceilings.csv') if c['sample']=='IT-strict/main' and c['wild']=='1')
    v,o,a,t=verify_primary(main,n)
    check_selection(out)
    frequencies(out)
    semantic(standards())
    z=read(OUT/'locations.csv')
    table=Counter(r['item'] for r in z if r['sample']=='tac' and r['portion']=='check')
    assert len(table)==46 and sum(table.values())==47
    data=dict(words=v,sides=o,checked=a,ties=t,maximum=n,faces=len(main),
          alternative_table_count=len(t),double=[r for r,k in table.items() if k>1])
    print(data)
    dump(OUT/'audit.json',data)


if __name__=='__main__':
    main()

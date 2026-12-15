"""Exact fixed-margin test computed from visible, independently rated regions."""
from cartes138 import BASE, OUT, ARMS, write, get, order
from collections import defaultdict, Counter
from fractions import Fraction as F
from math import comb
from itertools import combinations
import random
import json
import sys


def combine(a,b):
    out=Counter()
    for i,k in a.items():
        for j,l in b.items():
            out[i+j]+=k*l
    return out


def score(raw,minimum=24,floor=5,margin=20,alpha=25):
    tables=defaultdict(Counter)
    for stratum, leaf,tip in raw:
        tables[stratum][int(bool(leaf)),int(bool(tip))]+=1
    dist=Counter({0:1})
    expected=weight=F(0)
    observed=0
    counts=Counter()
    used=Counter()
    for table in tables.values():
        counts.update(table)
        n=table.total()
        D=table[1,1]+table[1,0]
        U=table[1,1]+table[0,1]
        if not 0<D<n:
            continue
        used.update(table)
        observed+=table[1,1]
        expected+=F(D*U,n)
        weight+=F(D*(n-D),n)
        dist=combine(dist,{k:comb(U,k)*comb(n-U,D-k) for k in range(max(0,D+U-n),min(D,U)+1)})
    denominator=dist.total()
    assert expected*denominator==sum(i*k for i,k in dist.items())
    tail=sum(k for i,k in dist.items() if i>=observed)
    p=F(tail,denominator)
    a,b,c,d=[used[i,j] for i,j in ((1,1),(1,0),(0,1),(0,0))]
    effect=(observed-expected)/weight if weight else None
    enough=used.total()>=minimum and min(a+b,c+d,a+c,b+d)>=floor
    passed=enough and weight>0 and effect>=F(margin,100) and p<=F(alpha,1000)
    return dict(n=counts.total(),n_informative=used.total(),DU=a,DN=b,SU=c,SN=d,
                effect=float(effect) if weight else '',expected=float(expected),
                tail=tail,total=denominator,p=float(p),enough=int(enough),passed=int(passed))


def sanity():
    x=score([(0,i<4,i<4) for i in range(8)],8,4)
    assert x['tail']==1 and x['total']==70 and x['effect']==x['passed']==1
    z=score([(0,i<4,i>=4) for i in range(8)],8,4)
    assert z['p']==1 and z['effect']==-1 and not z['passed']
    assert score([(1,1,1)])['effect']==''
    for n in range(2,10):
        for k in range(1,n):
            for m in range(1,n):
                counts=Counter(sum(i<m for i in d) for d in combinations(range(n),k))
                for a in counts:
                    y=score([(0,i<m,i<a or m<=i<m+k-a) for i in range(n)])
                    assert y['total']==comb(n,k) or y['total']==comb(n,m)
                    assert F(y['tail'],y['total'])==F(sum(t for j,t in counts.items() if j>=a),counts.total())
    out=[]
    for seed in range(1380000,1380500):
        rng=random.Random(seed)
        u=[rng.random() for _ in range(60)]
        for pos in [0,1]:
            r=[]
            for i in range(60):
                j=i//30
                group=int(i%30<15)
                rate=(.05+.20*j+.60*group) if pos else (.35+.20*j)
                r.append((j,group,int(u[i]<rate)))
            out.append(dict(seed=seed,associated=pos,**score(r)))
    write(OUT/'etalon.csv',out)
    power=sum(v['passed'] for v in out if v['associated'])
    false=sum(v['passed'] for v in out if not v['associated'])
    print('known',power,'null',false)
    assert power>=450 and false<=25


def parse(keep):
    obj=json.loads((BASE/'lectures.json').read_text())
    answers=defaultdict(dict)
    for i,arm in enumerate(ARMS):
        path=order(keep,arm)
        allowed='DS' if i<2 else 'UN'
        groups=obj[arm]
        assert all(len(r)==12 and set(r)<=set(allowed+'?X') for r in groups)
        for j,(key,code) in enumerate(zip(path,''.join(groups),strict=True)):
            answers[key][arm]=code
            answers[key][arm+'_at']=f'{1+j//12:02d}-{1+j%12:02d}'
    rows=[]
    for r in keep:
        x=r['main']
        y=r['second']
        v=answers[x].copy()
        v.update({'second_'+k:q for k,q in answers[y].items()})
        for k,a,b,allow in [('leaf','jade','lin','DS'),('tip','sable','ble','UN'),
                             ('other','second_sable','second_ble','UN')]:
            v[k]=v[a] if v[a]==v[b] and v[a] in allow else '-'
        rows.append(dict(**r,**v))
    write(OUT/'lectures.csv',rows)
    return rows


def empirical():
    data=parse(get(OUT/'sujets.csv'))
    reports=[]
    removals=[]
    for target,arms in [('tip',['sable','ble']),('other',['second_sable','second_ble'])]:
        for l,t in [('leaf',target)]+[(x,y) for x in ARMS[:2] for y in arms]:
            pairs=[(r['subject'],r[l]=='D',r[t]=='U') for r in data if r[l] in 'DS' and r[t] in 'UN']
            def go(block):
                return score([('all',a,b) for _,a,b in block],*(() if target=='tip' else (20,4,10,100)))
            rx=dict(zone=target,leaf=l,tip=t,**go(pairs))
            reports.append(rx)
            if l=='leaf':
                print(rx)
                for r in data:
                    rows=[q for q in pairs if q[0]!=r['subject']]
                    removals.append(dict(zone=target,drop=r['subject'],**go(rows)))
    write(OUT/'contrastes.csv',reports)
    write(OUT/'retraits.csv',removals)
    quality=[]
    for a,b,c,valid in [('jade','lin','leaf','DS'),('sable','ble','tip','UN'),
                         ('second_sable','second_ble','other','UN')]:
        votes=Counter((r[a],r[b]) for r in data)
        for x in valid+'?X':
            for y in valid+'?X':
                quality.append(dict(zone=c,A=x,B=y,n=votes[x,y]))
    write(OUT/'table_vote.csv',quality)
    family=[]
    for z,yes in [('leaf','D'),('tip','U'),('other','U')]:
        row=[('all',r['family']=='A',r[z]==yes) for r in data if r[z]!='-']
        family.append(dict(region=z,**score(row)))
    write(OUT/'famille.csv',family)
    print('transfer',all(r['passed'] for r in reports if r['leaf']=='leaf'))


if __name__=='__main__':
    if sys.argv[1]=='control':
        sanity()
    elif sys.argv[1]=='read':
        empirical()
    else:
        raise ValueError('control or read')

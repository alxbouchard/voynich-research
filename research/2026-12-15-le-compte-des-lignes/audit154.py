"""Arithmetic checks using only the public derived tables and the Python standard library."""
import itertools,math
from collections import Counter,defaultdict
from fractions import Fraction
from data154 import read,write,PROFILE

def check_opening():
    rows=read('page')
    assert len(rows)==29
    assert sum(x['span_px']=='' for x in rows)==8
    assert sum(int(x['manual_endpoints']) for x in read('blocks'))==9
    assert sum(int(x['span_estimate_sum']) for x in read('blocks'))==sum(int(x['span_estimate']) for x in rows)
    assert len([1 for r in rows if r['ZL']!=r['IT']])==4
    assert not any(int(r['alt_length_sites']) for r in rows)
    seq=''.join(str(sum(r['block']==str(i) for r in rows)) for i in range(1,10))
    assert seq==''.join(map(str,PROFILE))
    for u in ['all','first3']:
        orders=[x for x in read('orders') if x['universe']==u]
        m=[x for x in read('local') if x['universe']==u][0]
        n=len(orders)
        assert n==int(m['n'])==len(set(x['order'] for x in orders))
        observed,=[r for r in orders if r['observed']=='1']
        assert observed['order']==seq
        assert sum(int(x['best'])<=int(observed['best']) for x in orders)==int(m['family'])
        assert sum(20*int(x['family'])<=n for x in orders)==int(m['family_accept'])<=n//20
        for unit in ['ZL','IT']:
            a=[int(r[unit]) for r in rows]
            win=[]
            for r in orders:
                v=list(map(int,r['order']))
                stops=[0]+list(itertools.accumulate(v))
                totals=[sum(a[i:j]) for i,j in itertools.pairwise(stops)]
                # At zero shift there is one pair of doubles and ten pairs of triples.
                obj=0
                for length in (2,3):
                    which=[t for l,t in zip(v,totals,strict=True) if l==length]
                    obj+=sum((2*i+1-len(which))*x for i,x in enumerate(sorted(which)))
                win.append(obj)
            assert Counter(win)[min(win)]==2 and win[orders.index(observed)]==min(win)==5
            for k,r in enumerate(orders):
                assert int(r[unit+'_distance'])==sum(w<=win[k] for w in win)
    edges=Counter((r['edition'],r['locus'].split('.')[0]) for r in read('marks')
                  if int(r['uninterrupted_P0_rows_after'])>=2)
    assert sorted((e,p,c) for (e,p),c in edges.items() if c>1)==[
        ('IT2a','f76r',8),('ZL3b','f76r',8)]
    for noisy in range(2):
        c=[r for r in read('local_power') if int(r['noisy'])==noisy]
        assert len(c)==1000
        for r in c:
            both=all(20*int(r[u+'_'+e])<=n for u,n in [('all',1512),('first3',840)] for e in ['ZL','IT'])
            assert int(both)==int(r['pass_both'])

def check_transfer():
    evidence=[]
    by=defaultdict(list)
    for x in read('rows'):
        if x['usage']=='in':by[x['paragraph']].append(x)
    assert len(by)==32
    assert all(r['sheet'] not in ['M1','M2'] and r['page']!='f115r' for r in read('rows'))
    for row in read('other'):
        q,e=row['quire'],row['edition']
        mean=Fraction(0)
        denom=1
        obs=0
        count=0
        for pid,rs in by.items():
            if rs[0]['quire']!=q:continue
            p=[int(x[e]) for x in rs]
            a=[x+y for x,y in zip(p[::3],p[1::3],strict=True)]
            b=p[2::3]
            k=len(b)
            denom*=math.factorial(k)
            for i,j in itertools.combinations(range(k),2):
                count+=1
                obs+=int(a[i]+b[i]==a[j]+b[j])
                equal=sum(int(a[i]+v==a[j]+w) for v,w in itertools.permutations(b,2))
                mean+=Fraction(equal,k*(k-1))
        hist=[x for x in read('histogram') if x['quire']==q and x['edition']==e]
        assert int(row['permutations'])==denom==sum(int(x['weight']) for x in hist)
        assert count==int(row['pairs'])
        assert int(row['equal'])==obs
        assert mean==sum(int(x['ties'])*int(x['weight']) for x in hist)/Fraction(denom)
        assert int(row['tail'])==sum(int(x['weight']) for x in hist if int(x['ties'])>=obs)
        assert f'{float(mean):.8f}'==row['expected']
        evidence.append(dict(quire=q,edition=e,comparisons=count,equal=obs,
                             pairwise_expected=str(mean),permutations=denom))
        controls=[x for x in read('other_power') if x['quire']==q]
        for pos,t in [('0','negatives'),('1','positives')]:
            c=[x for x in controls if x['plant']==pos]
            assert len(c)==1000
            assert all(x['mask'].count('1')==(0 if pos=='0' else (int(row['paragraphs'])+1)//2) for x in c)
            assert sum(20*max(int(x['tail_ZL']),int(x['tail_IT']))<=denom for x in c)==int(row[t])
    write('audit',evidence)

if __name__=='__main__':
    check_opening()
    check_transfer()
    print('Opening distances, ranks, gates and out-of-sheet expectations verified.')

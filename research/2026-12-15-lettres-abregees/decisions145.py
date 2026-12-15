"""A two-way masked-mark test, with abstention and exact randomization."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
from math import comb
from fractions import Fraction
from functools import lru_cache
import csv,hashlib,random
if not __debug__:raise RuntimeError("assertions required")
BASE=Path(__file__).resolve().parent
OUT=BASE/'resultats'

def checked(p,pin):
    data=Path(p).read_bytes()
    assert hashlib.sha256(data).hexdigest()==pin,p
    return data

def write(name,rows):
    rows=list(rows)
    OUT.mkdir(exist_ok=True)
    with (OUT/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def read(name):
    with (OUT/(name+'.csv')).open(newline='',encoding='utf8') as f:return list(csv.DictReader(f))

def choose(left,right,pair,ref):
    x,y=(left+r+right in ref for r in pair)
    return 'both' if x and y else 'A' if x else 'B' if y else 'neither'
def val(pred):
    return {'A':1,'B':-1,'both':0,'neither':0}[pred]

@lru_cache(None)
def tail(n_A,n_B,n_plus,n_minus,target):
    """Choose n_A at random, test observed sum of prediction signs for group A."""
    den=comb(n_A+n_B,n_A)
    n_blank=n_A+n_B-n_plus-n_minus
    favorable=0
    for i in range(min(n_plus,n_A)+1):
        for j in range(max(0,n_A-i-n_blank),min(n_minus,n_A-i,i-target)+1):
            favorable+=comb(n_plus,i)*comb(n_minus,j)*comb(n_blank,n_A-i-j)
    return Fraction(favorable,den)

def summary(rows):
    counts=Counter((q['truth'],q['prediction']) for q in rows)
    out={}
    parts=[]
    enough=True
    for t,o in [('A','B'),('B','A')]:
        n=sum(cnt for (mark,k),cnt in counts.items() if mark==t)
        good=counts[t,t]
        bad=counts[t,o]
        answered=good+bad
        assert n and n==answered+counts[t,'both']+counts[t,'neither']
        parts.append(Fraction(good-bad,n))
        enough=enough and n>=30 and answered>=8 and 4*good>=3*answered
        out.update({t+'_'+k:v for k,v in dict(n=n,correct=good,wrong=bad,
              both=counts[t,'both'],missing=counts[t,'neither'],
              precision=round(good/answered,6) if answered else '',benefit=round(float(parts[-1]),6)).items()})
    score=sum(parts)/2
    p=tail(out['A_n'],out['B_n'],counts['A','A']+counts['B','A'],
        counts['A','B']+counts['B','B'],counts['A','A']-counts['A','B'])
    answered=sum(counts[t,y] for t in 'AB' for y in 'AB')
    passed=enough and answered>=30 and score>=Fraction(3,20) and p<=Fraction(1,100)
    return dict(**out,n=len(rows),decisions=answered,benefit=round(float(score),6),
        p=float(p),pass_surface=int(passed))

def control():
    base=[]
    for na in range(1,6):
        for nb in range(1,6):
            n=na+nb
            for pos in range(n+1):
                for neg in range(0,n-pos+1):
                    vec=[1]*pos+[-1]*neg+[0]*(n-pos-neg)
                    sums=Counter(map(sum,combinations(vec,na)))
                    for t in range(-na,na+2):
                        actual=Fraction(sum(k for v,k in sums.items() if v>=t),comb(n,na))
                        assert actual==tail(na,nb,pos,neg,t)
                        base.append(1)
    pairs=[('ke','te'),('k','t'),('per','pro'),('us','ur')]
    output=[]
    for j,pair in enumerate(pairs):
        ref=set()
        qs=[]
        for g in 'AB':
            for k in range(80):
                u=str(j)+'x'+g+str(k)+'_'
                v='_e'
                if k<60:ref.add(u+pair[g=='B']+v)
                if k>=50 and k<60:ref.add(u+pair[g=='A']+v)
                qs.append((g,u,v,g if k<50 else 'both' if k<60 else 'neither'))
        for k in range(10):
            for g in 'AB':qs.append((g,'_z'+str(k),'_','A'))
            ref.add('_z'+str(k)+pair[0]+'_')
        # many more attestations for B outside the masked words
        for k in range(300):ref.add('high'+str(k)+pair[1])
        rows=[]
        for g,u,v,expect in qs:
            pr=choose(u,v,pair,ref)
            assert pr==expect
            rev=choose(u,v,pair[::-1],ref)
            assert rev=={'A':'B','B':'A'}.get(pr,pr)
            rows.append(dict(truth=g,prediction=pr))
        got=summary(rows)
        assert got['pass_surface']==1 and got['A_wrong']==0 and got['B_wrong']==10
        output.append(dict(pair='/'.join(pair),**got))
    write('toys',output)
    # No-information control, shuffled fixed marker counts. Decision includes all thresholds.
    rng=random.Random(145)
    raw=['A']*90+['B']*90
    null=[]
    for i in range(1000):
        rng.shuffle(raw)
        null.append(summary([dict(truth=t,prediction=q['prediction']) for q,t in zip(rows,raw)]))
    fp=sum(r['pass_surface'] for r in null)
    assert fp<=25
    write('exact',[dict(brute_force_tails=len(base),toys=len(output),null_draws=len(null),
        p_under_one_percent=sum(r['p']<=.01 for r in null),false_positives=fp)])
    print(read('exact'))
if __name__=='__main__':control()

"""Cross-check zero runs without the optimized pairwise join or the parsing routine."""
from pages139 import *
from itertools import product


def slices(word):
    return [(word[:k],word[k:]) for k in range(1,len(word))] or [(word,word)]


def possibilities(words,start,n):
    if not (0<=start<=len(words)-n): return []
    sl=words[start:start+n]
    if not all(sl):return []
    return sl


def valid(line,n):
    for i in range(len(line.words)-n+1):
        if not set(range(i+1,i+n)).intersection(line.breaks):
            s=possibilities(line.words,i,n)
            if s:yield i,s


def borders(words):
    return tuple(v for w in words for v in [w[0],w[-1]])


def inspect(tr,witnesses):
    rows=input_rows(tr)
    report=[]
    for a,b in zip(rows,rows[1:]):
        if b.role=='P' or a.page!=b.page or a.hand!=b.hand or a.group!=b.group or b.sheet in OMIT:continue
        if int(a.loc.split('.')[1])+1!=int(b.loc.split('.')[1]):continue
        donors=list(valid(a,3))
        recipients=list(valid(b,4))
        if not donors or not recipients:continue
        for rev in (0,1):
            cases=0
            trials=0
            matches=0
            for j,V in recipients:
                ok=False
                edges=tuple(v for x,y in zip(V,V[1:]) for v in ((y[0],x[-1]) if rev else (x[0],y[-1])))
                for i,U in donors:
                    if edges!=borders(U):continue
                    cases+=1
                    targets=[w if len(w)>1 else w+w for w in U]
                    each=[]
                    for t,m in enumerate(targets):
                        each.append(sum((q[0]+p[1] if rev else p[0]+q[1])==m for p in slices(V[t]) for q in slices(V[t+1])))
                    witnesses.append(dict(tr=tr,rev=rev,upper=a.loc,startU=i+1,lower=b.loc,startV=j+1,
                                          U=' '.join(U),V=' '.join(V),isolated=' '.join(map(str,each))))
                    for pieces_ in product(*(slices(w) for w in V)):
                        trials+=1
                        candidate=[y[0]+x[1] if rev else x[0]+y[1] for x,y in zip(pieces_,pieces_[1:])]
                        if targets==candidate:
                            ok=True
                            break
                    if ok:break
                matches+=ok
            report.append(dict(tr=tr,upper=a.loc,lower=b.loc,rev=rev,
                               pairs=len(donors)*len(recipients),windows=len(recipients),
                               border_ok=cases,full_trials=trials,hits=matches))
    return report


def manual_delay(layout):
    for zone in ['inside','wrap']:
        n=sum(z[1]==zone for z in layout.windows)
        for wide in [0,1]:
            at=Counter()
            cnt=Counter()
            for k,v,*_ in layout.windows:
                if v!=zone:continue
                left=layout.long[k:k+3]
                right=layout.long[k+3:k+6]
                for i,w in enumerate(left):
                    for j,z in enumerate(right):
                        d=j+3-i
                        if 2<=d<=4 and (wide or (i,j)!=(0,0)):
                            at[d]+=int(len(w)>=2 and len(z)>=2 and w[:2]==z[:2])
                            cnt[d]+=1
            delta=at[3]/cnt[3]-(at[2]/cnt[2]+at[4]/cnt[4])/2
            yield dict(tr=layout.tr,g=layout.g,zone=zone,wide=wide,n=n,
                       m2=at[2],n2=cnt[2],m3=at[3],n3=cnt[3],m4=at[4],n4=cnt[4],delta=delta)


def audit():
    witnesses=[]
    details=[r for tr in ['IT','ZL'] for r in inspect(tr,witnesses)]
    write(OUT/'bords_possibles.csv',witnesses)
    with (OUT/'raccords_lignes.csv').open() as f:
        answers={(r['tr'],r['upper'],r['lower']):r for r in csv.DictReader(f) if r['strict']=='0'}
    assert 2*len(answers)==len(details)
    for r in details:
        e=answers[r['tr'],r['upper'],r['lower']]
        assert int(e['n_lower'])==r['windows']
        assert int(e['opposite' if r['rev'] else 'hits'])==r['hits']
    counts=[]
    for tr in ['IT','ZL']:
        for d in [0,1]:
            x=[r for r in details if r['tr']==tr and r['rev']==d]
            counts.append(dict(tr=tr,opposite=d,lines=len(x),
                           **{k:sum(r[k] for r in x) for k in ('pairs','windows','border_ok','full_trials','hits')}))
    write(OUT/'enumeration.csv',counts)
    print(counts)
    verified=[r for tr in ('IT','ZL') for g in 'AB' for r in manual_delay(Layout(tr,g))]
    with (OUT/'bilans.csv').open() as f:
        scores={(r['tr'],r['g'],r['zone'],int(r['all_pairs'])):float(r['all']) for r in csv.DictReader(f)}
    for r in verified:
        assert abs(scores[r['tr'],r['g'],r['zone'],r['wide']]-r['delta'])<1e-12
    write(OUT/'enumeration_retards.csv',verified)
    print(len(verified),'lag effects reconstructed')


if __name__=='__main__':audit()

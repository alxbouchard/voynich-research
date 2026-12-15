"""Record the implementation gaps and independently rebuild the decisions from the locked rows."""
from gates127 import *
from fractions import Fraction as F


def controls():
    held=h.read(OUT/'held_books.csv')
    ctrl=h.read(OUT/'held_controls.csv')
    true=[]
    med=[]
    for mode in MODES:
        rows=[r for r in held if r['mode']==mode]
        a=[F(int(r['positions']),int(r['letters'])) for r in rows]
        b=[F(int(r['base_pos']),int(r['letters'])) for r in rows]
        med.append(dict(mode=mode,estimate_median=float(st.median(a)),base_median=float(st.median(b)),
                   median_of_differences=float(st.median(u-v for u,v in zip(a,b,strict=True))),
                   difference_of_medians=float(st.median(a)-st.median(b))))
        if mode=='equal':
            assert st.median(a)-st.median(b)>=F(1,5)
    for k in TARGET:
        ct,truth=conceal(load_words(k),k,'equal')
        shuffled=scramble(ct,k+'equal')
        check=negative(k,'gold_shuffled',shuffled,truth)
        saved=next(r for r in ctrl if r['work']==k and r['case']=='shuffled')
        assert saved['sha256']==check['sha256']
        true.append(dict(**check,accepted=int(reading(check)),original_order=saved['order'],
                    changed=int(any(str(check[v])!=saved[v] for v in check if v!='case'))))
    h.write(OUT/'gold_shuffled.csv',true)
    h.write(OUT/'medians.csv',med)
    assert sum(r['accepted'] for r in true)<=1
    print('true shuffled',[r['work'] for r in true if r['changed']],sum(r['accepted'] for r in true),med,flush=True)


def other_reader():
    # Start from the paged file and annotated records; rederive pairs from cuts.
    docs=rk.checked('voy.b.paged.wds').splitlines()
    full=[]
    cuts={0}
    for j,doc in enumerate(docs):
        for t in doc.split():
            if '*' in t:
                cuts.add(len(full))
            else:
                full.append(t)
        cuts.add(len(full))
        if j==19:
            assert len(full)==FIT
    assert cuts==set(layout()['breaks'])|{N}
    assert len(full)==N
    mapping={r['sign']:r['proposed'] or '?' for r in h.read(OUT/'candidate.csv')}
    def reorder(w):
        return ''.join(sorted(mapping[c] for c in w))
    tref=load_words('reference')
    lex=Counter(''.join(sorted(w)) for w in tref if w)
    before=set(reorder(t) for t in full[:FIT])
    observed=[reorder(t) for t in full[FIT:] if len(t)>=3]
    unseen=[t for t in observed if t not in before]
    transition=Counter()
    edges=Counter()
    for w,t in zip(tref,tref[1:]):
        if w and len(w)==len(t) and sorted(w)!=sorted(t):
            transition[''.join(sorted(w)),''.join(sorted(t))]+=1
            edges.update(itertools.product(w,t))
    dates=sorted(q for q in cuts if q>=FIT)
    got=[]
    diagnostic=[]
    for p,q in zip(dates,dates[1:]):
        for i in range(p,q-1,2):
            x,y=full[i:i+2]
            if len(x)!=len(y) or Counter(x)==Counter(y):
                continue
            r,s=reorder(x),reorder(y)
            hi=lo=0
            if '?' not in r+s and r!=s:
                hi=transition[r,s]-transition[s,r]
                lo=sum(round(1e6*math.log((edges[a,b]+1)/(edges[b,a]+1))) for a in r for b in s)
            high,low=(v and v//abs(v) for v in (hi,lo))
            got.append((i+1,len(x),high or low,high,low))
            if high:
                diagnostic.append((len(x),r in before and s in before,high))
    ref=[tuple(map(int,r.values())) for r in h.read(OUT/'pairs.csv')]
    assert got==ref
    rows=[]
    for label,test in [('all',lambda n,b:True),('both_seen',lambda n,b:b),('at_least_one_new',lambda n,b:not b),
                       ('length_1',lambda n,b:n==1),('length_2',lambda n,b:n==2),('length_3',lambda n,b:n==3),
                       ('length_4plus',lambda n,b:n>3)]:
        z=[v for n,b,v in diagnostic if test(n,b)]
        rows.append(dict(group=label,total=len(z),forward=z.count(1),reverse=z.count(-1)))
    h.write(OUT/'after.csv',rows)
    report=h.read(OUT/'manuscript.csv')[0]
    values=dict(eligible=len(observed),hits=sum(t in lex for t in observed),unfamiliar=len(unseen),
            found=sum(t in lex for t in unseen),unique=sum(t in lex for t in set(unseen)),forms=len(set(unseen)),
            pairs=len(got),forward=sum(d>0 for _,_,d,_,_ in got),reverse=sum(d<0 for _,_,d,_,_ in got),
            tied=sum(d==0 for _,_,d,_,_ in got),serial=len(diagnostic),serial_right=rows[0]['forward'])
    assert all(report[x]==str(y) for x,y in values.items())
    h.dump(OUT/'recount.json',values)
    print('recount',values,rows,flush=True)


if __name__=='__main__':
    controls()
    other_reader()

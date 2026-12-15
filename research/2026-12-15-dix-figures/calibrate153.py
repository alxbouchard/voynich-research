"""Controls that distinguish feasibility, prediction and specificity."""
from check153 import *

def pool():
    pages={f'f{i}{s}' for i in range(75,85) for s in 'rv'}-{'f75v','f76r'}
    bag=[word for t in records('IT2a') if t['page'] in pages and t['role']=='P0'
           for word in re.split(r'\.|<->',clean(t['reading'])) if re.fullmatch('[a-z]+',word)]
    assert len(bag)==5688
    return bag

def truth(rows,alphabet,m):
    opts=['0','1']+([] if m=='stream' else ['00','01','10','11'])
    for values in itertools.product(opts,repeat=len(alphabet)):
        yield dict(zip(alphabet,values))

def exhaust(rng):
    for m in MODEL:
        for _ in range(80):
            pairs=[tuple(''.join(rng.choices('abc',k=rng.randint(1,3))) for j in range(2)) for i in range(5)]
            blocks={i:[''.join(rng.choices('01',k=rng.randint(1,4))) for j in range(2)] for i in range(5)}
            rows=create(pairs,blocks,m,range(5))
            other=verify_independent(pairs,blocks,m,rows)
            keys=list(truth(rows,'abc',m))
            score=[successes(pairs,blocks,m,key) for key in keys]
            top=max(map(len,score))
            assert Graph(rows).best()[0]==alternate_max(other)==top
            training=(0,1,2)
            hidden=(3,4)
            possible=[key for key,s in zip(keys,score) if set(training)<=s]
            init,got=predict(pairs,Graph(smaller(rows,training)),training,hidden)
            assert (init is None)==(not possible)
            expected={}
            for j in hidden:
                for side,src in enumerate(pairs[j]):
                    vals={apply(src,k) for k in possible}
                    if len(vals)==1:expected[j,side]=vals.pop()
            assert got==expected,(m,pairs,blocks,got,expected)

def controlled(m):
    # Two lines with identical constraints, one output for the 8 observed rows.
    # In the expansion condition repeated characters identify the required spans.
    abc='abcdefgh'
    pairs=[('a','a') for _ in ROWS]
    key=dict(zip(abc,('ABCDEFGHI' if m=='stream' else ['Aa','B','Cc','D','Ee','F','G','Hh'])))
    for s,j in zip(abc,OTHER):pairs[j]=(s*3,s*3)
    pairs[1]=('cab','ged')
    pairs[6]=('abdh','feb')
    for identifiable in [True,False]:
        obs={j:[apply(pairs[j][0],key)] for j in OTHER}
        if not identifiable:
            for j in OTHER:obs[j].append('Z'*3)
        rows=create(pairs,obs,m,OTHER)
        init,got=predict(pairs,Graph(rows))
        assert init is not None
        expected={(j,side):apply(pairs[j][side],key) for j in HOLD for side in [0,1]}
        assert got==(expected if identifiable else {})
    return dict(model=m,forced_when_unique=4,forced_when_ambiguous=0,exhaustive_toys=80)

def trial(rng,labels,bag,m,k):
    abc=sorted(set(''.join(x for p in labels for x in p)))
    alphabet=sorted(set(''.join(bag)))
    key={a:''.join(rng.choices(alphabet,k=1 if m=='stream' else rng.randint(1,2))) for a in abc}
    on=[rng.randrange(2) for _ in ROWS]
    truth=[apply(p[side],key) for p,side in zip(labels,on)]
    unpaired={}
    items={}
    for i,l in enumerate([3,2,2,3,3,3,4,3,5,1]):
        pieces=rng.choices(bag,k=11*l if l!=1 else 6)
        pos=rng.randrange(len(pieces)+1)
        if m=='stream':
            s=''.join(pieces)
            p=rng.randrange(len(s)+1)
            unpaired[i]=[s]
            items[i]=[s[:p]+truth[i]+s[p:]]
        else:
            unpaired[i]=pieces
            items[i]=pieces[:pos]+[truth[i]]+pieces[pos:]
    results=[]
    for cond,blocks in [('embedded',items),('backwards',{i:items[9-i] for i in ROWS}),('background',unpaired)]:
        rows=create(labels,blocks,m,ROWS)
        graph=Graph(rows)
        fit=graph.find(10)
        if fit is not None:assert len(successes(labels,blocks,m,graph.key(fit)))==10
        initial,got=predict(labels,Graph(smaller(rows,OTHER)))
        if cond=='embedded':
            assert fit is not None and initial is not None
            assert len(satisfied(rows,key))==10
            assert all(apply(labels[j][s],key)==v for (j,s),v in got.items())
            for i in ROWS:
                assert any(agrees(a,key) and set(dict(a))==set(labels[i][on[i]]) for a in rows[i])
        recovered=sum(got.get((i,on[i]))==truth[i] for i in HOLD)
        both=all(any(r==i for r,s in got) for i in HOLD)
        specific=all(any(r==i and [p for p in ROWS if holds(y,blocks[p],m)]==[i] for (r,s),y in got.items()) for i in HOLD)
        results.append(dict(model=m,units=k,case=cond,ten=int(fit is not None),eight=int(initial is not None),
                      forced_lines=len(got),forced_both=int(both),both_insertions_exact=int(recovered==2) if cond=='embedded' else '',
                      unique_targets_both=int(specific)))
    return results

def simulate(N=100):
    rng=random.Random(15315101)
    exhaust(rng)
    known=[controlled(m) for m in MODEL]
    write('calculation_checks',known)
    body=pool()
    out=[]
    for m,k in itertools.product(MODEL,UNITS):
        main=[grouped(w,k) for w in body]
        pairs=sources('IT2a',k,'straight')
        temp=[[] for _ in range(3)]
        for j in range(N):
            for i,r in enumerate(trial(rng,pairs,main,m,k)):temp[i].append(r)
        for trialset in temp:
            s={p:trialset[0][p] for p in ('model','units','case')}
            s['n']=N
            for p in list(trialset[0])[3:]:
                s[p]=sum(row[p] for row in trialset) if trialset[0][p]!='' else ''
            out.append(s)
            print(s,flush=True)
    write('simulations',out)

if __name__=='__main__':simulate()

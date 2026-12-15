"""Tests and calibration prior to the Voynich support comparison."""
from corpus143 import *
from solve143 import *
from itertools import product
from random import Random


def tiny(n=700):
    rng=Random(143001)
    for k,expected in ((2,1),(3,2),(4,3),(5,4)):
        d={str(j):tuple('abcde'[:k-1]) for j in range(k)}
        assert match(d)==expected and result(d)[0]['complete']==0
        assert match({**d,'0':d['0']+('z',)})==k
    cover=Counter()
    for i in range(n):
        m=rng.randrange(1,5)
        L=rng.randrange(0,6)
        roles={str(x):rng.randrange(1,8) for x in range(m)}
        vocab=list('abcde'[:L])
        sets={ed:{w:rng.randrange(8) for w in vocab} for ed in EDITIONS}
        sets['both']=merged(sets['IT'],sets['ZL'])
        book=rng.choice(BOOKS)
        cap={(ed,s):rng.randrange(3) for ed in EDITIONS for s in SIGNS[:3]}
        for exact in (False,True):
            answers=[]
            lengths=[]
            for pick in product(vocab+[None],repeat=m):
                used={w for w in pick if w}
                if len(used)!=sum(w is not None for w in pick):
                    continue
                if any(w and any(((val >> j)&1) > ((sets[book].get(w,0)>>j)&1) or
                                 (exact and ((val>>j)&1)!=((sets[book].get(w,0)>>j)&1))
                                 for j in range(3)) for val,w in zip(roles.values(),pick)):
                    continue
                lengths.append(len(used))
                if len(used)==m:
                    answers.append(pick)
            d=domains(roles,sets[book],exact)
            summary,ok=result(d)
            assert summary['solutions']==len(answers)
            assert summary['maximum']==max(lengths)
            assert all(set(ok[r])=={row[j] for row in answers} for j,r in enumerate(roles))
            cover['exclusive' if exact else 'contains']+=1
        # A fresh word can always be assigned separately to each role.
        best=999
        for pick in product(vocab+[None],repeat=m):
            if len(set(w for w in pick if w))!=sum(w is not None for w in pick):
                continue
            cost=Counter()
            for mask,w in zip(roles.values(),pick):
                for ed in books(book):
                    for j,s in enumerate(SIGNS[:3]):
                        if (mask>>j)&1 and not (sets[ed].get(w,0)>>j)&1:
                            cost[ed,s]+=1
            if all(z<=cap[v] for v,z in cost.items()):
                best=min(best,sum(cost.values()))
        ans,_=wildcard(roles,sets,cap,book)
        assert ans==(None if best==999 else best),(i,ans,best)
        cover['no_repair' if ans is None else 'repair' if ans else 'no_change']+=1
    cover['hall_deficits']=4
    save('petits_cas',[dict(test=k,cases=v) for k,v in sorted(cover.items())])


def named():
    rows=[]
    details=[]
    # Mask which column each term belongs to and the actual spelling.
    for mode in ('working','normalized'):
        data={}
        for ed in ('P','H'):
            index=defaultdict(int)
            for row in NOTICES:
                s=row['id']
                if s not in BITS:
                    continue
                cols=('attribution','temperament') if mode=='normalized' else (ed+'_astre',ed+'_humeur')
                for field in cols:
                    if row[field]:
                        index[row[field]]|=BITS[s]
            data[ed]=index
        data['both']=merged(data['P'],data['H'])
        for copy,q in data.items():
            order=sorted(q)
            Random(14301).shuffle(order)
            inv={'x'+str(i):w for i,w in enumerate(order)}
            obs={k:q[v] for k,v in inv.items()}
            for table in TABLES:
                needs=roles(table)
                d=domains(needs,obs)
                summ,g=result(d)
                key=dict(copy=copy,form=mode,table=table)
                rows.append(dict(**key,roles=len(needs),**summ))
                for role in needs:
                    details.append(dict(**key,role=role,signs=names(needs[role]),
                                        pool=' '.join(sorted(inv[w] for w in d[role])),
                                        possible=' '.join(sorted(inv[w] for w in g[role]))))
                if mode=='normalized' and table=='AT':
                    assert summ['forced']==5
                    assert all(inv[g[r][0]]==r.split('_')[1] for r in needs)
    save('lecture_cachee',rows)
    save('lecture_details',details)


def make_bank(target,original,rng):
    need=roles(target)
    used=set()
    code={}
    choices=sorted(w for w,z in original.items() if len(w)>=4)
    for r,support in need.items():
        opt=[w for w in choices if w not in used and not original[w]&support]
        if opt:
            w=rng.choice(opt)
        else:
            while True:
                w=rng.choice(choices)[:2]+rng.choice(choices)[-3:]
                if w not in used and w not in original:
                    break
        used.add(w)
        code[r]=w
    return code


def trials(reps=100):
    rng=Random(143021)
    data=rings()
    base,_=corpus('literal',data)
    # Use words absent on every required sign in both readings.
    pool={w:base['IT'].get(w,0)|base['ZL'].get(w,0) for w in sorted(base['IT'].keys()|base['ZL'].keys())}
    records=[]
    subs=[]
    for table in TABLES:
        needs=roles(table)
        for trial in range(1,reps+1):
            key=dict(injected=table,trial=trial)
            code=make_bank(table,pool,rng)
            q={ed:{p:(s,n,list(w)) for p,(s,n,w) in data[ed].items()} for ed in EDITIONS}
            pickups=[]
            for s in SIGNS:
                opts=[p for p in data['IT'] if data['IT'][p][0]==s]
                for r,m in needs.items():
                    if not m&BITS[s]:
                        continue
                    loc=rng.choice(opts)
                    relative=rng.random()
                    for ed in EDITIONS:
                        seq=q[ed][loc][2]
                        i=int(relative*(len(seq)+1))
                        seq.insert(i,code[r])
                        pickups.append((ed,s,loc,r))
                        subs.append(dict(**key,role=r,word=code[r],sign=s,edition=ed,
                                         ring=loc,insertion_step_index=i+1))
            masks,_=corpus('literal',q)
            row=dict(**key)
            for rival in TABLES:
                dom=domains(roles(rival),masks['both'])
                row[rival]=int(match(dom)==len(dom))
                if rival==table:
                    summ,ok=result(dom)
                    assert all(code[r] in ok[r] for r in code)
                    row.update(slots=len(needs),recovered_slots=summ['forced'],
                               only_key=int(summ['solutions']==1),solutions=summ['solutions'])
            row['only_table']=int(sum(row[r] for r in TABLES)==1)
            # Remove exactly one insertion while retaining the other language data.
            ed,s,p,r=rng.choice(pickups)
            seq=q[ed][p][2]
            assert seq.count(code[r])==1
            seq[seq.index(code[r])]='?'
            masks2,b=corpus('literal',q)
            cap={(t,sig):len(b[t][2][sig]) for t in EDITIONS for sig in SIGNS}
            demand=Counter(v for z,w in code.items()
                           for v in missing(needs[z],w,EDITIONS,masks2))
            assert demand=={(ed,s):1} and cap[ed,s]>=1
            a,sol=wildcard(needs,masks2,cap,'both')
            assert a in (0,1)
            row.update(erased=ed+'-'+s+'-'+r,repair_min=a,true_code_feasible=1)
            records.append(row)
    save('injections',subs)
    save('temoins',records)
    counts=[]
    for t in TABLES:
        w=[r for r in records if r['injected']==t]
        counts.append(dict(table=t,games=len(w),retained=len(w),
                           **{k:sum(v[k] for v in w) for k in
                              ('slots','recovered_slots','only_key','only_table','AT','D','A','T',
                               'true_code_feasible','repair_min')}))
    save('temoins_bilan',counts)
    for row in counts:
        print(row)


if __name__=='__main__':
    tiny()
    named()
    trials()

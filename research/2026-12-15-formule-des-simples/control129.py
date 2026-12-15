"""Exact small cases, hidden additions and permutation checks, before manuscript."""
from axes129 import *


def smallchecks():
    rng=random.Random(SEED)
    for j in range(200):
        n=rng.randint(4,10)
        N=rng.randint(1,16)
        a=[rng.choices(list(range(n))+[None],k=12) for i in range(N)]
        for item,k in enumerate(rng.sample(range(12),n)):
            rng.choice(a)[k]=item
        for wild in (True,False):
            best,s,t,*_=axes(a,wild)
            optimum=0
            for x,y,z,k in itertools.combinations(range(n),4):
                for u in [(x,y,z,k),(x,z,y,k),(x,k,z,y)]:
                    optimum=max(optimum,simple(a,u,wild).bit_count())
            assert optimum==best and simple(a,s,wild)==t
    return 400


def known():
    records=[]
    for i in range(100):
        rng=random.Random(SEED+1+i)
        table=rng.sample(range(301,380),5)
        x,y,c,z,t=table
        rows=[]
        truth=[]
        for n in (45,50):
            insert=[(m//2%2,m%2) for m in range((3*n+2)//4)]
            insert.extend([None]*(n-len(insert)))
            rng.shuffle(insert)
            for pair in insert:
                row=rng.choices(range(1,257),k=24)
                if pair is not None:
                    k=rng.randint(0,9)
                    row[k:k+3]=[(x,y)[pair[0]],c,(z,t)[pair[1]]]
                truth.append(pair is not None)
                rows.append(tuple(row))
        starts=[u[:12] for u in rows]
        r=choose(starts[:45])[0]
        good=bool(r and r[2]==c and set(table[:2])==set(r[:2]) and set(table[3:])==set(r[3:]))
        q,cells=summary(starts[45:],r)
        assert good and q==sum(truth[45:]) and min(cells)>0
        shuffled=shufflecols(starts[:45],rng)+shufflecols(starts[45:],rng)
        noise=choose(shuffled[:45])[0]
        null,combs=summary(shuffled[45:],noise)
        damaged=[]
        for a in starts:
            u=list(a)
            rng.shuffle(u)
            damaged.append([None if rng.random()<.1 else e for e in u])
        best,_,mask,*_=axes(damaged,True)
        fixed=simple(damaged,(x,y,z,t),True)
        assert all(fixed>>p&1 for p,m in enumerate(truth) if m)
        assert best>=fixed.bit_count()>=sum(truth)
        normal=axes(starts,False)[0]
        assert normal==sum(truth)
        if i==0:
            controls=permtest(starts[45:],r,SEED+700)
            assert max(a[0] for a in controls)<=50
        records.append(dict(trial=i+1,recovered=int(good),planted=sum(truth),exact=normal,
           wild=best,actual_wild=fixed.bit_count(),held=q,rarest=min(cells),
           p_within=controls[0][0]/10000 if i==0 else '',
           p_column=controls[1][0]/10000 if i==0 else '',
           shuffled_rule=int(bool(noise)),shuffled_coverage=null,shuffled_pass=int(min(combs)>0 and 4*null>=50)))
    assert sum(r['recovered'] for r in records)>=95 and sum(r['shuffled_pass'] for r in records)<=5
    write(OUT/'known.csv',records)
    return records


def compare():
    n=smallchecks()
    print('small',n,flush=True)
    synthetic=known()
    print('synthetic',len(synthetic),flush=True)
    proven=[]
    positions=[]
    hist=[]
    summary_rows=[]
    bound=[]
    examples=[]
    for ix,(key,seq) in enumerate(standards().items()):
        cut=117 if key=='tac' else len(seq)//2
        proven.extend(provenance(key,seq,cut))
        for offset in [0,12]:
            sample=key+('_after' if offset else '')
            report,h,p=attempt(seq,cut,sample,SEED+200+10*ix+offset,offset)
            summary_rows.append(report)
            positions+=p
            hist+=h
            print(report,flush=True)
            # Equality pattern of the input alone controls retrieval.
            if offset==0:
                renamed,rev=encode(seq,SEED+620+ix)
                rule,score,num,nt=choose([u[:12] for u in renamed[:cut]])
                assert (score,num,nt)==((report['weakest'],report['fit_covered'],report['cell_sum']),
                                        report['options'],report['ties'])
                text=report['rule'].split()
                if text:
                    assert text[2]==rev[rule[2]]
                    assert set(text[:2])=={rev[w] for w in rule[:2]}
                    assert set(text[3:])=={rev[w] for w in rule[3:]}
                else:
                    assert not rule
        res,steps=bounds(seq,key)
        bound+=res
        examples+=steps
        print('max',key,res[0],flush=True)
    a=summary_rows[0]
    words=a['rule'].split()
    slot=tuple(simple([s.words[:12] for s in tac()],('calida','frigida','humida','sicca'),False)
          >>k&1 for k in range(204))
    good=bool(a['full_pass'] and set(words[:2])=={'calida','frigida'} and words[2]=='et'
              and set(words[3:])=={'humida','sicca'} and 2*sum(slot)>=204)
    write(OUT/'standards.csv',proven)
    write(OUT/'historical.csv',summary_rows)
    write(OUT/'standard_hist.csv',hist)
    write(OUT/'locations.csv',positions)
    write(OUT/'standard_bounds.csv',bound)
    write(OUT/'standard_support.csv',examples)
    dump(OUT/'validation.json',dict(enumerations=n,trials=len(synthetic),recovered=sum(r['recovered'] for r in synthetic),
          shuffled=sum(r['shuffled_pass'] for r in synthetic),tac_slots=sum(slot),passed=good))
    print('gate',good,'slots',sum(slot),flush=True)


if __name__=='__main__':
    compare()

"""Surface leakage after concatenation. Diagnostics after the masked test."""
import itertools,math
from functools import lru_cache
from masked132 import *
from synthetic_generator import transition_jsd,slot_transition_matrix
@lru_cache(maxsize=150000)
def parse(t):
    m=slot.WORD_PATTERN.fullmatch(t)
    assert m,t
    return tuple(x or '' for x in m.groups())
def matrix(w):
    return slot_transition_matrix(w)
def global_model():
    allw=[w for _,w in parser.parse_ivtff(LG/'data/IT2a-n.txt')]
    real=matrix(allw)
    m=[parse(t) for t in allw if slot.WORD_PATTERN.fullmatch(t)]
    n=len(allw)
    assert n==37886 and len(m)==29973
    q=[(a,b,c,e) for a,b,c,d,e in m]
    spread=json.loads((LG/'analysis/slot4_decomposition.json').read_text())
    parts=[[s if s!='(empty)' else '' for s,k in spread[f].items() for _ in range(k)] for f in ('sub4a','sub4b','sub4c')]
    assert set(map(len,parts))=={29420}
    # Enumerate the finite support of generator B. Any choice has positive mass.
    row=set(q)
    mids={''.join(u) for u in itertools.product(*(set(part) for part in parts))}
    cand={a+b+c+x+y or 'd' for a,b,c,y in row for x in mids}
    assert all(slot.WORD_PATTERN.fullmatch(w) for w in cand)
    assert len(row)==879
    lit=list(csv.DictReader((OUT/'unsupported.csv').open()))
    assert all(r['form'] not in cand and slot.decompose_word(r['form']).get('_fallback') for r in lit)
    iv.dump(OUT/'reach.json',dict(IT_all=n,IT_types=len(set(allw)),admitted=len(m),clean=len(parts[0]),
                                rows=len(row),middles=len(mids),choices=len(row)*len(mids),support=len(cand),
                                empirical_mass=sum(w in cand for w in allw),empirical_types=len(set(allw)&cand),
                                agreed_outside_regex=len(lit),agreed_outside_types=len({r['form'] for r in lit}),
                                fallback_also_accepts=len(lit),top_excluded=Counter(r['form'] for r in lit).most_common(12)))
    rng=np.random.default_rng(seed('common-middle'))
    rows=[]
    for rep in range(40):
        anchor,second,third,fourth=[[q[i] for i in rng.integers(len(q),size=n)] for _ in range(4)]
        mids=[''.join(seq) for seq in zip(*([part[i] for i in rng.integers(len(part),size=n)] for part in parts))]
        for label in ['row','pairs','independent']:
            z=anchor if label=='row' else second
            right=z if label!='independent' else third
            left=anchor if label!='independent' else fourth
            latent=[(anchor[i][0],left[i][1],z[i][2],mids[i],right[i][3]) for i in range(n)]
            words=[''.join(t) or 'd' for t in latent]
            parsed=[parse(w) for w in words]
            changed=sum(a!=b for a,b in zip(latent,parsed))
            moments=matrix(words)
            loss=[round(transition_jsd(r,s),8) for r,s in zip(real,moments)]
            rows.append(dict(rep=rep,draw=label,n=n,changed=changed,pre=sum(not r[0] and r[1]=='ch' for r in latent),
                             post=sum(not r[0] and r[1]=='ch' for r in parsed),js12=loss[0],js35=loss[1]))
    iv.write_csv(OUT/'surface.csv',rows)
    for label in ('row','pairs','independent'):
        print(label,{c:round(np.mean([x[c] for x in rows if x['draw']==label]),7) for c in ('changed','pre','post','js12','js35')},flush=True)
def synthetic(t,lang):
    rng=np.random.default_rng(seed('surface-'+t+lang))
    by=defaultdict(list)
    for r in corpus(t):
        if r['lang']==lang and r['cols']:by[r['sheet']].append(r['cols'])
    s=np.concatenate([np.full(len(by[k]),i,dtype=int) for i,k in enumerate(sorted(by))])
    for rep in range(50):
        records=defaultdict(list)
        for k in sorted(by):
            group=by[k]
            n=len(group)
            perm=rng.integers(n,size=(3,n))
            for j,l,u in zip(*perm):
                a,b,c,d,e=group[j]
                _,_,v,_,w=group[l]
                middle=group[u][3]
                records['row'].append((a,b,c,middle,e))
                records['pairs'].append((a,b,v,middle,w))
        for name,latent in records.items():
            after=[parse(''.join(z) or 'd') for z in latent]
            for mode,sample in [('latent',latent),('surface',after)]:
                q=[s]
                for z in (0,1,2,4):q.append(ids([x[z] for x in sample])[0])
                p,n=model(np.array(q))
                for base in ('pairs','triple'):
                    d=np.log2(p['row']/p[base])
                    yield dict(edition=t,lang=lang,rep=rep,mechanism=name,read=mode,against=base,
                               gain=round(float(d.mean()),7),positive=int(measures(d,s)))
def main():
    global_model()
    cases=[]
    for t in ['IT','ZL']:
        for g in 'AB':
            cases.extend(synthetic(t,g))
    iv.write_csv(OUT/'surface_controls.csv',cases)
    groups=defaultdict(list)
    for r in cases:
        k=tuple(r[n] for n in 'edition lang mechanism read against'.split())
        groups[k].append(r)
    summary=[]
    for k,z in groups.items():
        y=[r['gain'] for r in z]
        summary.append(dict(zip('edition lang mechanism read against'.split(),k),n=len(z),
                            positive=sum(r['positive'] for r in z),lo=min(y),mean=round(float(np.mean(y)),7),hi=max(y)))
    iv.write_csv(OUT/'surface_synthesis.csv',summary)
if __name__=='__main__':main()

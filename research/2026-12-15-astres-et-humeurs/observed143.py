"""Compare the fixed template to the text. Export the witness locations for audit."""
from corpus143 import *
from solve143 import *
from itertools import permutations


def record():
    data=rings()
    spans=[]
    fields=[]
    for e in EDITIONS:
        for loc,(s,n,words) in data[e].items():
            spans.append(dict(edition=e,sign=s,ring=loc,row=n,total=len(words),
                              readable=sum(bool(forms(z,'literal')) for z in words),
                              opaque=sum(not forms(z,'literal') for z in words)))
            for j,w in enumerate(words,1):
                fields.append(dict(edition=e,sign=s,ring=loc,index=j,field=w,
                                   usable=int(bool(forms(w,'literal'))),
                                   branches=' '.join(forms(w,'branches'))))
    save('anneaux',spans)
    save('champs',fields)
    rows=[]
    details=[]
    pools=[]
    fixes=[]
    repairs=[]
    masks={}
    for mode in MODES:
        xx,b=corpus(mode,data)
        masks[mode]=xx['both']
        for ed in BOOKS:
            q=xx[ed]
            meta=dict(mode=mode,book=ed)
            pool=domains(SUPPORTS,q)
            for r,need in SUPPORTS.items():
                for w in pool[r]:
                    hits={e:' '.join(v for s in SIGNS for v in b[e][1].get((s,w),())) for e in books(ed)}
                    pools.append(dict(**meta,role=r,word=w,expected=names(need),observed=names(q[w]),
                                      exclusive=int(q[w]==need),IT=hits.get('IT',''),ZL=hits.get('ZL','')))
            for table in TABLES:
                need=roles(table)
                key=dict(**meta,table=table)
                for exact in (False,True):
                    d=domains(need,q,exact)
                    score,good=result(d)
                    extra=dict(**key,exclusive=int(exact))
                    rows.append(dict(**extra,roles=len(need),**score))
                    for r,s in need.items():
                        details.append(dict(**extra,role=r,signs=names(s),count=len(d[r]),
                                            pool=' '.join(d[r]),retained=len(good[r]),
                                            possible=' '.join(good[r])))
                if mode=='literal':
                    cap={(e,s):len(b[e][2][s]) for e in EDITIONS for s in SIGNS}
                    cost,sol=wildcard(need,xx,cap,ed)
                    fixes.append(dict(**key,possible=int(cost is not None),minimum=cost))
                    seats=Counter()
                    for r,(w,bad) in sorted(sol.items()):
                        where=[]
                        for e,s in bad:
                            where.append(e+':'+b[e][2][s][seats[e,s]])
                            seats[e,s]+=1
                        repairs.append(dict(**key,role=r,example=w,repairs=' '.join(where)))
    save('tables',rows)
    save('roles',details)
    save('candidats',pools)
    save('lacunes',fixes)
    save('temoins_lacunes',repairs)
    return masks


def permute(observed):
    # Re-index only supports of sizes used (2,3,4).
    required={t:tuple(roles(t).values()) for t in TABLES}
    width=max(len(v) for v in required.values())
    masks=sorted(set(SUPPORTS.values()))
    # For cardinality only, k arbitrary words per role suffice.
    @lru_cache(None)
    def words(mode,exact,mask):
        return tuple(w for w,z in sorted(observed[mode].items()) if z==mask or
                     (not exact and z&mask==mask))[:width]
    pairs=[(m,x) for m in MODES for x in (0,1)]
    hist=defaultdict(Counter)
    real={}
    idx={s:i for i,s in enumerate(SIGNS)}
    which={m:tuple(idx[s] for s in SIGNS if BITS[s]&m) for m in masks}
    def generate(kind):
        if kind=='f72':
            for g in permutations(SIGNS[2:7]):
                yield SIGNS[:2]+g+SIGNS[7:]
        else:
            for d in permutations(SIGNS[:2]):
                for g in permutations(SIGNS[2:]):
                    yield d+g
    for kind,n in [('f72',120),('all',80640)]:
        for i,perm in enumerate(generate(kind)):
            if i==0:
                assert perm==SIGNS
            v=[BITS[s] for s in perm]
            p={m:sum(v[j] for j in which[m]) for m in masks}
            for mode,ex in pairs:
                q={m:words(mode,ex,p[m]) for m in masks}
                for table,needs in required.items():
                    opts=tuple(q[mask] for mask in needs)
                    # Any set of at least k choices works for k or fewer roles.
                    score=len(needs) if all(len(v)>=len(needs) for v in opts) else receive(opts)
                    key=(mode,ex,table)
                    if i==0:
                        assert score==match(domains(roles(table),observed[mode],bool(ex)))
                        real[key]=score
                    hist[kind,key][score]+=1
        assert i+1==n
    rows=[]
    for (kind,key),h in sorted(hist.items()):
        mode,ex,table=key
        observed_score=real[key]
        possible=len(required[table])
        rows.append(dict(test=kind,mode=mode,exclusive=ex,table=table,roles=possible,
                         observed=observed_score,allocations=sum(h.values()),
                         at_least=sum(z for x,z in h.items() if x>=observed_score),
                         complete=h[possible],**{'n'+str(i):h[i] for i in range(width+1)}))
    save('permutations',rows)
    assert all(sum(r['n'+str(i)] for i in range(width+1))==r['allocations'] for r in rows)


if __name__=='__main__':
    assert len(read(OUT/'temoins.csv'))==400
    observed=record()
    permute(observed)

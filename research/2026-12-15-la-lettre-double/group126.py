"""Post-hoc attribution of changes to one family of double signs at fixed word boundaries."""
from manuscript126 import audit
from bound126 import *


def replace_units(w,s):
    # Two new unit names which do not occur in either input alphabet.
    assert not set(w)&{'@','%'}
    return w.replace(s*3,'%').replace(s*2,'@')


def main():
    offered={}
    for tr,sub,kind,policy,pages in subsets():
        if sub=='43' and kind=='all' and (policy=='strict' or tr=='RK' and policy=='clear'):
            offered[tr]=[w for ws in pages.values() for w in ws if w]
    rows=[]
    for ed,s in [('RK','C'),('IT','e'),('ZL','e')]:
        ws=offered[ed if ed=='RK' else ed+'_char']
        t=[replace_units(w,s) for w in ws]
        assert all(v.replace('@',s*2).replace('%',s*3)==u for u,v in zip(ws,t,strict=True))
        c=audit(ws)
        d=audit(t)
        assert all(c[a]==d[a] for a in c if a!=s)
        scenarios=[('separate',ws),('paired',t)]
        if ed!='RK':
            u=offered[ed+'_unit']
            assert len(u)==len(ws) and all(iv.printable(w,ed)==v for w,v in zip(u,ws,strict=True))
            scenarios.append(('all_units',u))
        for op,p in scenarios:
            r=raw(ed,op,0,p)
            a=audit(p)
            r.update(changed=sum(u!=v for u,v in zip(ws,p,strict=True)),
                     letter=s,single_identity_repeated=a[s],pair_identity_repeated=a[{'all_units':'E'}.get(op,'@')],
                     triple_identity_repeated=a[{'all_units':'R'}.get(op,'%')],pairs_and_triples_only=int(op=='paired'))
            rows.append(r)
            print(ed,op,r['n'],r['sign'],r['count'],r['M'],r['changed'],a[s])
    h.write(OUT/'attribution.csv',rows)


if __name__=='__main__':
    main()

"""Prespecified controls before and separate from the manuscript comparison."""
from trials127 import *


def reading(r,both=True):
    d=r['order']
    if both:
        d=max(d,1-d)
    return r['unfamiliar']>=1000 and r['rate']>=.75 and r['pairs']>=500 and d>=.55 and 100*r['serial']>=12*r['pairs']


def recovered(r):
    return 100*r['positions']>=85*r['letters'] and 100*r['new_exact']>=60*r['new']


def evaluate(summaries,changes,negatives):
    data={}
    for m in MODES:
        rows=[r for r in summaries if r['mode']==m]
        assert len(rows)==7
        good=sum(r['correct'] for r in rows)
        predicted=sum(r['decided'] for r in rows)
        total=sum(r['letters'] for r in rows)
        data[m]=dict(success=sum(map(recovered,rows)),better=st.median(r['improvement'] for r in rows),
             stable_right=good,decided=predicted,total=total,precision=round(good/max(predicted,1),8),
             coverage=round(predicted/total,8),sensitivity=sum(reading(r,False) for r in rows),
             lost=sum(r['before']>r['after'] for r in changes if r['mode']==m))
    e=data['equal']
    ok=e['success']>=6 and e['better']>=.20 and e['lost']>=6 and data['late']['success']>=6
    stable=e['precision']>=.95 and e['coverage']>=.5
    check={}
    for c in ('frequency','shuffled','change','latin','jrb','copy'):
        z=[r for r in negatives if r['case']==c]
        assert len(z)==(30 if c=='copy' else 2 if c in ('latin','jrb') else 7)
        check[c]=sum(map(reading,z))
    disc=e['sensitivity']>=6 and data['late']['sensitivity']>=6 and (
        check['latin']+check['jrb']==0 and max(check.values())<=1)
    return dict(modes=data,negative_accepts=check,recovery=ok,stability=stable,
             discrimination=disc,allowed=ok and stable and disc)


def other_books():
    latin=prev.latin()
    for k in ('Celse','Vulgate','guide_ar','kuz_ar'):
        if k in latin:
            typ,ws,alphabet='latin',latin[k][:N],'abcdefghilmnopqrstuxyz'
        else:
            typ='jrb'
            if k=='kuz_ar':
                ws=getbook(k)
            else:
                f=UDHR/'guide_ar.json'
                assert digest(f)==prev.INPUTS[k]
                ws=[w for s in flat(h.load(f)['text']) for w in bare(s)]
            ws,alphabet=spell(ws[:N],22),ALPHA
        ct,_=conceal(ws,k,'equal',alphabet)
        est,_,_=fixed(ct,k+'equal',False)
        yield negative(k,typ,ct,est)


def copy_controls():
    # Restore breaks in exactly the previously measured simulated text.
    data,hold,*_=prev.iv.load_corpus(h.CD)
    lines=data['ZL']
    train=[l for l in lines if l.sheet not in hold]
    test=[l for l in lines if l.sheet in hold]
    gen=prev.generator_module()
    known={r['work']:r['sha256'] for r in h.read(prev.HERE/'resultats/transfer.csv')
          if r['reading']=='cur' and r['unit']=='complete'}
    for j in range(125400,125430):
        k='copy'+str(j)
        a,b,_=prev.sim_data(train,test,j,gen)
        idx={l.loc:l for l in a+b}
        values=[]
        cuts=set()
        limit=None
        for line in lines:
            if line.page not in prev.PAGES:
                continue
            if line.page in prev.PAGES[20:] and limit is None:
                limit=len(values)
            z=idx[line.loc]
            cuts.add(len(values))
            for i,w in enumerate(z.words):
                if i in z.breaks:
                    cuts.add(len(values))
                u=prev.convert(prev.iv.printable(w,'ZL')) if w else ''
                if u and '*' not in u:
                    values.append(u)
                else:
                    cuts.add(len(values))
        assert fp(values)==known[k] and limit is not None and limit in cuts
        est=match(values[:limit],k)[0]
        yield negative(k,'copy',values,est,cuts,limit)


def main():
    pilot=h.read(OUT/'pilot_books.csv')
    assert [r['work'] for r in pilot if r['mode']=='equal']==PILOT
    summaries,changes,negatives=suite(False)
    negatives+=list(other_books())
    negatives+=list(copy_controls())
    h.write(OUT/'additional.csv',negatives[3*len(TARGET):])
    d=evaluate(summaries,changes,negatives)
    h.dump(OUT/'gates.json',d)
    print(d,flush=True)


if __name__=='__main__':
    main()

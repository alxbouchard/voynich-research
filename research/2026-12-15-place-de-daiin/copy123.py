"""Exploratory controls proposed after the primary results. No retuning."""
from score123 import *
from dataclasses import replace
from simulate import sim_data,generator_module


def artificial():
    corpora,hold,*_=iv.load_corpus(Path(os.environ['PLACE_91']))
    lines=corpora['ZL']
    train=[l for l in lines if l.sheet not in hold]
    test=[l for l in lines if l.sheet in hold]
    assert len(lines)==3850 and (len(set(l.sheet for l in train)),len(hold))==(26,22)
    gen=generator_module()
    rows=[]
    for seed in range(123400,123430):
        a,b,_=sim_data(train,test,seed,gen)
        idx={l.loc:l for l in a+b}
        rebuilt=[replace(l,words=tuple(iv.printable(w,'ZL') if w else None for w in l.words))
                 for x in lines for l in [idx[x.loc]]]
        assert all((l.loc,l.breaks,len(l.words))==(m.loc,m.breaks,len(m.words))
                   for l,m in zip(rebuilt,lines,strict=True))
        rs,c=prepare(rebuilt,'daiin')
        loci={r.line.loc for r in rs}
        bg=[l for l in rebuilt if l.loc not in loci]
        models=[kernel(rs,'daiin',bg,flag) for flag in (False,True)]
        _,s=run(models,rs,set(),str(seed))
        for x in s:
            x.update(tokens=c['tokens'],eligible=c['eligible'])
            rows.append(x)
        print(seed,c['eligible'],s[-1]['bits'],s[-1]['p'],flush=True)
    iv.write_csv(OUT/'copist_scores.csv',rows)


def manual(rs):
    rng=random.Random(123877)
    out=[]
    for r in rs:
        w=r.reduced
        safe=[i for i,j in enumerate(r.slots) if not (w[j-1].endswith('y') and w[j].startswith('q'))]
        choices=safe or list(range(len(r.slots)))
        last=[i for i in choices if r.slots[i]==r.stop-2]
        out.append(replace(r,answer=(last[0] if last else rng.choice(choices))))
    return out


def diagnostic():
    rows=[]
    for name,t,match,bg,rs,c in panelset():
        if name not in ('ZL','IT'):
            continue
        rules={'R_qo':lambda a,b,last:b.startswith('qo'),
               'L_in':lambda a,b,last:a.endswith('in'),
               'y_q':lambda a,b,last:a[-1]+b[0]=='yq',
               'L_ol':lambda a,b,last:a.endswith('ol'),
               'before_last':lambda a,b,last:last}
        for cond,f in rules.items():
            flags=[[int(f(r.reduced[j-1],r.reduced[j],j==r.stop-2)) for j in r.slots] for r in rs]
            rows.append(dict(corpus=name,pattern=cond,total=len(rs),observed=sum(x[r.answer] for x,r in zip(flags,rs)),
                             uniform=round(sum(sum(x)/len(x) for x in flags),6),
                             informative=sum(len(set(x))>1 for x in flags)))
        if name=='ZL':
            fake=manual(rs)
            models=[kernel(fake,t,bg,flag) for flag in (False,True)]
            pred,stats=run(models,fake,set(),'mecanique')
            iv.write_csv(OUT/'mechanical_predictions.csv',pred)
            iv.write_csv(OUT/'mechanical_scores.csv',stats)
    iv.write_csv(OUT/'patterns.csv',rows)


if __name__=='__main__':
    diagnostic()
    artificial()

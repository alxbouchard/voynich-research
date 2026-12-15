"""Independent spot checks of the dual ridge map, placements and published summaries."""
from score123 import *
import csv


def read_table(stem):
    with (OUT/(stem+'.csv')).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def direct(rs,t,bg,held,use,ids,pred):
    train=[]
    test=[]
    ref=reference(bg,held)
    assert not {l.loc for l in bg}&{r.line.loc for r in rs}
    for ix,r in enumerate(rs):
        features=[]
        for j in r.slots:
            u=basic(r,j,t)
            if use:
                u.update(plus(r,j,t,ref))
            features.append(u)
        (test if fold(r.line.sheet)==held else train).append((ix,features))
    keys=sorted({k for ix,ds in train for row in ds for k in row})
    def center(ds):
        m=np.array([[row.get(k,0.) for k in keys] for row in ds])
        return m-m.mean(axis=0,keepdims=True)
    design=np.vstack([center(ds) for _,ds in train])
    y=np.vstack([np.eye(len(ds))[:,ids[i]]*len(ds)-1. for i,ds in train])
    w=np.linalg.solve(design.T@design+65*np.eye(len(keys)),design.T@y)
    offsets=blocks(rs)
    worst=0.
    for i,ds in test:
        u=center(ds)@w
        expu=np.exp(u)
        p=expu/expu.sum(axis=0)
        expected=np.log2(p[ids[i],np.arange(ids.shape[1])]*len(ds))
        worst=max(worst,float(np.max(np.abs(expected-pred[i]))))
    assert worst<1e-9
    return len(test)


def main():
    checks={}
    for name,t,match,bg,rs,c in panelset():
        ids=choice_vectors(rs,3)
        checked=0
        for use in (False,True):
            z=kernel(rs,t,bg,use)
            vals,preds=apply(rs,z,ids)
            checked+=direct(rs,t,bg,2,use,ids,vals)
        checks[name]=dict(direct_fold=2,n_fit_checks=4*checked,original_and_3_random=True)
    for stem in ('controls','manuscript','mechanical'):
        predictions=read_table(stem+'_predictions')
        for s in read_table(stem+'_scores'):
            rows=[r for r in predictions if r['dataset']==s['dataset'] and (s['subset']=='tout'
                or r['group']==s['subset'] or (s['subset']=='accord' and r['agreement']=='1'))]
            key={'formes':'basic','lexique':'full'}[s['model']]
            assert len({r['id'] for r in rows})==len(rows)==int(s['n'])
            hits=0
            gains=[]
            for r in rows:
                slots=r['options'].split()
                assert len(slots)>1 and r['answer'] in slots
                p=list(map(float,r[key+'_probs'].split()))
                assert abs(sum(p)-1)<1e-7
                assert max(p)-p[slots.index(r[key])]<1e-7
                hits+=r['answer']==r[key]
                gain=log2(p[slots.index(r['answer'])]*len(slots))
                assert abs(gain-float(r[key+'_bits']))<1e-5
                gains.append(gain)
            assert hits==int(s['correct']) and abs(sum(gains)/len(gains)-float(s['bits']))<1e-6
    both={d:{r['id'] for r in read_table('manuscript_predictions') if r['dataset']==d and r['agreement']=='1'}
          for d in ['IT','ZL']}
    assert both['IT']==both['ZL'] and len(both['IT'])==65
    assert len(read_table('copist_scores'))==60
    iv.dump(OUT/'checks.json',checks)
    print('Checked both regression forms, every reported placement and all score aggregates with row data.')


if __name__=='__main__':
    main()

"""Confirmatory rule within the exploratory follow-up F. No model selection."""
import numpy as np
from itertools import combinations
from pitch import OUT, rows, labels, test_groups, table, json

def main():
    gate=json.loads((OUT/'pitch_gate.json').read_text())
    if not gate['gate']:raise RuntimeError('Calibration failed')
    data=labels(np.array([float(v['beta']) for v in rows(OUT/'pitch_beta.csv')]))
    base=rows(OUT/'space_slots.csv')
    p={r['locus']:r for r in base}
    nxt={row['locus']:r['locus'] for tag in {r['ring'] for r in base} for group in [[r for r in base if r['ring']==tag]]
         for row,r in zip(group,group[1:]+group[:1])}
    preds=['ZL','IT']
    for k,g in data.items():
        for r in g:
            r['gap']=float(p[r['locus']]['width_deg'])
    flat=sum(list(data.values()),[])
    table(OUT/'pitch_slots.csv',flat)
    rng=np.random.default_rng(162608)
    core=test_groups(data,'gap',preds,99999,rng)
    out={}
    for sheet in gate['slot_sheets']:
        out[sheet]=test_groups({k:g for k,g in data.items() if g[0]['sheet']==sheet},'gap',preds)['scores']
    for panel in sorted({r['panel'] for r in flat}):
        out['omit_'+panel]=test_groups({k:g for k,g in data.items() if g[0]['panel']!=panel},'gap',preds)['scores']
    certain={k:[r for r in g if r['same']] for k,g in data.items()}
    c=test_groups({k:g for k,g in certain.items() if len(g)>=2},'gap',preds)
    out['agreement']=c['scores']
    core['same_n']=c['n']
    pairs={}
    for t in preds:
        a=[(r['gap']-s['gap'])*(r[t]-s[t]) for g in data.values() for r,s in combinations(g,2)]
        pairs[t]=dict(agree=sum(u>0 for u in a),disagree=sum(u<0 for u in a),tie=sum(u==0 for u in a))
    # SD of error = 4% of nominal interval. One draw per head and replicate.
    n=1000
    jitter={loc:rng.normal(0,.04*360/sum(t['ring']==r['ring'] for t in base),n) for loc,r in p.items()}
    from ring_sim import norm
    x2=np.zeros(n);y2=np.zeros(2);links=np.zeros((n,2))
    for g in data.values():
        x=norm(np.array([r['gap']+jitter[nxt[r['locus']]]-jitter[r['locus']] for r in g]).T)
        y=norm(np.array([[r[t] for r in g] for t in preds]))
        x2+=(x*x).sum(axis=1);y2+=(y*y).sum(axis=1)
        links+=x@y.T
    q=np.quantile(links/np.sqrt(x2[:,None]*y2),[.05,.5,.95],axis=0)
    strong=gate['scenarios'][-1]['q05']
    return dict(core=core,order=preds,checks=out,pairs=pairs,jitter_q05_q50_q95=q.round(8).tolist(),
                pass_all=bool(min(core['scores'])>=.25 and max(core['p'])<=.01 and min(map(min,out.values()))>0),
                below_strong_q05=all(x<q5 for x,q5 in zip(core['scores'],strong)))

if __name__=='__main__':
    r=main()
    (OUT/'pitch.json').write_text(json.dumps(r,indent=2)+'\n')
    print(r)

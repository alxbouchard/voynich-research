"""The two endpoints are released only if their control passes."""
from sites146 import assemble,read,save,Counter
from calibrate146 import Design,ready,TOL,ALPHA,toy
import numpy as np

def decimals(x):return f'{x:.9f}'
def string(rows):return [{k:str(v) for k,v in row.items()} for row in rows]
def apply():
    toy()
    assert ready()==['choice','height']
    _,lines,sites,letters,_,_=assemble()
    assert string(lines)==read('lines') and string(sites)==read('sites')
    d=Design(lines,sites)
    keys=[letters[i['word_id']] for i in sites]
    names='ktpf'
    signs=np.array([names.index(q['eva']) for q,_ in keys])
    heights=np.array([int(q['y1'])-int(q['y0']) for q,_ in keys])
    outcomes=dict(choice=d.residual((signs>=2)[None,:].astype(float)),
                  height=d.residual(np.log(heights)[None,:],signs))
    details=[]
    for i,(q,w) in enumerate(keys):
        r=sites[i]
        details.append(dict(**r,word=w,glyph=q['eva'],height=heights[i],y0=q['y0'],y1=q['y1'],
                          side=d.raw[i],dx=d.x[i]-d.end[d.line[i]],expected=decimals(d.expected[i]),
                          weight=decimals(d.weight[i]),**{k+'_residual':decimals(y[0,i]) for k,y in outcomes.items()}))
    save('observations',details)
    desc=[]
    for s in [-1,0,1]:
        for glyph in ['all',*names]:
            use=(d.raw==s)&(True if glyph=='all' else (signs==names.index(glyph)))
            if not use.any():continue
            h=heights[use]
            desc.append(dict(side=s,glyph=glyph,n=len(h),pf=np.sum(signs[use]>=2),
                    proportion=decimals((signs[use]>=2).mean()),height=decimals(h.mean()),
                    median=np.median(h),lo=h.min(),hi=h.max()))
    save('descriptive',desc)
    print(desc[::5])
    comparison=[]
    breakdown=[]
    weights=d.permute(19999,146002)
    sims=read('simulation')
    for test,y in outcomes.items():
        info,parts,perm=d.evaluate(weights,y)
        assert abs(((y*d.weight).sum())-info['score'][0])<TOL
        score=info['score'][0]
        count=(perm[0]>=score-TOL).sum()
        below=sum(float(r['score'])<=score+TOL for r in sims if r['test']==test and r['setting']=='positive')
        comparison.append(dict(test=test,observed=decimals(score),random_mean=decimals(perm.mean()),
            random_sd=decimals(perm.std()),ge=count,B=perm.shape[1],p=decimals(info['proba'][0]),
            positive_sheets=info['positive'][0],lowest_other_five=decimals(info['minimum'][0]),
            simulation_le=below,decision=int(info['decision'][0])))
        for j,v in enumerate(d.sheets):
            use=d.sheet==j
            breakdown.append(dict(test=test,sheet=v,n=use.sum(),below=(d.raw[use]==-1).sum(),
               buffer=(d.raw[use]==0).sum(),clear=(d.raw[use]==1).sum(),
               contribution=decimals(parts[0,j]),elsewhere=decimals(score-parts[0,j])))
    save('summary',comparison)
    save('sheets',breakdown)
    print(comparison)
    print('Groups with both sides',sum(set(d.raw[d.line==j])>={-1,1} for j in range(len(lines))))
    print('Varying class',sum(len(set(signs[d.line==j]>=2))>1 for j in range(len(lines))))
    print('Eligible counts',Counter(r['end_trust'] for r in lines))
if __name__=='__main__':apply()

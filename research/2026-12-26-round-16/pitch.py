"""Does predicted physical width add information beyond the count? Calibration."""
import re,string,sys,json
from itertools import permutations
import numpy as np
from collections import defaultdict,Counter
from inputs import read_ed,reg,OUT,rows,table
from ring_sim import norm
from measure import raw_image
from ring_check import LETTERS

features=list(string.ascii_lowercase)+'ch sh ck ct cp cf kh th ph fh ii'.split()
def feature(s):
    cnt=Counter(s)+Counter(s[i:i+2] for i in range(len(s)-1))
    return np.array([cnt[k] for k in features],float)

def sample():
    p,z=read_ed('ZL3b')
    sources,m=reg()
    lines=defaultdict(list)
    for k,row in m.items():
        name,idx=k.rsplit('.w',1)
        if name not in z:continue
        panel=z[name]['page'];hand=p[panel].get('H')
        if hand not in ('1','2','3','4','5'):continue
        j=int(idx)-1
        l,t,r,b=row['ink'];s=row['eva']
        if not re.fullmatch('[a-z]{3,12}',s) or not 32<=r-l<=370 or not 10<=b-t<=170:continue
        if j>=len(z[name]['words']) or z[name]['words'][j]!=s:continue
        lines[name].append((j,dict(id=k,line=name,panel=panel,hand=hand,word=s,scan=row['image'],
                           trust=row['trust'],x0=l,y0=t,x1=r,y1=b,pixels=r-l)))
    train=defaultdict(list);test=defaultdict(list)
    for name,data in sorted(lines.items()):
        g=[r for j,r in sorted(data)]
        if not all(q['scan']==s['scan'] and q['x0']<s['x0'] for q,s in zip(g,g[1:])):continue
        for r in g:
            (test if r['hand']=='4' else train)[(name,len(r['word']))].append(r)
    return [{k:g for k,g in src.items() if len(g)>=2} for src in (train,test)]

def fit(train):
    A=30*np.eye(len(features));b=np.zeros(len(features))
    for k,g in train.items():
        X=np.array([feature(r['word']) for r in g]);X-=X.mean(axis=0)
        y=np.array([r['pixels'] for r in g],float);y-=y.mean()
        A+=X.T@X;b+=X.T@y
    return np.linalg.solve(A,b).round(8)

def profile(im,r):
    # Robust horizontal ink support. Use the central box for background and
    # contrast but extend boundaries by 6 pixels on both sides.
    a,b,c,d=[r[k] for k in ('x0','y0','x1','y1')]
    g=np.array(im.crop((a-6,b,c+6,d)),float)
    lo,hi=np.percentile(g[:,6:-6],[5,80])
    v=np.clip((hi-g)/max(5.,hi-lo)-.40,0.,.60).sum(axis=0)
    z=np.cumsum(v)
    return int(np.searchsorted(z,.97*z[-1])-np.searchsorted(z,.03*z[-1]))

def prepare():
    paths={r['item']:r for r in rows(OUT/'astronomy.csv')}
    train,test=sample()
    beta=fit(train)
    table(OUT/'pitch_beta.csv',[dict(feature=k,beta=float(v)) for k,v in zip(features,beta)])
    ims={}
    checks=[]
    for k,g in test.items():
        for r in g:
            scan=r['scan']
            if scan not in ims:ims[scan]=raw_image(paths[scan]).convert('L')
            r.update(pred=round(float(feature(r['word'])@beta),6),ink=profile(ims[scan],r))
            checks.append(r)
    table(OUT/'pitch_transfer.csv',checks)
    return train,test,beta

def scores(g,geom,preds):
    x=norm(np.array([[float(r[geom]) for r in g]]))[0]
    y=norm(np.array([[float(r[p]) for r in g] for p in preds]))
    return x,y

def test_groups(data,geom,preds,draws=0,rng=None):
    score=np.zeros((1+draws,len(preds)))
    xx=0.;yy=np.zeros(len(preds)); panels=defaultdict(lambda:np.zeros(len(preds)))
    for k,g in data.items():
        x,y=scores(g,geom,preds)
        xx+=x@x;yy+=(y*y).sum(axis=-1)
        score[0]+=y@x
        panels[g[0]['panel']]+=y@x
        if draws:
            order=np.argsort(rng.random((draws,len(x))),axis=1)
            score[1:]+=x[order]@y.T
    score/=np.sqrt(np.maximum(1e-20,xx*yy))
    return dict(cells=len(data),n=sum(map(len,data.values())),scores=score[0].round(8).tolist(),
        p=((score>=score[0]-1.e-10).mean(axis=0).round(8).tolist() if draws else []),
        panel_dots={p:v.round(8).tolist() for p,v in panels.items()})

def transfer(train,test):
    rng=np.random.default_rng(162606)
    report=dict(train_n=sum(map(len,train.values())),train_cells=len(train),
                train_hands=sorted(set(g[0]['hand'] for g in train.values())),pass_control=True)
    for key in ['pixels','ink']:
        x=test_groups(test,key,['pred'],9999,rng)
        report[key]=x
        n=len(x['panel_dots'])
        ok=(x['n']>=120 and n>=5 and x['scores'][0]>=.30 and x['p'][0]<=.01 and
            sum(v[0]>0 for v in x['panel_dots'].values())>n/2)
        report['pass_control'] &= ok
    return report

def labels(beta):
    d={r['locus']:r for r in rows(LETTERS)}
    groups=defaultdict(list)
    for r in rows(OUT/'space_slots.csv'):
        u=d[r['locus']]
        if not all(re.fullmatch('[a-z]+',u[k]) for k in ['ZL','IT']) or len(u['ZL'])!=len(u['IT']):continue
        key=(r['ring'],len(u['ZL']))
        groups[key].append(dict(ring=r['ring'],panel=r['panel'],sheet=r['bifolium'],locus=r['locus'],
                  count=len(u['ZL']),same=int(u['ZL']==u['IT']),angle=int(r['head_2000'])*.18,
                  ZL=round(float(feature(u['ZL'])@beta),6),IT=round(float(feature(u['IT'])@beta),6)))
    return {k:g for k,g in groups.items() if len(g)>1}

def simulate(data):
    rng=np.random.default_rng(162607)
    res=[]
    for label,rho in [('independent',0),('by_angle',0),('moderate',.45),('strong',.80)]:
        repetitions=1000
        values=np.zeros((repetitions,1000,2));xx=np.zeros((repetitions,1,1));yy=np.zeros(2)
        phase={k:rng.uniform(0,2*np.pi,(repetitions,1)) for k in sorted({k[0] for k in data})}
        for (ring,c),g in data.items():
            n=len(g)
            pred=norm(np.array([[r[k] for r in g] for k in ['ZL','IT']]))
            noise=rng.normal(size=(repetitions,n))
            gap=rho*pred[0]+np.sqrt(1-rho**2)*noise
            if label=='by_angle':
                gap+=np.sin(phase[ring]+np.radians([r['angle'] for r in g]))
            x=norm(gap)
            xx+=(x*x).sum(axis=1)[:,None,None];yy+=(pred*pred).sum(axis=1)
            if n>8:raise RuntimeError('unexpected cell')
            choices=np.array(list(permutations(range(n))))
            cross=np.einsum('bi,dki->bkd',x,pred[:,choices])
            j=rng.integers(len(choices),size=(repetitions,1000))
            j[:,0]=0
            values+=cross[np.arange(repetitions)[:,None],j]
        values/=np.sqrt(np.maximum(1e-20,xx*yy))
        p=(values>=values[:,:1]-1e-10).mean(axis=1)
        s=values[:,0]
        ok=int(np.sum(((s>=.25)&(p<=.01)).all(axis=1)))
        res.append(dict(case=label,passed=ok,books=repetitions,q05=np.quantile(s,.05,axis=0).round(8).tolist(),
                        median=np.median(s,axis=0).round(8).tolist(),q95=np.quantile(s,.95,axis=0).round(8).tolist()))
    return dict(scenarios=res,pass_sim=max(r['passed'] for r in res[:2])<=30 and res[-1]['passed']>=800)

def run_checks():
    train,test,beta=prepare()
    r=transfer(train,test)
    data=labels(beta)
    r.update(slot_n=sum(map(len,data.values())),slot_cells=len(data),slot_sheets=sorted(set(g[0]['sheet'] for g in data.values())))
    r['coverage']=r['slot_n']>=75 and r['slot_cells']>=24 and len(r['slot_sheets'])==2
    if r['coverage'] and r['pass_control']:
        r.update(simulate(data))
    r['gate']=bool(r['coverage'] and r['pass_control'] and r.get('pass_sim',False))
    (OUT/'pitch_gate.json').write_text(json.dumps(r,indent=2)+'\n')
    return r
if __name__=='__main__':print(run_checks())

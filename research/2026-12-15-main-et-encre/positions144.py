"""Exploratory distinguishability ceiling for physical vs textual gradients."""
from density144 import *

def residuals():
    cells=defaultdict(list)
    for p,rows in fielddata("cross").items():
        for v in rows:
            cells[p,v['case'],(int(v['rank'])-1)//6].append(int(v['contrast']))
    out=defaultdict(list)
    for (p,c,g),a in cells.items():
        if len(a)>=5:
            med=median(a)
            out[c].extend(v-med for v in a)
    return {c:np.array(v)-mean(v) for c,v in out.items()}

def axis_data():
    group=[]
    for r in read('target_boxes'):
        if r['page']!='f115r' or not (13<=int(r['rank'])<=22) or r['contrast']=='':continue
        x=int(r['x0'])+int(r['x1'])
        y=int(r['y0'])+int(r['y1'])
        group.append((int(r['rank']),x,y,r['word'],int(r['letter']),r['case']))
    group.sort()
    assert len(set(group))==len(group)>200
    n=len(group)
    # Stable sorting for height, then horizontal position and source order
    height=np.argsort(sorted(range(n),key=lambda i:(group[i][2],group[i][1])))
    assert sorted(height)==list(range(n))
    return group,np.arange(n),height

def profile(ranks,k,shape):
    if shape=='sudden':
        fraction=(ranks>=k).astype(float)
    else:
        fraction=np.clip(.5+(ranks+.5-k)/(.30*len(ranks)),0,1)
    return 135.-40.*fraction

def run():
    rng=np.random.default_rng(144018)
    rows,x,y=axis_data()
    n=len(rows)
    z=rng.permutation(n)
    cuts=[]
    for j in range(1,n):
        if 5*min(j,n-j)<n:continue
        cuts.append(dict(after=j,total=n,left_line=rows[j-1][0],right_line=rows[j][0],
            next_line=int(rows[j-1][0]!=rows[j][0]),
            disagree=int(np.count_nonzero((x<j)!=(y<j))),
            shuffled=int(np.count_nonzero((x<j)!=(z<j)))))
    write('cuts',cuts)
    pool=residuals()
    cases=np.array([q[-1] for q in rows])
    assert set(cases)==CASES
    sims=[]
    for model,other in [('shuffled',z),('height',y)]:
        for shape in ('sudden','ramp'):
            for pc in range(30,71,5):
                j=round(pc*n/100)
                a,b=[profile(r,j,shape) for r in (x,other)]
                for direction,truth in [('sequence',a),(model,b)]:
                    samples=np.empty((200,n))
                    for c in sorted(CASES):
                        mask=cases==c
                        samples[:,mask]=rng.choice(pool[c],size=(len(samples),int(mask.sum())))
                    scores=samples+truth
                    da=((scores-a)**2).sum(axis=1)
                    db=((scores-b)**2).sum(axis=1)
                    correct=int(np.sum(da<db if direction=='sequence' else db<da))
                    sims.append(dict(other=model,shape=shape,percent=pc,cut=j,truth=direction,
                         different=int(np.count_nonzero(a!=b)),n=len(samples),correct=correct,
                         ties=int(np.sum(da==db)),passed=int(correct>=180)))
    write('separation',sims)
    diag=[]
    for model in ('shuffled','height'):
        for shape in ('sudden','ramp'):
            for direction in ['sequence',model]:
                r=[v for v in sims if v['other']==model and v['shape']==shape and v['truth']==direction]
                diag.append(dict(other=model,shape=shape,truth=direction,locations=len(r),
                            passed=sum(v['passed'] for v in r),worst=min(v['correct'] for v in r),
                            best=max(v['correct'] for v in r),n_each=200))
    write('separation_total',diag)
    print(*diag,sep='\n')
    inv=sum(int(np.sum(y[i+1:]<v)) for i,v in enumerate(y))
    between=sum(int(np.sum((y[i+1:]<val)&(np.array([r[0] for r in rows[i+1:]])>rows[i][0])))
                for i,val in enumerate(y))
    print(n,inv,between,n*(n-1)//2)
    print([r for r in cuts if r['next_line']])
    write('inversions',[dict(n=n,total=n*(n-1)//2,inverted=inv,cross_line=between,
                min_disagree=min(t['disagree'] for t in cuts),max_disagree=max(t['disagree'] for t in cuts),
                min_random=min(t['shuffled'] for t in cuts),max_random=max(t['shuffled'] for t in cuts),
                calibration=int(all(v['passed'] for v in sims)))])
    if not all(q['passed'] for q in sims):
        print('Stop. No fit to real contrast values.')
    else:
        raise RuntimeError('Gates passed, implement pre-specified descriptive comparison.')
if __name__=='__main__':run()

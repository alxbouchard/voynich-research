"""Fixed-site controls. Run before obtaining the true signs and heights."""
from gate146 import gate,read,save
import itertools,math
import numpy as np

BATCH=1000
ALPHA=.005
TOL=1e-9

def index(seq):
    names,idx=np.unique(seq,return_inverse=True)
    return list(map(str,names)),idx

def center(x,ids):
    """Center each row using its own (possibly varying) integer groups."""
    i=np.broadcast_to(ids,x.shape)
    j=(i+np.arange(len(x))[:,None]*(int(i.max())+1)).ravel()
    count=np.bincount(j)
    sums=np.bincount(j,weights=x.ravel())
    return x-(sums[j]/count[j]).reshape(x.shape)

def encode(dx):
    return (dx>=60).astype(np.int8)-(dx<=-60).astype(np.int8)

class Design:
    def __init__(self,lines,sites):
        self.lines,self.sites=lines,sites
        self.pages,page=index([r['page'] for r in lines])
        self.sheets,sheet=index([r['sheet'] for r in lines])
        idx={r['loc']:i for i,r in enumerate(lines)}
        assert len(idx)==len(lines)
        self.line=np.array([idx[r['loc']] for r in sites])
        self.block=[np.where(page==j)[0] for j in range(len(self.pages))]
        self.page=page[self.line]
        self.sheet=sheet[self.line]
        self.x=np.array([float(r['x']) for r in sites])
        self.end=np.array([int(r['end']) for r in lines])
        self.raw=encode(self.x-self.end[self.line])
        self.expected=np.empty(len(self.x))
        for index_,members in enumerate(self.block):
            m=(self.page==index_)
            self.expected[m]=encode(self.x[m,None]-self.end[members]).mean(1)
        self.weight=self.raw-self.expected
        self.groups=np.eye(len(self.sheets))[self.sheet]
    def shuffle(self,perms):
        assert (perms.shape[1]==len(self.lines))
        return encode(self.x-self.end[perms[:,self.line]])-self.expected
    def permute(self,n,seed):
        rng=np.random.default_rng(seed)
        p=np.empty((n,len(self.lines)),int)
        for b in self.block:
            p[:,b]=b[rng.random((n,len(b))).argsort(axis=1)]
        return self.shuffle(p)
    def residual(self,values,glyph=None):
        if glyph is not None:
            assert glyph.min()>=0 and glyph.max()<4
            values=center(values,4*self.page+glyph)
        return center(values,self.line)
    def evaluate(self,null_weights,residual):
        parts=(residual*self.weight)@self.groups
        score=parts.sum(1)
        null=residual@null_weights.T
        p=((null>=score[:,None]-TOL).sum(1)+1)/(len(null_weights)+1)
        npositive=(parts>TOL).sum(1)
        smallest=(score[:,None]-parts).min(1)
        stable=(npositive>=5)&(smallest>TOL)
        passed=(p<=ALPHA)&stable
        return dict(score=score,proba=p,positive=npositive,minimum=smallest,
                    stable=stable,decision=passed),parts,null

def toy():
    """Exhaust 3! x 2! assignments, including a tied endpoint and exact cutoffs."""
    pages='ABABA'
    lines=[dict(page=pg,loc=i,sheet=pg,end=e) for i,(pg,e) in enumerate(zip(pages,[180,230,300,230,500]))]
    sites=[dict(loc=i,x=x) for i,xs in enumerate([[120,220,600],[200,340],[360,150],[170],[260,480,610]]) for x in xs]
    d=Design(lines,sites)
    z=np.array([0,1,0,1,0,0,1,1,1,1,0],float)
    perms=[]
    for a,b in itertools.product(itertools.permutations((0,2,4)),itertools.permutations((1,3))):
        perms.append([a[0],b[0],a[1],b[1],a[2]])
    w=d.shuffle(np.array(perms))
    assert len(w)==12 and np.allclose(w.mean(0),0) and np.allclose(w[0],d.weight)
    scores=[]
    for perm in perms:
        total=0.
        for j,site in enumerate(sites):
            k=site['loc']
            this=[u for u,v in enumerate(sites) if v['loc']==k]
            centered=z[j]-sum(z[u] for u in this)/len(this)
            pool=[i for i,c in enumerate(pages) if c==pages[k]]
            def sign(i):
                delta=site['x']-lines[i]['end']
                return int(delta>=60)-int(delta<=-60)
            total+=centered*(sign(perm[k])-sum(sign(i) for i in pool)/len(pool))
        scores.append(total)
    r,_,null=d.evaluate(w,d.residual(z[None,:]))
    assert np.allclose(scores,null[0]) and abs(r['score'][0]-scores[0])<TOL
    assert np.allclose(center(np.array([[2.,3.,4.],[3.,4.,7.]]),np.array([[0,0,1],[1,0,1]])),
                       [[-.5,.5,0.],[-2.,0.,2.]])
    assert d.raw[0]==-1 and d.raw[5]==1
    return [dict(case=i,score=f'{s:.9f}') for i,s in enumerate(scores)]

def draw(d,n=BATCH):
    """Same covariates and random draws in opposite directions. No empirical letters."""
    rng=np.random.default_rng(14602026)
    z=center(d.x[None,:],d.page)/800
    def nuisance(a,b,c):
        return (a*rng.normal(size=(n,len(d.pages)))[:,d.page]+
                b*rng.normal(size=(n,len(d.lines)))[:,d.line]+c*z)
    logit=-1.5+nuisance(.35,.45,.5)
    u=rng.random(logit.shape)
    glyph=rng.choice(4,size=u.shape,p=[.46,.30,.20,.04])
    height=4.1+np.array([0.,.04,.15,.13])[glyph]+nuisance(.06,.1,.05)+.24*rng.standard_normal(u.shape)
    for condition,direction in [('positive',1),('null',0),('inverse',-1)]:
        offset=direction*d.raw/2
        y=u<1/(1+np.exp(-(logit+offset*math.log(4.))))
        yield 'choice',condition,d.residual(y.astype(float))
        yield 'height',condition,d.residual(height+offset*math.log(1.2),glyph)

def summarise(records):
    output=[]
    for test in ('choice','height'):
        for setting in ('positive','null','inverse'):
            data=[r for r in records if r['test']==test and r['setting']==setting]
            size=len(data)
            assert size==BATCH
            hits=sum(int(r['decision']) for r in data)
            good=(hits>=.8*size if setting=='positive' else hits<=.02*size)
            percentiles=np.percentile([float(r['score']) for r in data],[.5,5,50,95,99.5])
            output.append(dict(test=test,setting=setting,N=size,
                               nominal=sum(float(r['proba'])<=ALPHA for r in data),hits=hits,ok=int(good),
                               **{k:f'{v:.6f}' for k,v in zip(['p005','p05','p50','p95','p995'],percentiles)}))
    return output

def ready():
    assert gate()
    rows=summarise(read('simulation'))
    return [test for test in ('choice','height') if all(t['ok'] for t in rows if t['test']==test)]

def main():
    assert gate()
    save('exact',toy())
    d=Design(read('lines'),read('sites'))
    assert len(d.sheets)==6
    weights=d.permute(1999,146001)
    runs=[]
    for test,cond,res in draw(d):
        stats,_,_=d.evaluate(weights,res)
        for i in range(BATCH):
            row=dict(test=test,setting=cond,trial=i+1)
            row.update({k:f'{v[i]:.9f}' if v.dtype.kind=='f' else int(v[i]) for k,v in stats.items()})
            runs.append(row)
    save('simulation',runs)
    save('controls',summarise(runs))
    print(read('controls'))
    print('Allowed',ready())
if __name__=='__main__':main()

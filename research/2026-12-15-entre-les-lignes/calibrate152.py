"""Controls at the exact eligible geometry. Runs without evaluating the unshifted contrast."""
from sites152 import *
from itertools import product
from gate152 import check

GRID=np.arange(-36,37,12)
SIDES=('top','bottom')
TRIALS=1000

def masks(records):
    # columns = upper / lower presence, upper / lower precision in units of 1/80
    cube=np.empty((len(records),len(GRID),4),dtype=np.int32)
    for i,r in enumerate(records):
        x=float(r['x'])
        for s,d in enumerate(SIDES):
            p=segment(r,d)
            assert all(1<=X-a<=77 for a,X in p)
            for j,u in enumerate(GRID):
                a,b=80*presence(p,x+u),80*precise(p,x+u)
                assert 0<=a<=80 and -80<=b<=80 and abs(a-round(a))+abs(b-round(b))<1e-8
                cube[i,j,s]=round(a)
                cube[i,j,s+2]=round(b)
    return cube

def blocksums(keys):
    names=sorted(set(keys))
    index={n:j for j,n in enumerate(names)}
    labels=np.array([index[k] for k in keys])
    return names,labels,np.bincount(labels)

def design(records):
    names,g,n=blocksums([r['sheet'] for r in records])
    assert len(n)>=16 and n.sum()>=600
    sections={r['sheet']:r['section'] for r in records}
    assert len({(r['sheet'],r['section']) for r in records})==len(names)
    return names,g,n,np.array([sections[j] for j in names])

def decide(top,bot,n,sections,flips):
    # Rows are bifeuillets. Columns are trials. top and bot are summed precision.
    assert top.shape==bot.shape and top.shape[0]==len(n)==flips.shape[1]
    w=np.sqrt(n)
    U=top/w[:,None]
    D=(top-bot)/w[:,None]
    t=D.sum(axis=0)
    hits=((flips@D)>=t[None,:]-1e-9).sum(axis=0)
    p=(1+hits)/(1+len(flips))
    stable=(t[None,:]-D).min(axis=0)>1e-9
    local=np.array([D[sections==s].sum(axis=0) for s in 'HBS'])
    consistent=((local>1e-9).sum(axis=0)>=2)&(local[:2].max(axis=0)>1e-9)
    above=U.sum(axis=0)>1e-9
    success=(p<=.01)&stable&consistent&above
    return dict(hits=hits,p=p,above=above,stable=stable,consistent=consistent,success=success)

def toy():
    # Integer and half-pixel cases, clipping, endpoint contact and line sharing.
    for x in np.arange(-75,75.5,.5):
        gaps=[(-47,-19),(-5,12),(22,27),(48,79)]
        def slow(c):
            return sum(any(a<=v/2<X for a,X in gaps) for v in range(int(2*c)-20,int(2*c)+20))/40
        assert abs(presence(gaps,x)-slow(x))<1e-9
        assert abs(precise(gaps,x)-(slow(x)-(slow(x-45)+slow(x+45))/2))<1e-9
    assert presence([(10,15)],0)==presence([],0)==0
    assert presence([(-5,12)],0)==.75
    assert precise([(-10,10)],0)==1
    n=np.array([1,4,9,16,25,36,49])
    flips=np.array(list(product([-1.,1.],repeat=len(n))))
    groups=np.array(list('HHBBSSS'))
    upper=np.array([[1,2,3,4,5,6,7],[1,2,3,0,0,6,7],[2,-1,3,8,7,1,-8],[0]*7],float).T
    lower=np.zeros_like(upper)
    result=decide(upper,lower,n,groups,flips)
    for j,items in enumerate(upper.T):
        z=[a/(i+1) for i,a in enumerate(items)]
        vals=[sum(t*v for t,v in zip(s,z)) for s in product([-1,1],repeat=7)]
        h=sum(v>=sum(z)-1e-9 for v in vals)
        assert h==result['hits'][j]
        assert result['p'][j]==(1+h)/129
    assert list(result['hits'][[0,1,3]])==[1,4,128]
    assert not any(result['success'])
    # Eight equally weighted positive effects suffice under the add-one rule.
    signs8=np.array(list(product([-1.,1.],repeat=8)))
    yes=decide(np.ones((8,1)),np.zeros((8,1)),np.ones(8),np.array(list('HHBBSSSS')),signs8)
    assert yes['success'][0] and yes['p'][0]==2/257
    assert np.array_equal(pick(np.array([[[2,2,0],[1,2,4]]]),
                              np.array([[[.1,.8,.3],[.9,.4,.2]]])),[[1,2]])

def pick(areas,noise):
    # Rows of the last axis contain integer areas. Random noise only resolves ties.
    return np.argmax(areas+noise,axis=-1)

def signs(rng,size):
    return rng.choice([-1.,1.],size=size)

def calibrate():
    check()
    toy()
    sites=[r for r in read('sites') if r['kind']=='high']
    names,g,n,sections=design(sites)
    lines,u,_=blocksums([r['loc'] for r in sites])
    assert len({(r['loc'],r['sheet']) for r in sites})==len(lines)
    L,B=len(lines),len(names)
    sheets=np.zeros(L,int)
    sheets[u]=g
    assert (sheets[u]==g).all()
    A=np.zeros((L,len(GRID),4),dtype=np.int32)
    np.add.at(A,u,masks(sites))
    rng=np.random.default_rng(1520301)
    flips=signs(np.random.default_rng(1520302),(1999,B))
    sets=['none','upper','lower','both']
    tallies={k:np.zeros((2,B,TRIALS),dtype=np.int64) for k in sets}
    for lo in range(0,TRIALS,25):
        hi=lo+25
        pref=signs(rng,(25,B))[:,sheets]>0
        selected=rng.random((25,L))<.25
        random=rng.integers(len(GRID),size=(25,L))
        noise=rng.random((25,L,len(GRID)))
        a,b=[pick(A[None,:,:,k],noise) for k in [0,1]]
        joint=pick(A[None,:,:,0]+A[None,:,:,1],noise)
        for key,opt in zip(sets,[random,np.where(pref,a,b),np.where(pref,b,a),joint]):
            choices=np.where(selected,opt,random)
            z=A[np.arange(L)[None,:],choices]
            top=np.where(pref,z[:,:,2],z[:,:,3])
            bot=np.where(pref,z[:,:,3],z[:,:,2])
            for i,C in enumerate([top,bot]):
                np.add.at(tallies[key][i,:,lo:hi],sheets,C.T)
    out=[]
    for k,(a,b) in tallies.items():
        results=decide(a/80,b/80,n,sections,flips)
        hits=int(results['success'].sum())
        ok=hits>=800 if k=='upper' else hits<=25
        out.append(dict(model=k,lines=L,sites=len(sites),sheets=B,trials=TRIALS,sign_flips=len(flips),
                        p_only=int((results['p']<=.01).sum()),all_criteria=hits,passed=int(ok)))
    save('controls',out)
    for r in out:print(r)
    return all(r['passed'] for r in out)
if __name__=='__main__':
    if not calibrate():raise SystemExit('Power or specificity insufficient. No inference.')

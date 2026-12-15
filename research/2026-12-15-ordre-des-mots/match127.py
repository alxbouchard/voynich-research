"""Inference from aggregate unordered length and internal pair counts. No script-specific labels."""
from books127 import *
import struct,subprocess,functools

A=len(ALPHA)
L=8
SCALE=100000
EXE=AUX/'pairs'


def stats(ws,symbols):
    code={c:i for i,c in enumerate(symbols)}
    n=len(symbols)
    hist=collections.Counter(bag(w) for w in ws if w)
    u=np.zeros((L,n),dtype=np.int64)
    p=np.zeros((L,n,n),dtype=np.int64)
    for w,f in hist.items():
        k=min(len(w),L)-1
        ar=[code[c] for c in w]
        for i,c in enumerate(ar):
            u[k,c]+=f
            for d in ar[:i]:
                p[k,c,d]+=f
                p[k,d,c]+=f
    assert int(p.sum())==sum(len(w)*(len(w)-1)*f for w,f in hist.items())
    assert (p==p.transpose(0,2,1)).all()
    return u,p


def build_reference():
    ws=load_words('reference')
    u,p=stats(ws,ALPHA)
    np.savez(AUX/'inside.npz',u=u,p=p)
    record={'reference':fp(ws),'shapes':[list(u.shape),list(p.shape)],'letters':int(u.sum()),'pairs':int(p.sum()),
            'sha':hashlib.sha256(u.astype('<i8').tobytes()+p.astype('<i8').tobytes()).hexdigest()}
    h.dump(OUT/'inside.json',record)
    print(record,flush=True)


@functools.cache
def learn():
    ref=np.load(AUX/'inside.npz')
    u,p=ref['u'],ref['p']
    refinfo=h.load(OUT/'inside.json')
    assert refinfo['reference']==layout()['reference'] and refinfo['sha']==hashlib.sha256(
        u.astype('<i8').tobytes()+p.astype('<i8').tobytes()).hexdigest()
    # Smoothing for the marginal probabilities by length.
    prior=u.sum(axis=0)/u.sum()
    q=(u+100*prior)/(u.sum(axis=1,keepdims=True)+100)
    # Ordered draws at two distinct positions, including the diagonal.
    pair=p+250*q[:,:,None]*q[:,None,:]
    pair/=pair.sum(axis=(1,2),keepdims=True)
    a=pair.sum(axis=2)
    logodds=np.log(pair/(a[:,:,None]*a[:,None,:]))
    return np.log(prior),np.log(q),logodds


def weights(u,p,baseline=False,coef=1.):
    prior,shape,pair=learn()
    freq=u.sum(axis=0)
    unary=freq[:,None]*prior if baseline else np.einsum('li,la->ia',u,shape,optimize=False)
    # Undirected counts in lower half. Matrix diagonal counted twice by stats().
    pairs=np.tril(p)
    idx=np.arange(len(freq))
    pairs[:,idx,idx]//=2
    assert 2*pairs.sum()==p.sum()
    weight=(0. if baseline else coef)/np.maximum(1,np.arange(L))
    matrix=np.einsum('lij,lab,l->ijab',pairs,pair,weight,optimize=False)
    return freq,np.rint(unary*SCALE).astype('<i8'),np.rint(matrix*SCALE).astype('<i8')


def check(weights,y):
    counts,unary,edge=weights
    mass=np.zeros(A,dtype=np.int64)
    val=0
    for i,u in enumerate(y):
        mass[u]+=counts[i]
        val+=int(unary[i,u])
        for j,v in enumerate(y[:i+1]):
            val+=int(edge[i,j,u,v])
    assert set(y)==set(range(A)) and max(collections.Counter(y).values())<=2
    return val-sum(round(SCALE*int(c)*math.log(int(c))) for c in mass)


def match(ws,tag,baseline=False,loops=16,it=45000,high=250.,low=.6,coef=1.):
    assert 3000<=len(ws)<=FIT
    symbols=''.join(sorted(set(''.join(ws))))
    n=len(symbols)
    assert 22<=n<=44
    u,p=stats(ws,symbols)
    model=weights(u,p,baseline,coef)
    freq,one,edge=model
    buf=struct.pack('<iiiIdd',n,loops,it,seed('restart',tag,baseline),high,low)
    buf+=freq.astype('<i4').tobytes()+one.tobytes()+edge[np.tril_indices(n)].tobytes()
    out=subprocess.run([EXE],input=buf,stdout=subprocess.PIPE,check=True).stdout.decode().splitlines()
    assert len(out)==loops
    solutions=[]
    for line in out:
        score,*y=map(int,line.split())
        assert len(y)==n and check(model,y)==score
        solutions.append((score,''.join(ALPHA[i] for i in y)))
    solutions.sort(key=lambda x:(-x[0],x[1]))
    best=solutions[0][1]
    mapping=dict(zip(symbols,best,strict=True))
    return mapping,solutions,hashlib.sha256(buf).hexdigest()


def content(w,key):
    return bag(''.join(key.get(c,'?') for c in w))


def success(plain,ct,key,gold):
    assert len(plain)==len(ct)==N
    known=set(map(bag,plain[:FIT]))
    unseen=collections.Counter()
    aligned=positions=total=0
    affected=collections.Counter()
    for w,c in zip(plain[FIT:],ct[FIT:],strict=True):
        goldbag=bag(w)
        good=goldbag==content(c,key)
        if goldbag not in known:
            unseen[good]+=1
        aligned+=int(good)
        total+=len(c)
        positions+=sum(key.get(t)==gold[t] for t in c)
        affected.update(c)
    return dict(signs=len(key),right=sum(gold[x]==v for x,v in key.items()),
                positions=positions,letters=total,acc=round(positions/total,8),exact=aligned,
                new=sum(unseen.values()),new_exact=unseen[True],acc_new=round(unseen[True]/sum(unseen.values()),8))


if __name__=='__main__':
    build_reference()

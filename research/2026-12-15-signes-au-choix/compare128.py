"""Condition on page frequencies and common-word contexts, without learning any word order."""
import math,sys,itertools,json,random,functools
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'resultats'
sys.path.insert(0,str(ROOT.parent/'2026-12-15-ordre-des-mots'))
from books127 import h,UDHR,prev,fp,rk,seed,np
from decimal import Decimal as D,localcontext

BUDGET=2*148*946*10*100
LEVEL=math.log(BUDGET)
KINDS=('bags','ordered','fair_bags','fair_ordered')
assert __debug__


def divergence(k,n,mu):
    if k<0 or k>n or mu<0 or mu>n:
        raise ValueError((k,n,mu))
    total=0.
    for a,b in ((k,mu),(n-k,n-mu)):
        if a>0:
            total+=a*math.log(a/b)
    return total


def base_table(n,x,m,y,mu):
    # Outcomes in the four cells, minimum of the two associated margins, means.
    return ((y,min(x,m),mu),(x-y,min(x,n-m),x-mu),
            (m-y,min(n-x,m),m-mu),(n-x-m+y,min(n-x,n-m),n-x-m+mu))


def score(n,x,m,y,mu):
    return max(divergence(j,l,f) for j,l,f in base_table(n,x,m,y,mu))


def precise(n,x,m,y,mu):
    def dev(j,l,f):
        return sum((D(v)*(D(v)/g).ln() for v,g in ((j,f),(l-j,D(l)-f)) if v),D(0))
    return max(dev(j,l,f) for j,l,f in base_table(n,x,m,y,mu))


def vectors(y,m,x,n,u):
    # Four KL bounds per column. A deterministic zero cell has weight zero.
    high=np.zeros_like(u)
    for j,d,f in ((y,np.minimum(x,m),u),(x-y,np.minimum(x,n-m),x-u),
           (m-y,np.minimum(n-x,m),m-u),(n-x-m+y,np.minimum(n-x,n-m),n-x-m+u)):
        val=np.zeros_like(f)
        for a,b in ((j,f),(d-j,d-f)):
            z=a>0
            assert (b[z]>0).all()
            val[z]+=a[z]*np.log(a[z]/b[z])
        high=np.maximum(high,val)
    return high


def tables(pages):
    alphabet=''.join(sorted(set(''.join(''.join(ws) for ws in pages))))
    v=len(alphabet)
    assert 1<v<=44 and all(c not in alphabet for c in '^$*')
    code={s:i for i,s in enumerate(alphabet)}
    length=['len='+str(i) for i in range(1,9)]+['len<='+str(i) for i in range(1,9)]
    features=length+['other='+s for s in alphabet]+['multiple','start','end']
    features+=['left='+s for s in alphabet]+['right='+s for s in alphabet]
    offset=16+v
    # For an occurrence of sign i, multiple is true if its own count is two
    # or more, or if it occurs once but the other candidate is also present.
    matrix=np.zeros((len(pages),v,len(features)),dtype=np.int64)
    also=np.zeros((len(pages),v,v),dtype=np.int64)
    masses=np.zeros((len(pages),v),dtype=np.int64)
    for pg,words in enumerate(pages):
        for w,c in Counter(words).items():
            a=[code[t] for t in w]
            j=len(a)
            assert j>0
            for s,b in Counter(a).items():
                masses[pg,s]+=c*b
                if j<=8:
                    matrix[pg,s,j-1]+=c*b
                    matrix[pg,s,7+j:16]+=c*b
                for t in set(a):
                    matrix[pg,s,16+t]+=c*b
                    if b==1:
                        also[pg,s,t]+=c
                if b>1:
                    matrix[pg,s,offset]+=c*b
            matrix[pg,a[0],offset+1]+=c
            matrix[pg,a[-1],offset+2]+=c
            for s,t in zip(a,a[1:]):
                matrix[pg,t,offset+3+s]+=c
                matrix[pg,s,offset+3+v+t]+=c
    assert (masses.sum(axis=0)>0).all()
    return alphabet,features,masses,matrix,also


def analyse(pages,tag,rigorous=False):
    abc,freq,mass,counts,also=tables(pages)
    n=len(abc)
    total=mass.sum(axis=0)
    extra=16+n
    sums=counts.sum(axis=0)
    both=also.sum(axis=0)
    report=[]
    for i,j in itertools.combinations(range(n),2):
        a=mass[:,i]
        b=mass[:,j]
        active=(a+b)>0
        prop=a[active]/(a+b)[active]
        cols=counts[active,i,:]+counts[active,j,:]
        cols[:,extra]+=also[active,i,j]+also[active,j,i]
        name=freq.copy()
        keep=np.ones(len(name),dtype=bool)
        keep[16+i]=keep[16+j]=False
        # The combined mark is the only observable left or right member of this pair.
        u=sums[i].copy()
        u[extra]+=both[i,j]
        for start in (extra+3,extra+3+n):
            cols[:,start+i]+=cols[:,start+j]
            u[start+i]+=u[start+j]
            keep[start+j]=False
            name[start+i]=name[start+i][:-1]+'*'
        f=int(total[i])
        g=int(total[j])
        m=cols.sum(axis=0)
        mu=np.einsum('i,ij->j',prop,cols,optimize=False)
        y=u
        stats=vectors(y,m,f,f+g,mu)
        stats[~keep]=-1
        moves=[]
        for start,stop in [(0,extra+1),(extra+1,len(freq))]:
            t=start+int(np.argmax(stats[start:stop]))
            result=float(stats[t])
            if rigorous:
                with localcontext() as ctx:
                    ctx.prec=54
                    dm=sum((D(int(hh))*D(int(mm))/D(int(tt)) for hh,mm,tt in
                                zip(a[active],cols[:,t],(a+b)[active],strict=True)),D(0))
                    sc=precise(f+g,f,int(m[t]),int(y[t]),dm)
                    assert abs(float(sc)-result)<1.e-6 and abs(sc-D(BUDGET).ln())>D('1e-7')
                    result=float(sc)
            moves.append((name[t],int(y[t]),int(m[t]-y[t]),round(float(mu[t]),8),round(result,8)))
        fair=divergence(f,f+g,(f+g)*.5)
        if rigorous:
            with localcontext() as ctx:
                ctx.prec=54
                q=sum((D(k)*(D(2*k)/D(f+g)).ln() for k in [f,g]),D(0))
                assert abs(float(q)-fair)<1.e-6 and abs(q-D(BUDGET).ln())>D('1e-7')
        bot,pos=moves
        item=dict(sample=tag,a=abc[i],b=abc[j],na=f,nb=g,shared_pages=int(np.sum((a>0)&(b>0))))
        for head,tup in zip(('bag','position'),moves,strict=True):
            item.update({head+'_'+c:v for c,v in zip(['test','a','b','mean_a','L'],tup,strict=True)})
        item['fair_L']=round(fair,8)
        r=bot[-1]>=LEVEL
        s=pos[-1]>=LEVEL
        t=fair>=LEVEL
        item.update(bags=int(r),ordered=int(r or s),fair_bags=int(r or t),fair_ordered=int(r or s or t))
        report.append(item)
    return {s:int(v) for s,v in zip(abc,total,strict=True)},report

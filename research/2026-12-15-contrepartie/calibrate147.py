"""Known-world checks. No observed letters are used as responses."""
from gate147 import gate,read,save,previous,Design,toy
import math
import numpy as np
from calibrate146 import center

N=1000
ALPHA=.01
NAMES='BCDE'
RATES=np.array([.007,.067,.023,.130])
def logistic(x):return 1/(1+np.exp(-x))
def logit(p):return math.log(p/(1-p))

def evaluate(d,w,flags):
    residual=d.residual(flags.astype(float))
    stat,parts,null=d.evaluate(w,residual)
    stat.pop('decision')
    stat['pass']=(stat['proba']<=ALPHA)&stat['stable']
    return stat

def decisions(every):
    hit=np.stack([row['pass'] for row in every])
    assert hit.shape==(5,N)
    select=hit[0] & (hit[1:].sum(0)==3)
    return np.where(select,1+np.argmin(hit[1:],axis=0),0)

def scenarios(d):
    # Reuse uniforms across related scenarios, with independent draws per site.
    rng=np.random.default_rng(1472026)
    z=center(d.x[None,:],d.page)/800
    offsets=(.30*rng.standard_normal((N,len(d.pages)))[:,d.page]
             +.35*rng.standard_normal((N,len(d.lines)))[:,d.line]+.45*z)
    draw=rng.random(offsets.shape)
    member=rng.random(offsets.shape)
    switch=math.log(9)*d.raw/2
    whole=math.log(4)*d.raw/2
    for key,a,b in [('fixed',0,0),('switch',1,0),('growing',1,1),('reverse',-1,-1)]:
        family=draw<logistic(logit(.10)+offsets+b*whole)
        A=family & (member<logistic(a*switch))
        yield key,-1,[A,family]
    other=rng.random(offsets.shape)
    for j in range(5):
        # j=0 means that A increases with no compensating change in B..E.
        p=RATES[j-1] if j else 0.
        rest=RATES.copy()
        if j:rest[j-1]=0.
        ceilings=np.r_[0.,rest.cumsum()]
        others=[(other>=lower)&(other<upper) for lower,upper in zip(ceilings,ceilings[1:])]
        family=(other>=ceilings[-1]) & (draw<logistic(logit((.10+p)/(1-rest.sum()))
                                                      +offsets+(switch if not j else 0)))
        if j:
            A=family & (member<logistic(math.log(.10/p)+switch))
            others[j-1]=family & ~A
        else:A=family
        assert (np.stack([A]+others).sum(axis=0)<=1).all()
        yield 'partner_'+'0BCDE'[j],j,[A]+[A|c for c in others]

def check():
    assert gate()
    save('tiny',toy())
    d=Design(previous('lines'),read('sites'))
    w=d.permute(1999,147001)
    quality=[]
    records=[]
    counts=[]
    hits={}
    for label,j,flags in scenarios(d):
        results=[]
        for name,y in zip(('A','AB','AC','AD','AE'),flags):
            stats=evaluate(d,w,y)
            results.append(stats)
            hits[label,name]=int(stats['pass'].sum())
            quality.append(dict(world=label,test=name,N=N,detected=hits[label,name],
                                fraction=f"{np.mean(y):.6f}",low=f"{np.mean(y[:,d.raw==-1]):.6f}",
                                high=f"{np.mean(y[:,d.raw==1]):.6f}"))
            for k in range(N):
                records.append(dict(world=label,test=name,id=k+1,score=f"{stats['score'][k]:.8f}",
                                    p=f"{stats['proba'][k]:.5f}",positive=int(stats['positive'][k]),
                                    remaining=f"{stats['minimum'][k]:.8f}",detected=int(stats['pass'][k])))
        if j>=0:
            chosen=decisions(results)
            counts.append(dict(world=label,abstain=int((chosen==0).sum()),
                               **{n:int((chosen==i).sum()) for i,n in enumerate(NAMES,1)},
                               correct=int(((chosen==j)&(j>0)).sum()),
                               false=int(((chosen!=j)&(chosen!=0)).sum())))
        else:
            A,AB=[r['pass'] for r in results]
            hits[label,'joint']=int((A&AB).sum())
            hits[label,'A_only']=int((A&~AB).sum())
    save('calibration',quality)
    save('simulation',records)
    save('choice',counts)
    joint=[dict(world=l,A=hits[l,'A'],AB=hits[l,'AB'],both=hits[l,'joint'],only_A=hits[l,'A_only'])
           for l in ['fixed','switch','growing','reverse']]
    save('joint',joint)
    good=(min(hits['switch','A'],hits['growing','AB'])>=.80*N and
          max(hits['fixed','A'],hits['fixed','AB'],hits['switch','AB'],
              hits['reverse','A'],hits['reverse','AB'])<=.02*N)
    choice=all((row['world']=='partner_0' or row['correct']>=.8*N) and row['false']<=.02*N
               for row in counts)
    save('gates',[dict(location=int(gate()),detection=int(good),choice=int(choice),
                       manuscript_exclusion=int(good),manuscript_choice=int(choice and good))])
    print(*joint,*counts,*read('gates'),sep='\n')
if __name__=='__main__':check()

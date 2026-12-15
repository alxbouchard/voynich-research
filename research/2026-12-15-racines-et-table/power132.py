"""Read IT denominators, ZL strata and the design only, no ch frequencies."""
from data132 import *
from itertools import combinations
def audit():
    ivals=np.array([0,1,0,1,1])
    g=np.array(list("aaabb"))
    y=np.array([.04,.25,.15,.08,.19])
    assert abs(coeff(ivals,g,0,None)[0]@y-.155)<1e-12
    g=np.array(list('aaaaa'))
    est=coeff(ivals,g,0,None)[0]@y
    assert abs(est-(np.mean(y[ivals>0])-np.mean(y[ivals==0])))<1e-12
    scores=[]
    for j in combinations(range(5),3):
        w=np.zeros(5)
        w[list(j)]=1
        scores.append(coeff(w,g,0,None)[0]@y)
    assert len(scores)==10 and abs(sum(scores))<1e-12
    assert np.sum(np.abs(scores)>=abs(est)-1e-10)==4
def run():
    ann=bins()
    dt=counts('IT',True)
    out=[]
    for feat in ('root_bulbous','leaf_lobed'):
        p=[row for row in base() if row['batch']=='extension' and ann[row['page']][1][feat] in (0,1)]
        n=np.array([dt[row['page']] for row in p])
        assert min(n)>0
        z=np.array([ann[row['page']][1][feat] for row in p])
        g=np.array([row['stratum'] for row in p])
        baseline=np.array([.18 if s=='1A' else .10 for s in g])
        rng=np.random.default_rng(seed('power-'+feat))
        # Same reference randomizations across synthetic pages.
        C=coeff(z,g,9999,rng)
        for eff in [0,.08,.047]:
            probs=baseline[:,None]-eff*(z[:,None]-.5)
            prob=rng.beta(80*probs,80*(1-probs),size=(len(n),1000))
            y=rng.binomial(n[:,None],prob)/n[:,None]
            stats=np.abs(C@y)
            ps=np.mean(stats>=stats[0,:]-1e-12,axis=0)
            detect=ps<=.025
            hits=int(np.sum(detect if not eff else detect&(C[0]@y<0)))
            out.append(dict(feature=feat,pages=len(n),min_matched=int(min(n)),exposed=int(sum(z)),
                            usable=int(np.count_nonzero(C[0])),delta=eff,experiments=1000,hits=hits,
                            pass_gate=hits<=50 if not eff else hits>=800 if eff==.08 else None))
    iv.write_csv(OUT/'power.csv',out)
    print(out)
if __name__=='__main__':
    audit()
    run()

"""Look for three shared internal fragments in a four-output run."""
from pages139 import *
import itertools


@lru_cache(None)
def fixed(w):
    if len(w)==1:return (w,w)
    k=next((i for i in range(1,len(w)) if w[i] in 'aeiy'),len(w)-1)
    return w[:k],w[k:]


@lru_cache(None)
def options(w,strict):
    if strict or len(w)==1:return (fixed(w),)
    return tuple((w[:i],w[i:]) for i in range(1,len(w)))


def craft(five,reverse=False):
    assert len(five)==5
    a=[fixed(s) for s in five]
    return tuple((p[0]+q[1] if reverse else q[0]+p[1]) for p,q in zip(a,a[1:]))


@lru_cache(200000)
def connect(x,y,a,reverse,strict):
    # A lower cut at x and one at y together identify the two pieces of upper a.
    rest=frozenset(options(a,strict))
    allowed=[]
    for j,p in enumerate(options(x,strict)):
        for k,q in enumerate(options(y,strict)):
            if ((q[0],p[1]) if reverse else (p[0],q[1])) in rest:
                allowed.append((j,k))
    return tuple(allowed)


def try4(v,u,reverse=False,strict=False):
    states={j:(p,) for j,p in enumerate(options(v[0],strict))}
    for i in range(3):
        if not states:return None
        opt=options(v[i+1],strict)
        states={k:states[j]+(opt[k],) for j,k in connect(v[i],v[i+1],u[i],reverse,strict)
                if j in states}
    return next(iter(states.values()),None)


def brute(v,u,reverse=False,strict=False):
    for choices in itertools.product(*(options(w,strict) for w in v)):
        if all(((q[0],p[1]) if reverse else (p[0],q[1])) in options(t,strict)
               for p,q,t in zip(choices,choices[1:],u)):
            return True
    return False


def audit():
    assert craft('kchedy kary okeey qokar shy'.split())==('kedy','okary','qokeey','shar')
    rng=random.Random(139)
    alphabet=['a','b','ab','ba','bab','bb','aae','aa','eka','ak','ed','ya','dy','abdy']
    for _ in range(5000):
        five=rng.choices(alphabet,k=5)
        for rev in [False,True]:
            v=craft(five,rev)
            assert try4(v,five[1:4],rev)
            if rng.random()<.5:v=rng.choices(alphabet,k=4)
            for strict in [False,True]:
                assert bool(try4(v,five[1:4],rev,strict))==brute(v,five[1:4],rev,strict)


@dataclass
class Pair:
    tr:str
    a:object
    b:object
    a3:list
    a5:list
    b4:list
    main:bool
    def metadata(self):
        return dict(tr=self.tr,g=self.a.group,fold=SPLIT[self.a.sheet],sheet=self.a.sheet,
                    upper=self.a.loc,lower=self.b.loc,main=int(self.main),n_upper=len(self.a3),n_lower=len(self.b4))


def locations(tr):
    allpairs=[]
    for seq in runs(tr):
        pos=0
        for j,b in enumerate(seq):
            if not j or b.role=='P':pos=0
            if pos:
                a=seq[j-1]
                a3=pieces(a,3)
                b4=pieces(b,4)
                a5=pieces(a,5)
                if a3 and b4:
                    allpairs.append(Pair(tr,a,b,a3,a5,b4,bool(pos%2 and a5)))
            pos+=1
    used=[l for p in allpairs if p.main for l in [p.a.loc,p.b.loc]]
    assert len(set(used))==len(used)
    return allpairs


def scan(panel,u,v,strict=False,record=None):
    # The two outside pieces are unconstrained. All six available inner ends must match.
    result=[]
    for rev in (False,True):
        targets=defaultdict(list)
        for i in panel.a3:
            targets[(u[i][0],u[i][-1])].append(i)
        hits=0
        for j in panel.b4:
            for i in targets[(v[j+rev][0],v[j+1-rev][-1])]:
                if (v[j+1+rev][0]!=u[i+1][0] or v[j+2-rev][-1]!=u[i+1][-1] or
                        v[j+2+rev][0]!=u[i+2][0] or v[j+3-rev][-1]!=u[i+2][-1]):
                    continue
                way=try4(v[j:j+4],u[i:i+3],rev,strict)
                if way:
                    hits+=1
                    if record is not None:
                        record.append(dict(**panel.metadata(),strict=int(strict),opposite=int(rev),
                                    upper_at=i+1,lower_at=j+1,source=' '.join(u[i:i+3]),target=' '.join(v[j:j+4]),
                                    split=' '.join(x+'|'+y for x,y in way)))
                    break
        result.append(hits)
    return tuple(result)


def shuffle(words,rng):
    pool=[w for w in words if w]
    rng.shuffle(pool)
    return [pool.pop() if w else None for w in words]


def experiment(tr,panels,seed,mix):
    rng=random.Random(seed)
    hits=Counter()
    injected=0
    for p in panels:
        if mix:
            u=shuffle(p.a.words,rng)
            v=shuffle(p.b.words,rng)
        else:
            u=p.a.words
            v=list(p.b.words)
        initial=scan(p,u,v)
        variants={'base':initial,'implanted':initial,'opposite':initial}
        if rng.random()<.1:
            i=rng.choice(p.a5)
            j=rng.choice(p.b4)
            injected+=1
            for rev,mode in enumerate(('implanted','opposite')):
                x=v.copy()
                x[j:j+4]=craft(u[i:i+5],bool(rev))
                assert try4(x[j:j+4],u[i+1:i+4],bool(rev))
                variants[mode]=scan(p,u,x)
                assert variants[mode][rev]>0
        for arm,(a,b) in variants.items():
            hits[arm,0]+=int(a>0)
            hits[arm,1]+=int(b>0)
    n=len(panels)
    for arm in variants:
        a,b=hits[arm,0],hits[arm,1]
        yield dict(tr=tr,seed=seed,mix=int(mix),arm=arm,n=n,injected=injected if arm!='base' else 0,
                   detected_sites=injected if arm!='base' else 0,positive=a,negative=b,
                   diff=(a-b)/n,detect=int((a-b)*25>=n))


def calibrate():
    audit()
    raw=[]
    log=[]
    for tr in ['IT','ZL']:
        panels=[p for p in locations(tr) if p.main]
        for mix in (True,False):
            series=[x for seed in range(139201,139301) for x in experiment(tr,panels,seed,mix)]
            for t in ('base','implanted','opposite'):
                d=[x for x in series if x['arm']==t]
                hits=sum(r['detect'] for r in d)
                changes=sum(r['injected'] for r in d)
                if t=='implanted':passed=int(hits>=90)
                elif mix:passed=int(hits<=5)
                else:passed=''
                s=[v['diff'] for v in d]
                assert len(s)==100
                log.append(dict(tr=tr,mix=int(mix),arm=t,n=len(panels),trials=len(d),marked=changes,
                                hits=hits,passed=passed,min_delta=min(s),median_delta=float(np.median(s)),max_delta=max(s)))
                print(tr,mix,t,hits,changes,flush=True)
            raw.extend(series)
    write(OUT/'raccords_controle.csv',raw)
    write(OUT/'raccords_etalon.csv',log)


def empirical():
    with (OUT/'raccords_etalon.csv').open() as fp: calib=list(csv.DictReader(fp))
    assert len(calib)==12 and all(r['passed']=='1' for r in calib if r['passed']!='')
    rows=[]
    matches=[]
    stats=[]
    for tr in ['IT','ZL']:
        for p in locations(tr):
            for strict in [False,True]:
                a,b=scan(p,p.a.words,p.b.words,strict,matches)
                rows.append(dict(**p.metadata(),strict=int(strict),hits=a,opposite=b))
        for main,g,fold,strict in itertools.product([1,0],['AB','A','B'],['all','fit','test'],[0,1]):
            d=[r for r in rows if r['tr']==tr and (r['main'] or not main) and r['g'] in g and
               r['strict']==strict and (fold=='all' or r['fold']==fold)]
            a,b=[sum(r[k]>0 for r in d) for k in ['hits','opposite']]
            stats.append(dict(tr=tr,group=g,fold=fold,selection='disjoint' if main else 'all',strict=strict,
                              n=len(d),windows=sum(r['n_lower'] for r in d),hits=sum(r['hits'] for r in d),
                              opposite=sum(r['opposite'] for r in d),pairs=a,oppairs=b,net=(a-b)/len(d),
                              detect=int((a-b)*25>=len(d))))
    write(OUT/'raccords_lignes.csv',rows)
    write(OUT/'raccords.csv',stats)
    fields=list(rows[0])[:-2]+['opposite','upper_at','lower_at','source','target','split']
    write(OUT/'raccords_details.csv',matches,header=fields)
    for r in stats:
        if r['group']=='AB' and r['fold']=='all' and not r['strict']:print(r)


if __name__=='__main__':
    if sys.argv[1]=='control':calibrate()
    elif sys.argv[1]=='read':empirical()
    else:raise ValueError('control or read')

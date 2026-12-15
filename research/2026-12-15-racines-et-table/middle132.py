"""Test of the common e/ee odds on 16 outputs with a unique generative assignment."""
from masked132 import *
import math,itertools
from functools import lru_cache
PAT=re.compile('(o|qo)(k|t)(ee?)(d?y)')
def paths():
    choices={tuple(m[j] or '' for j in [1,2,3,5]) for ws in pages('IT').values() for w in ws if (m:=slot.WORD_PATTERN.fullmatch(w))}
    vals=json.load((LG/'analysis/slot4_decomposition.json').open())
    ms=itertools.product(*[(k.replace('(empty)','') for k in vals['sub4'+u]) for u in 'abc'])
    mm=list(ms)
    assert len(mm)==60 and len(choices)==879
    supported=[]
    for a,b,c,d in sorted(choices):
        for x,y,z in mm:
            w=a+b+c+x+y+z+d
            if PAT.fullmatch(w):
                assert tuple(t or '' for t in slot.WORD_PATTERN.fullmatch(w).groups())==(a,b,c,x+y+z,d)
                supported.append(dict(word=w,start=a,join=b,tall=c,bench=x,run=y,extra=z,end=d))
    assert len(supported)==len(set(q['word'] for q in supported))==16
    iv.write_csv(OUT/'middle_paths.csv',supported)
def get(tr):
    if tr=='same':
        table={r['loc']:r for r in corpus('ZL')}
        rows=(q for q in corpus('IT') if (a:=table.get(q['loc'])) and (a['nf'],a['word'])==(q['nf'],q['word']))
    else:rows=corpus(tr)
    bins=defaultdict(Counter)
    for r in rows:
        if not (t:=PAT.fullmatch(r['word'] or '')): continue
        a,c,d,e=t.groups()
        bins[(r['loc'].split('.')[0],r['lang'],r['sheet'],a,c)][d,e]+=1
    for (page,lang,sheet,a,c),q in sorted(bins.items()):
        u,v,w,z=[q[k] for k in itertools.product(('e','ee'),('y','dy'))]
        yield dict(edition=tr,page=page,lang=lang,sheet=sheet,start=a,tall=c,e_y=u,e_dy=v,ee_y=w,ee_dy=z)
@lru_cache(None)
def base(n,k,d):
    lo=max(0,k+d-n)
    b=np.array([math.comb(k,i)*math.comb(n-k,d-i) for i in range(lo,min(k,d)+1)],float)
    return lo,b
def null(rows):
    offset=0
    vals=np.array([1.])
    for r in rows:
        a,b,c,d=[r[k] for k in ('e_y','e_dy','ee_y','ee_dy')]
        lo,raw=base(a+b+c+d,c+d,b+d)
        offset+=lo
        vals=np.convolve(vals,raw/np.sum(raw))
    assert np.isclose(vals.sum(),1.)
    return offset,vals/vals.sum()
def tilted(z,t):
    if t==1:return z
    v=np.log(z,where=z>0,out=np.full_like(z,-np.inf))+np.arange(len(z))*math.log(t)
    s=np.exp(v-np.max(v))
    return s/s.sum()
def pvals(y):
    return np.minimum(1,2*np.minimum(np.cumsum(y),np.cumsum(y[::-1])[::-1]))
def root(test):
    lo,hi=-18.,18.
    for _ in range(70):
        mid=(lo+hi)/2
        if test(math.exp(mid)):hi=mid
        else:lo=mid
    return round(math.exp((lo+hi)/2),7)
def details(q):
    a,b,c,d=[q[k] for k in ('e_y','e_dy','ee_y','ee_dy')]
    return a+b+c+d,(b+d)*(c+d)/(a+b+c+d),d
def signs(rows):
    save=defaultdict(float)
    for q in rows:
        n,exp,d=details(q)
        save[q['sheet']]+=d-exp
    return list(save.values())
def run(rows,calib):
    lo,v=null(rows)
    actual=sum(r['ee_dy'] for r in rows)
    j=actual-lo
    expect=sum(details(r)[1] for r in rows)
    x=np.arange(len(v))
    assert 0<=j<len(x) and abs(lo+x@v-expect)<1e-7
    info=sum(all(vals>0 for vals in (r['ee_y']+r['e_y'],r['ee_dy']+r['e_dy'],r['ee_y']+r['ee_dy'],r['e_y']+r['e_dy'])) for r in rows)
    ps=pvals(v)
    if calib:
        rng=np.random.default_rng(seed('middle-'+rows[0]['edition']))
        ret={}
        for eff in (1,4):
            draw=tilted(v,eff)
            hit=ps<=.01
            if eff>1:hit=hit&(x+lo>expect)
            ret['exact_'+str(eff)]=min(1.,float(hit@draw))
            ret['observed_'+str(eff)]=int(hit[rng.choice(len(x),size=1000,p=draw)].sum())
        ret['pass_gate']=ret['observed_1']<=30 and ret['observed_4']>=900
        return ret
    est=0 if j==0 else 'inf' if j==len(x)-1 else root(lambda t:x@tilted(v,t)>=j)
    low=0 if j==0 else root(lambda t:tilted(v,t)[j:].sum()>=.005)
    high='inf' if j==len(x)-1 else root(lambda t:tilted(v,t)[:j+1].sum()<=.005)
    values=signs(rows)
    delta=[sum(values)-q for q in values]
    return dict(groups=sum(details(q)[0] for q in rows),strata=len(rows),informative=info,
                e_y=sum(r['e_y'] for r in rows),e_dy=sum(r['e_dy'] for r in rows),
                ee_y=sum(r['ee_y'] for r in rows),ee_dy=actual,expected=round(expect,4),
                odds=est,low=low,high=high,p=float(ps[j]),sheets=len(values),
                omit_min=round(min(delta),6),omit_max=round(max(delta),6))
def main(cal):
    paths()
    assert np.allclose(base(4,2,2)[1],[1.,4.,1.])
    assert np.allclose(tilted(np.array([1.,4.,1.])/6,4),np.array([1.,16.,16.])/33)
    rows=[]
    strata=[]
    for tr in ['IT','ZL','same']:
        raw=list(get(tr))
        strata+=raw
        groups=dict(all=raw)
        if not cal:
            for k in 'AB':groups[k]=[q for q in raw if q['lang']==k]
            for a,c in itertools.product(('o','qo'),('k','t')):
                groups[a+c]=[r for r in raw if r['start']==a and r['tall']==c]
        for tag,data in groups.items():
            rows.append(dict(tr=tr,subset=tag,**run(data,cal)))
    if not cal:iv.write_csv(OUT/'middle_strata.csv',strata)
    iv.write_csv(OUT/('middle_power.csv' if cal else 'middle.csv'),rows)
    print([r for r in rows if r['subset']=='all'])
if __name__=='__main__':
    assert sys.argv[1:] in (['control'],['test'])
    main(sys.argv[1]=='control')

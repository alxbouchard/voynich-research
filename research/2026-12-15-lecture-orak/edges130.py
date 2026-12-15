"""Conditional comparisons for the proposed final K, without imputed characters."""
from collections import Counter,defaultdict
import hashlib,itertools,math,random,sys,unicodedata as ud
from panel130 import HERE,OUT,ATA,put
from lines130 import iter_lines
import re,json
sys.path.insert(0,str(HERE.parent/'2026-12-12-initiales-masquees/src'))
import corpus as iv

def alpha(token):
    return ''.join(c for c in ud.normalize('NFD',token.lower()) if c.isalpha())

def parse(tr):
    meta={}
    lines={}
    for i,row in enumerate(iv.read_pin(iv.IVT/iv.FNS[tr]).decode('latin1').splitlines(),1):
        p=iv.PAGE.match(row)
        if p:
            meta=dict(iv.META.findall(p[2]))
        m=iv.LINE.match(row)
        if not m or m[4]!='P0':
            continue
        face=m[1]
        if int(re.match('f([0-9]+)',face)[1]) in (33,67,68):
            continue
        key=face+'.'+m[2]
        fields,gaps=iv.split_fields(m[5],tr+'-char')
        assert key not in lines
        lines[key]=dict(key=key,face=face,block=meta['Q'],currier=meta.get('L','?'),
                        herb=meta.get('I')=='H',pos=m[2],words=fields,line=i)
    return lines

def data():
    it=parse('IT')
    zl=parse('ZL')
    arr=[]
    for k,v in it.items():
        if k not in zl:
            continue
        w=zl[k]['words']
        if len(w)!=len(v['words']):
            continue
        same=tuple(a if a and a==b else None for a,b in zip(w,v['words']))
        arr.append(dict(v,words=same))
    out={'IT':list(it.values()),'ZL':list(zl.values()),'both':arr,'medical':[],'history':[]}
    for r in iter_lines(ATA):
        words=tuple(alpha(t) for t in r.words)
        out[r.witness].append(dict(key=r.author+':'+r.face+':'+str(r.line),
                    face=r.author+':'+r.face,block=r.author+':'+str((int(r.face[:-1])-1)//10),
                    words=words,pos=str(r.line),flag=r.face_has_image))
    return out

def symbol(historical):
    return ('aeæə','k') if historical else ('a','m')

def admissible(s):
    return s and len(s)>=3

def ends(s,historical):
    penult,last=symbol(historical)
    return int(bool(admissible(s) and s[-2] in penult and s[-1]==last))

def cases(sample,historical,variant='main'):
    penult,last=symbol(historical)
    for line in sample:
        words=line['words']
        ref=words[-1]
        if not admissible(ref):
            continue
        def take(w):
            return bool(admissible(w) and abs(len(w)-len(ref))<=int(variant!='equal')
                        and (variant!='penult' or w[-2] in penult))
        if not take(ref):
            continue
        flags=[ends(w,historical) for w in words if take(w)]
        k,n=sum(flags),len(flags)
        if 0<k<n:
            yield (line['block'],line['key'],k,n,flags[-1])

def odds(items,t):
    return [k*t/(n-k+k*t) for _,_,k,n,_ in items]

def convolution(probs):
    out=[1.]
    for p in probs:
        nxt=[0.]*(len(out)+1)
        for j,z in enumerate(out):
            nxt[j]+=z*(1-p)
            nxt[j+1]+=z*p
        out=nxt
    assert abs(sum(out)-1)<1.e-10
    return out

def distributions(sample,t):
    return convolution(odds(sample,t))

def search(f):
    a,b=-40,40
    for _ in range(45):
        m=(a+b)/2
        if f(math.exp(m)):
            b=m
        else:
            a=m
    return round(math.exp((a+b)/2),6)

def stats(sample):
    chosen=sum(row[-1] for row in sample)
    p=odds(sample,1)
    unit=convolution(p)
    n=len(sample)
    mle=0 if not chosen else ('inf' if chosen==n else search(lambda t:sum(odds(sample,t))>=chosen))
    lo=0 if not chosen else search(lambda t:sum(distributions(sample,t)[chosen:])>=.005)
    hi='inf' if chosen==n else search(lambda t:sum(distributions(sample,t)[:chosen+1])<=.005)
    if n==0:
        mle='NA'
    blocks=sorted(set(q[0] for q in sample))
    delta=[sum(r[-1]-s for r,s in zip(sample,p) if r[0]!=b) for b in blocks]
    return dict(rows=n,observed=chosen,expected=round(sum(p),5),estimate=mle,lo99=lo,hi99=hi,
                p_upper=sum(unit[chosen:]),n_blocks=len(blocks),min_delta=round(min(delta,default=0),4),
                max_delta=round(max(delta,default=0),4))

def totals(sample,historical):
    final=[w['words'][-1] for w in sample if admissible(w['words'][-1])]
    body=[q for w in sample for q in w['words'][:-1] if admissible(q)]
    first=sum(ends(w,historical) for w in final)
    rest=sum(ends(w,historical) for w in body)
    return dict(lines=len(sample),sure=len(final),edge=first,share_all=round(first/len(sample),7),
            share_known=round(first/len(final),7),others=len(body),inside=rest,share_inside=round(rest/len(body),7))

def calibration(pool,seed):
    rng=random.Random(seed)
    horizon=distributions(pool,1)
    cutoff=next((i for i in range(len(horizon)) if sum(horizon[i:])<=.01),len(horizon))
    checks={}
    for t in (1,6):
        p=odds(pool,t)
        target=sum(convolution(p)[cutoff:])
        hits=sum(sum(rng.random()<q for q in p)>=cutoff for _ in range(1000))
        checks['exact_power_'+str(t)]=round(target,7)
        checks['hits_'+str(t)]=hits
    return dict(n=len(pool),cutoff=cutoff,**checks,ok=int(checks['hits_1']<=30 and checks['hits_6']>=900))

def test():
    # Direct counting under independent selections with integer weights.
    for t in (1,6):
        sample=[(None,None,1,2,0),(None,None,2,3,0),(None,None,1,5,1)]
        d=distributions(sample,t)
        x=Counter()
        for v in itertools.product(*(range(q[3]) for q in sample)):
            y=sum(q<z[2] for q,z in zip(v,sample))
            x[y]+=t**y
        assert max(abs(d[i]-x[i]/sum(x.values())) for i in range(4))<1e-12

def main():
    test()
    raw,detail,all_stats,checks=[],[],[],[]
    for i,(name,sample) in enumerate(data().items()):
        h=name in ('medical','history')
        subsets={'all':sample}
        if not h:
            subsets.update(A=[w for w in sample if w['currier']=='A'],
                           B=[w for w in sample if w['currier']=='B'],
                           herbal=[w for w in sample if w['herb']],
                           last_quire=[w for w in sample if w['block']==next(z['block'] for z in sample if z['face']=='f116r')])
        else:
            subsets.update(no_image_face=[w for w in sample if not w['flag']])
        for label,rows in subsets.items():
            raw.append(dict(source=name,subset=label,**totals(rows,h)))
        for variant in ('main','equal','penult'):
            obs=list(cases(sample,h,variant))
            all_stats.append(dict(source=name,variant=variant,**stats(obs)))
            if variant=='main':
                checks.append(dict(source=name,**calibration(obs,130718+i)))
            for b,loc,k,n,c in obs:
                detail.append(dict(source=name,variant=variant,block=b,line=loc,k=k,n=n,at_edge=c))
    put('endpoints.csv',raw)
    put('informative.csv',detail)
    put('conditional.csv',all_stats)
    put('power.csv',checks)
    print([(v['source'],v['lines'],v['edge'],v['share_all']) for v in raw if v['subset']=='all'])
    print([(q['source'],q['rows'],q['observed'],q['estimate'],q['lo99'],q['hi99']) for q in all_stats if q['variant']=='main'])
    print([(q['source'],q['hits_1'],q['hits_6']) for q in checks])

if __name__=='__main__':
    main()

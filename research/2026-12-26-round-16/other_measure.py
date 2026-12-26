"""Separate implementation for the post-result audit. No import from study modules."""
import re, csv, math, itertools, json, statistics as st
from pathlib import Path
from fractions import Fraction as Q
from collections import defaultdict
from functools import reduce

DIR=Path(__file__).resolve().parent
OUT=DIR/'results'
RAW=DIR.parents[1]/'voynich_20261028/data'
def read(p):
    with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))

def clock(s):
    h,m=map(int,s.split(':'));return (h*60+m)%720

def origin(h,c,turn):
    def cost(k):
        diff=[abs(h[(i+k)%len(h)]/turn-t/720) for i,t in enumerate(c)]
        return sum(min(d,1-d) for d in diff)
    k=min(range(len(c)),key=cost)
    z=h[k:]+h[:k]
    return k,[(b-a)%turn for a,b in zip(z,z[1:]+z[:1])]

def rank(v):
    nonnull=[n for n in v if n is not None]
    return [None if u is None else sum((u>x)-(u<x) for x in nonnull) for u in v]

def stand(v):
    # Twice-centred ranks, divided by their population RMS.
    u=[z for z in rank(v) if z is not None]
    s=math.sqrt(sum(z*z for z in u)/len(u)) if u else 0
    return [(z or 0)/(s or 1) for z in rank(v)]

def dot(a,b):return sum(x*y for x,y in zip(a,b))
def corr(x,y):return dot(x,y)/(math.sqrt(dot(x,x)*dot(y,y)) or 1)
def audit(raw):
    records=[]
    xall=[];yall=[]
    for k,(x,y) in raw.items():
        a,b=stand(x),stand(y)
        xall+=a;yall+=b
        records.append((k,[dot(a,b[-j:]+b[:-j]) for j in range(len(x))]))
    return corr(xall,yall),records

def sign_tail(records):
    pos=sum(r[0]>1e-10 for k,r in records)
    f=[1]
    for k,r in records:
        t=sum(v>1e-10 for v in r)
        f=[(len(r)-t)*a+t*b for a,b in zip(f+[0],[0]+f)]
    return dict(positive=pos,cases=sum(f[pos:]),total=sum(f),tail=sum(f[pos:])/sum(f))

def shared(records):
    # Break points where nearest-integer shifts change, measured in turns.
    summaries=[]
    for sheets in ('f71 f72','f73'):
        subset=[w for k,w in records if k[:3] in sheets.split()]
        br=sorted({Q(0),Q(1)}|{Q(2*j+1,2*len(w)) for w in subset for j in range(len(w))})
        vals=[]
        for lo,hi in zip(br,br[1:]):
            mid=(lo+hi)/2
            s=sum(w[int(mid*len(w)+Q(1,2))%len(w)] for w in subset)
            vals.append((s,hi-lo))
        summaries.append(vals)
    z=sum(r[0] for k,r in records)
    mass=sum(w*v for (x,w),(y,v) in itertools.product(*summaries) if x+y>=z-1e-10)
    return dict(parts=[len(k) for k in summaries],tail=str(mass),p=float(mass))

def inventory():
    aligned={r['locus']:r for r in read(DIR.parent/'2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv')}
    known=read(DIR.parent/'2026-12-15-deux-couronnes/resultats/coverage.csv')
    base={t:(RAW/(t+s+'-n.txt')).read_text().splitlines() for t,s in [('ZL','3b'),('IT','2a')]}
    source=read(OUT/'space_measures.csv')
    bad={r['ring'] for r in read(OUT/'space_checks.csv') if int(r['delta'])}
    cby={r['locus']:r for r in source}
    fixed={r['ring']:r for r in read(OUT/'space_rings.csv')}
    allrings={}
    for item in read(DIR/'heads.csv'):
        k=item['ring']
        if '?' in item['points_2000_turn']:
            assert fixed[k]['status']=='missing_head'
            continue
        slots=[r for r in known if r['panel']+'-'+r['block']==k]
        coords=[int(c) for c in item['points_2000_turn'].split()]
        clocks=[clock(r['clock']) for r in slots]
        origin_id,widths=origin(coords,clocks,2000)
        assert int(fixed[k]['offset'])==origin_id and sum(widths)==2000
        vals=defaultdict(list)
        pts=[cby[s['locus']] for s in slots]
        for j,(s,w) in enumerate(zip(slots,widths)):
            loc=s['locus']; a=aligned[loc]
            assert abs(w*.18-float(pts[j]['width_deg']))<1.e-10
            vals['width'].append(w)
            vals['time'].append(clock(s['clock']))
            strict=True;lengths=[]
            for t in base:
                line=base[t][int(a[t+'_line'])-1]
                assert line.startswith('<'+loc+',')
                literal=re.sub('<.*?>','',line).strip()
                assert literal==re.sub('<.*?>','',a[t]).strip()
                strict=strict and bool(re.fullmatch('[a-z]+',literal))
                literal=re.sub(r':[^\]]*\]','',literal)
                lengths.append(None if re.search('[?0-9]',literal) else sum('a'<=c<='z' for c in literal))
            if None in lengths:lengths=[None,None]
            for t,v in zip(base,lengths):
                assert (int(pts[j][t]) if pts[j][t] else None)==v
                vals[t].append(v)
            vals['strict'].append(strict)
            vals['safe'].append(k not in bad and pts[j]['uncertain']==pts[(j+1)%len(slots)]['uncertain']=='0')
            gc=a['GC']
            vals['GC'].append(sum(c.isalnum() for c in gc) if re.fullmatch(r'[a-zA-Z0-9.,]+',gc) else None)
        allrings[k]=vals
    assert sum(len(r['width']) for r in allrings.values())==len(source)
    return allrings

def project(v):
    n=len(v)
    a=stand(v)
    for fn in [math.sin,math.cos]:
        f=[fn(2*math.pi*j/n) for j in range(n)]
        beta=dot(f,a)/dot(f,f)
        a=[z-beta*t for z,t in zip(a,f)]
    return a

def subsets(raw,t):
    ans={}
    for variant in ('strict','safe'):
        sub={};n=0
        for k,v in raw.items():
            pairs=[(x,y) for x,y,z in zip(v['width'],v[t],v[variant]) if z and y]
            if len(pairs)>=2:
                sub[k]=list(zip(*pairs));n+=len(pairs)
        ans[variant]=dict(n=n,score=audit(sub)[0])
    ax=[];ay=[];dx=[];dy=[]
    small=[];large=[];fold=[]
    for k,v in raw.items():
        x,y=v['width'],v[t]
        ax+=project(x);ay+=project(y)
        pairs=sorted((a,b) for a,b in zip(x,y) if b)
        counts=len(pairs)//2
        while counts>0 and (pairs[counts-1][0]==pairs[counts][0] or pairs[-counts-1][0]==pairs[-counts][0]):
            counts-=1
        if counts:
            small+=[b for a,b in pairs[:counts]]
            large+=[b for a,b in pairs[-counts:]]
        vals=[b for a,b in pairs]
        fold+=list(zip([k.split('-')[0]]*len(vals),stand([a for a,b in pairs]),[q-st.mean(vals) for q in vals]))
        a,b=stand(x),stand(y)
        for i in range(1,len(x)):
            if y[i] and y[i-1]:
                dx.append(a[i]-a[i-1]);dy.append(b[i]-b[i-1])
    bs={};res=[]
    for panel in sorted({u[0] for u in fold}):
        tr=[(x,y) for p,x,y in fold if p!=panel]
        b=sum(x*y for x,y in tr)/sum(x*x for x,y in tr)
        bs[panel]=b
        res.extend([(y*y,(y-b*x)**2) for p,x,y in fold if panel==p])
    base,test=map(st.mean,zip(*res))
    ans.update(no_first_wave=corr(ax,ay),first_differences=corr(dx,dy),n_each=len(large),
               mean_narrow=st.mean(small),mean_wide=st.mean(large),given_target_mean=dict(
               rmse_constant=math.sqrt(base),rmse_linear=math.sqrt(test),fraction_mse_removed=1-test/base,slopes=bs))
    return ans

def old(raw,t):
    out={}
    for j in (0,1,2):
        sub={}
        if j:
            previous=json.loads((DIR.parent/f'2026-12-11-zodiaque-anneaux/lecteur_{j}.json').read_text())
        for p,z,b in [('f71r','belier_clair',3),('f71v','taureau_clair',1),('f72r1','taureau_sombre',3)]:
            for i,l in enumerate(['exterieur','interieur']):
                k=p+'-'+str(b+i)
                v=raw[k]
                if j:
                    q=sorted(clock(m['heure']) for m in previous[z][l])
                    assert len(q)==len(v[t])
                    _,x=origin(q,v['time'],720)
                else:x=v['width']
                sub[k]=(x,v[t])
        r,rec=audit(sub)
        observed=sum(a[0] for _,a in rec)
        total=math.prod(len(a) for _,a in rec)
        meets=sum(sum(y)>=observed-1.e-10 for y in itertools.product(*(v for _,v in rec)))
        out['new' if j==0 else 'archived_'+str(j)]=dict(score=r,at_least=meets,total=total,tail=meets/total)
    return out

if __name__=='__main__':
    x=inventory()
    report={}
    official=json.loads((OUT/'space.json').read_text())
    for j,t in enumerate(['ZL','IT','GC']):
        n=sum(sum(v is not None for v in a[t]) for a in x.values())
        c,s=audit({k:(a['width'],a[t]) for k,a in x.items()})
        entry=dict(n=n,score=c,signs=sign_tail(s),joint_rotation=shared(s))
        if t!='GC':
            assert abs(c-official['score'][j])<1e-8
            entry.update(subsets(x,t));entry['earlier']=old(x,t)
        report[t]=entry
    report['length_differences']=sum(a!=b for item in x.values() for a,b in zip(item['ZL'],item['IT']))
    (OUT/'space_audit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['ZL'])
    print('IT',report['IT']['earlier'],'GC',report['GC'])

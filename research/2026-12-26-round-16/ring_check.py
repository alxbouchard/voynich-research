"""Geometric qualification. No covariance is computed here."""
from inputs import HERE, OUT, rows, table, sha, reg
from ring_view import CENTERS, RADIUS
from ring_sim import RINGS, COUNTS, simulate
from collections import Counter
import re, math, json, numpy as np

ORDER=HERE.parent/'2026-12-15-deux-couronnes/resultats/coverage.csv'
LETTERS=HERE.parent/'2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv'

def angle(h):
    hours,minute=map(int,h.split(':'))
    return (30*hours+.5*minute)%360

def length(raw):
    w=re.sub('<[^>]*>','',raw)
    w=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',w)
    if '?' in w or re.search(r'\d',w):return None
    if re.search(r"[^a-z{}',. ]",w):raise ValueError(raw)
    return len(re.findall('[a-z]',w)) or None


def layout():
    slots=rows(ORDER)
    heads={r['ring']:r for r in rows(HERE/'heads.csv')}
    m=reg()[1]
    work=[];log=[];checks=[]
    for tag,n in COUNTS.items():
        p,b=tag.split('-')
        given=[r for r in slots if r['panel']==p and r['block']==b]
        assert [int(r['rank']) for r in given]==list(range(1,n+1))
        data=heads[tag]['points_2000_turn'].split()
        assert len(data)==n
        summary=dict(ring=tag,slots=n,offset='',best_norm='',next_norm='',status='missing_head')
        log.append(summary)
        if '?' in data:continue
        deg=np.array(list(map(int,data)))*.18
        assert (np.diff(deg)>0).all() and deg[0]>=0 and deg[-1]<360
        truth=np.array([angle(r['clock']) for r in given])
        costs=sorted((sum(abs((np.roll(deg,-i)-truth+180)%360-180))/360,i) for i in range(n))
        c,k=costs[0]
        summary.update(offset=k,best_norm=round(c,6),next_norm=round(costs[1][0],6),status='bad_order')
        if c>.35 or costs[1][0]-c<.20:continue
        summary['status']='keep'
        j=[idx for idx,(blk,z) in enumerate(RINGS[p]) if blk==int(b)][0]
        _,cx,cy=CENTERS[p]
        for i,r in enumerate(given):
            head=(i+k)%n
            record=dict(ring=tag,panel=p,bifolium='L1' if p.startswith('f73') else 'K1',
                        rank=i+1,locus=r['locus'],clock=r['clock'],head_2000=data[head],
                        uncertain=int(data[head] in heads[tag]['uncertain_points'].split()),
                        ref_radius=RADIUS[p][j],width_deg=round((deg[(head+1)%n]-deg[head])%360,4))
            work.append(record)
            box=m.get(r['locus']+'.w1')
            if box is not None:
                l,t,u,d=box['ink']
                a=math.degrees(math.atan2((l+u)/2-cx,cy-(t+d)/2))%360
                got=int(np.searchsorted(deg,a,side='right')-1)%n
                delta=(got-head+n//2)%n-n//2
                checks.append(dict(ring=tag,locus=r['locus'],bearing=round(a,5),trust=box['trust'],
                    head_deg=round(deg[head],4),width_deg=record['width_deg'],delta=delta))
    h=Counter(x['delta'] for x in checks)
    v=len(checks)
    res={'all':v,'position':h[0],'plus_one':h[1],'minus_one':h[-1],
         'pass_map':v>=45 and h[0]>=.8*v and max(h[1],h[-1])<=.15*v}
    table(OUT/'space_rings.csv',log);table(OUT/'space_checks.csv',checks)
    return work,res


def check():
    inventory,res=layout()
    res.update(source_sha256={f.name:sha(f) for f in (ORDER,LETTERS,HERE/'heads.csv')})
    words={r['locus']:r for r in rows(LETTERS)}
    keep={}
    for rec in inventory:
        x=words[rec['locus']]
        ok=all(length(x[k]) is not None for k in ('ZL','IT'))
        rec['complete']=int(ok)
        keep.setdefault(rec['ring'],[]).append(ok)
    table(OUT/'space_slots.csv',inventory)
    res.update(rings=len(keep),slots=len(inventory),complete=sum(sum(a) for a in keep.values()),
               panels=len({v['panel'] for v in inventory}),sheets=len({v['bifolium'] for v in inventory}))
    pilot=json.loads((OUT/'space_calibration.json').read_text())
    res.update(pass_coverage=res['complete']>=120 and len(keep)>=12 and res['panels']>=6 and res['sheets']==2)
    res['gate']=bool(pilot['gate'] and res['pass_map'] and res['pass_coverage'] and simulate(keep,actual=True)['gate'])
    (OUT/'space_gate.json').write_text(json.dumps(res,indent=2)+'\n')
    return res


if __name__=='__main__':print(check())

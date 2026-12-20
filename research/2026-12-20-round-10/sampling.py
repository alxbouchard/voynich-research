"""Candidate selection and per-pair measurements. Held-out outcomes require a passing gate."""
from collections import Counter,defaultdict
import math
from geometry import frame, upper, tallies, combine, extra_checks, state
from sites import Page

def on_face(p):
    """Match the nearest available interior position on this face without using collision scores."""
    pos=[]
    assigned=set()
    for w in sorted(p.targets):
        reason=p.reason(w)
        pos.append(('resume',w,w,reason))
        if reason:
            continue
        x,y,h,_,_=p.base[w]
        q=p.c.words[w]
        ranked=[]
        for k in p.ordinary:
            if k in assigned or not p.choices(k):
                continue
            xx,yy,hh,_,_=p.base[k]
            if abs(yy-y)>750 or not .76<=hh/h<=1.32:
                continue
            u=p.c.words[k]
            length=abs(int(u['letters'])-int(q['letters']))
            cost=abs(yy-y)/300+abs(xx-x)/750+abs(hh-h)/8+length/5
            ranked.append((cost,k))
        if ranked:
            k=min(ranked)[1]
            assigned.add(k)
            pos.append(('interior',k,w,''))
    return pos

def score(p,kind,w,target,reason):
    loc=p.targets[target]
    row=dict(sheet=p.sheet,panel=p.panel,oid=p.oid,hand=loc['hand'],currier=loc['currier'],
             key=loc['repere'],prior=loc['prior'],role=kind,wid=w,
             trust=p.c.words[w]['trust'] if w in p.c.words else '',reason=reason)
    if reason:
        row.update(status='excluded')
        return row,[]
    x,y,h,sl,e=p.base[w]
    d=p.choices(w)
    assert 1<=len(d)<=3
    f=frame(p,w)
    stats=[]
    for j,donor in enumerate(d,1):
        mask=upper(p,donor,h)
        record=tallies(mask,f)
        record.update(extra_checks(mask,f,h))
        u,v,H,_,_=p.base[donor]
        info=dict(wid=w,role=kind,order=j,donor=donor,form=p.c.letters[donor][0]['eva'],
               trust=p.c.words[donor]['trust'],x=u,y=v,body=H,
               height=int(v-p.ink(donor,True)[:,1].min()),**record)
        info.update(status=state(info))
        stats.append(info)
    row.update(x=x,y=y,body=h,error=e,slope=sl,donors=len(stats),
        free_count=sum(t['status']=='free' for t in stats),
        status=combine(stats),strict=int(all(t['sweep_strict']==0 for t in stats)),
        wide=int(all(t['wide']==0 for t in stats)),
        raw_head=int(all(t['raw_head']==0 and t['raw_n']>=100 for t in stats)),
        nominal=int(all(t['nominal']==0 for t in stats)))
    return row,stats

def evaluate(c):
    rows=[]
    trials=[]
    for pg in sorted(c.groups):
        p=Page(c,pg)
        for spec in on_face(p):
            r,s=score(p,*spec)
            rows.append(r)
            trials.extend(s)
    return rows,trials

def comparison(rows):
    pairs=defaultdict(dict)
    for r in rows:
        pairs[r['key']][r['role']]=r
    by_sheet=defaultdict(list)
    for k,g in pairs.items():
        if 'interior' not in g:
            continue
        r=g['resume']
        b=g['interior']
        by_sheet[r['sheet']].append(int(r['status']=='contact')-int(b['status']=='contact'))
    delta={s:sum(z)/len(z) for s,z in by_sheet.items()}
    up=sum(v>0 for v in delta.values())
    down=sum(v<0 for v in delta.values())
    n=up+down
    p=sum(math.comb(n,j) for j in range(up,n+1))/2**n
    avg=sum(delta.values())/max(1,len(delta))
    return dict(pairs=sum(map(len,by_sheet.values())),sheets=len(by_sheet),positive=up,negative=down,
            zero=len(delta)-n,mean=round(avg,7),p=round(p,9),
            direction_screen=n>=7 and p<=.01 and avg>=.20,
            delta={s:round(t,7) for s,t in sorted(delta.items())})

def summarize(rows):
    out={}
    for role in ['resume','interior']:
        rr=[r for r in rows if r['role']==role]
        ok=[r for r in rr if r['status']!='excluded']
        out[role]=dict(total=len(rr),retained=len(ok),panels=len({r['panel'] for r in ok}),
            sheets=len({r['sheet'] for r in ok}),status=dict(Counter(r['status'] for r in rr)),
            reasons=dict(Counter(r['reason'] for r in rr if r['reason'])),
            by_donors=dict(Counter(str(r['donors']) for r in ok)),
            stable_free=sum(r['status']=='free' and r['wide']==1 and r['strict']==1 for r in ok),
            no_removal_cap=sum(r['raw_head'] for r in ok),
            free_at_nominal=sum(r['nominal'] for r in ok),
            any_free=sum(r['free_count']>0 for r in ok))
    out['contact_pairs']=comparison(rows)
    return out

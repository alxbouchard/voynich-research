"""R16 B. Site yield only. This module does not access the identities or heights of signs."""
from collections import defaultdict, Counter
from itertools import product
from inputs import rows,table,OUT,HERE
from geometry import dump
from illustrations import physical_controls

def decide():
    sequence=rows(OUT/'order.csv');votes=rows(HERE/'ratings.csv')
    if len(votes)!=len(sequence) or any(v['card']!=r['card'] or v['rating'] not in ['D','V','L','?','T'] for r,v in zip(sequence,votes)):
        raise ValueError('missing or duplicate rating')
    marks={r['uid']:(int(r['card']),v['rating']) for r,v in zip(sequence,votes)}
    if len(marks)!=len(sequence):raise ValueError('duplicate code')
    lab=[]
    for c in physical_controls():
        n,code=marks[c['uid']]
        lab.append(dict(card=n,uid=c['uid'],item=c['item'],ref=c['label'],rating=code,correct=int(c['label']==code)))
    table(OUT/'drawing_checks.csv',lab)
    controls={}
    for truth in ('D','V'):
        sub=[d for d in lab if d['ref']==truth]; controls[truth]=[sum(d['correct'] for d in sub),len(sub)]
    groups=defaultdict(list); categories=Counter(); cuts=Counter()
    for r in rows(OUT/'eligibility.csv'):
        if r['status']!='card':continue
        n,code=marks[r['uid']];r['card']=n;r['cat']=code;categories[code]+=1
        if code=='D':cuts[r['section']]+=1
        groups[(r['locus'],r['item'])].append(r)
    pairs=[];nearby=[];any_pair=0; possible=set()
    for (locus,image),group in groups.items():
        d=[v for v in group if v['cat']=='D']; v=[v for v in group if v['cat']=='V']
        if not d: continue
        possible.add(locus)
        cand=[]
        for a,b in product(d,v):
            dx=float(b['x'])-float(a['x']);width=float(a['x1'])-float(a['x0'])
            cand.append((abs(dx),a['uid'],b['uid'],dx/width,a,b))
        row=group[0]
        record=dict(locus=locus,item=image,sheet=row['sheet'],hand=row['hand'],nD=len(d),nV=len(v),decision='no_V')
        if cand:
            any_pair+=1
            _,_,_,rel,a,b=min(cand)
            record['decision']='too_far'
            if abs(rel)<=.5:
                record['decision']='matched'
                pairs.append(dict(locus=locus,item=image,sheet=row['sheet'],hand=row['hand'],D=a['card'],V=b['card'],
                                  dx_fraction=round(rel,6),direction='D_left' if rel>0 else 'D_right'))
        nearby.append(record)
    if nearby:table(OUT/'drawing_near.csv',nearby)
    if pairs:table(OUT/'drawing_pairs.csv',pairs)
    qc=all(n>=20 and hits/n>=.90 for hits,n in controls.values())
    sheets=len({p['sheet'] for p in pairs})
    sides=Counter(p['direction'] for p in pairs)
    enough=len(pairs)>=20 and sheets>=10 and min(sides['D_left'],sides['D_right'])>=6
    rep=dict(controls=controls,control_pass=qc,categories=dict(categories),D_per_section=dict(cuts),
             lines_with_D=len(possible),lines_with_D_and_V=any_pair,pairs=len(pairs),sheets=sheets,
             sides=dict(sides),adequate=enough,go_to_calibration=qc and enough)
    dump('drawings.json',rep)
    print(rep)
if __name__=='__main__':decide()

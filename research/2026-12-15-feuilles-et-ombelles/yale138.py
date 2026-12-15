"""Fixed arms and pre-vote choice of one page per numbered leaf."""
import gzip
import json
import os
from pathlib import Path
import sys
from collections import defaultdict, Counter
from cartes138 import BASE, OUT, check, get, write, digest
from eprouver138 import score

ARMS=('ambre','or','ciel','marine')


def ordered(pages,arm):
    return sorted(pages,key=lambda s:digest(f'cards138/{arm}/{s}'))


def register(src,place):
    ref=BASE.parent/'2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz'
    with gzip.open(ref) as f:
        _,reg=json.load(f)
    boxes=defaultdict(list)
    for entry in reg.values():
        boxes[entry['image']].append(entry['ink'])
    sources={r['page']:r for r in get(BASE.parent/'2026-12-15-encre-seule/inventory.csv')}
    allrows=get(BASE.parent/'2026-12-15-racines-et-table/resultats/pages.csv')
    place.mkdir(parents=True,exist_ok=True)
    candidates=defaultdict(list)
    for r in allrows:
        candidates[r['folio']].append(r['page'])
    pages={min(v,key=lambda s:digest('folio138/'+s)) for v in candidates.values()}
    assert len(pages)==len(candidates)==62
    register=[]
    for r in allrows:
        p=r['page']
        meta=sources[p]
        assert meta['oid']==r['oid']
        raw=src/(r['oid']+'.jpg')
        check(raw,meta['sha256'])
        with (place/(p+'.txt')).open('w') as out:
            print(raw,file=out)
            for v in boxes[p]:
                print(*v,file=out)
        register.append(dict(**meta,**{k:r[k] for k in ['folio','sheet','stratum']},
                             boxes=len(boxes[p]),choice=int(p in pages),draw=digest('folio138/'+p)))
    write(OUT/'yale.csv',register)
    ids=[r['page'] for r in allrows]
    assert len(ids)==len(set(ids))==120
    for a in ARMS:
        (place/a).mkdir(exist_ok=True)
        with (place/(a+'.txt')).open('w') as out:
            for p in ordered(ids,a):
                print(place/(p+'.txt'),file=out)
    print('boxes',sum(len(boxes[p]) for p in ids), 'missing',[p for p in ids if not boxes[p]])


def combine():
    rows=get(OUT/'yale.csv')
    ids={r['page']:r for r in rows}
    answers=json.loads((BASE/'votes.json').read_text())
    for i,a in enumerate(ARMS):
        valid='DS?X' if i<2 else 'UN?X'
        parts=answers[a]
        assert len(parts)==10 and all(len(v)==12 and set(v)<=set(valid) for v in parts)
        for j,(p,v) in enumerate(zip(ordered(ids,a),''.join(parts),strict=True)):
            ids[p][a]=v
            ids[p][a+'_at']=f'{1+j//12:02d}-{1+j%12:02d}'
    qc=[]
    for target,u,v,ok in [('leaf',*ARMS[:2],'DS'),('tip',*ARMS[2:],'UN')]:
        ct=Counter()
        for r in rows:
            r[target]=r[u] if r[u]==r[v] and r[u] in ok else '-'
            ct[r[u],r[v]]+=1
        for a in ok+'?X':
            for b in ok+'?X':
                qc.append(dict(target=target,A=a,B=b,n=ct[a,b]))
    write(OUT/'yale_vote.csv',qc)
    write(OUT/'yale_lectures.csv',rows)
    margins=[]
    stats=[]
    removals=[]
    for name,subset in [('primary','1'),('unused','0'),('all','01')]:
        selected=[r for r in rows if r['choice'] in subset]
        for l,t in [('leaf','tip')]+[(x,y) for x in ARMS[:2] for y in ARMS[2:]]:
            pairs=[r for r in selected if r[l] in 'DS' and r[t] in 'UN']
            def test(group):
                return score([(r['stratum'],r[l]=='D',r[t]=='U') for r in group])
            s=test(pairs)
            stats.append(dict(scope=name,leaf=l,tip=t,**s))
            if l!='leaf':
                continue
            print(name,s)
            for st in sorted({r['stratum'] for r in selected}):
                fields=[r for r in selected if r['stratum']==st]
                ct=Counter((r[l],r[t]) for r in fields)
                margins.append(dict(scope=name,stratum=st,n=len(fields),
                                    **{x+y:ct[x,y] for x in 'DS-' for y in 'UN-'}))
            if name=='primary':
                for h in sorted({r['sheet'] for r in selected}):
                    removals.append(dict(omit=h,**test([r for r in pairs if r['sheet']!=h])))
    write(OUT/'yale_strates.csv',margins)
    write(OUT/'yale_contrastes.csv',stats)
    write(OUT/'yale_retraits.csv',removals)
    stable=all(r['effect']!='' and r['effect']>0 for r in removals)
    print('stable',stable,'decision',bool(stats[0]['passed'] and stable))


if __name__=='__main__':
    controls=get(OUT/'contrastes.csv')
    assert [r['passed'] for r in controls if r['leaf']=='leaf']==['1','1']
    if sys.argv[1]=='cards':
        register(Path(os.environ['YALE']),Path(os.environ['ARB']))
    elif sys.argv[1]=='read':
        combine()
    else:
        raise ValueError('cards or read')

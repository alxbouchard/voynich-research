"""Post-score photographic checks. Angular QA of the existing ZL map plus nine human-readable arcs."""
from collections import Counter
from math import atan2, degrees, hypot
from hashlib import sha256
from pathlib import Path
import argparse
import gzip
import json

from corpus import HERE, RESULT, csv_rows, save_csv, save_json
from check159 import inputs, cycle, valid, source

MAP = HERE.parent/'2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz'
DIGEST = '9db9364fcbf166c7720b25fcb2d1f9fde1e8709529d7fe3dbb989f1a3d61e5ab'


def select_arc(pts, cx, cy):
    """An inspection guide only. Prefer a legible, continuous sequence near the top."""
    options = []
    for i in range(len(pts)):
        for n in (4,3,2):
            chunk = pts[i:i+n]
            if len(chunk)!=n or chunk[-1]['slot']-chunk[0]['slot']!=n-1:
                continue
            x,y,u,v = zip(*(p['box'] for p in chunk))
            x0,y0 = max(0,min(x)-60),max(0,min(y)-65)
            width,height = max(u)-x0+60,max(v)-y0+65
            ranks = [p['slot'] for p in chunk]
            approx = sum((p['y']-cy)/hypot(p['x']-cx,p['y']-cy) for p in chunk)/n
            tiny = sum(min(p['box'][2]-p['box'][0],p['box'][3]-p['box'][1])<18 for p in chunk)
            merit = approx+.38*(4-n)+tiny+max(width-970,height-710,0)/500
            options.append((merit,i,n,dict(start=ranks[0],stop=ranks[-1],
                eva='.'.join(p['eva'] for p in chunk),x=x0,y=y0,w=width,h=height)))
    return min(options)[-1]


def inventory(out):
    evidence = {r['page']:r for r in csv_rows(out/'scans.csv')}
    assert sha256(MAP.read_bytes()).hexdigest()==DIGEST
    m,w = json.loads(gzip.decompress(MAP.read_bytes()))
    for name,scan in evidence.items():
        if name not in m:
            continue
        assert scan['sha256']==m[name]['sha256'] and scan['url']==m[name]['url']
    rs = next(inputs())[1]
    mapped,points,stats = [],[],Counter()
    omitted = []
    for locus,(sheet,_,_,_,xs) in rs.items():
        fs = [x for x in xs if x!='|']
        pts = []
        for i,x in enumerate(fs,1):
            r = w.get(f'{locus}.w{i}')
            stats['slots'] += 1
            if r is None:
                continue
            stats['registered'] += 1
            stats[r['trust']] += 1
            if x!=r['eva'] or not valid(x):
                stats['excluded'] += 1
                continue
            stats['retained'] += 1
            x0,y0,x1,y1 = r['ink']
            pts.append(dict(slot=i,eva=x,frame=r['image'],trust=r['trust'],
                            box=r['ink'],x=(x0+x1)/2,y=(y0+y1)/2))
        if not pts:
            omitted.append(locus)
            continue
        assert len({p['frame'] for p in pts})==1
        photo = evidence[pts[0]['frame']]
        cx,cy = [(min(p[ax] for p in pts)+max(p[ax] for p in pts))/2 for ax in ['x','y']]
        angles = [degrees(atan2(p['y']-cy,p['x']-cx)) for p in pts]
        increments = [(b-a+180)%360-180 for a,b in cycle(angles)]
        wind = sum(increments)/360
        assert abs(wind-round(wind))<1e-7
        for (a,b),delta in zip(cycle(pts),increments,strict=True):
            points.append(dict(locus=locus,id=photo['id'],slot=a['slot'],field=a['eva'],
                trust=a['trust'],x=a['x'],y=a['y'],next_slot=b['slot'],step_deg=round(delta,4)))
        mapped.append(dict(locus=locus,sheet=sheet,id=photo['id'],fields=len(fs),usable=len(pts),
                           cx=cx,cy=cy,turns=round(wind),backsteps=sum(x<0 for x in increments),
                           min_deg=round(min(increments),3),max_deg=round(max(increments),3),
                           **select_arc(pts,cx,cy)))
    no_map = csv_rows(HERE/'releves/neuf.csv')
    assert {r['locus'] for r in no_map}==set(omitted) and len(no_map)==len(omitted)
    for ed in ('ZL','IT'):
        data = source(ed,False)
        for row in no_map:
            a,b = map(int,row['groupes_'+('ZL3b' if ed=='ZL' else 'IT2a')].split('-'))
            key = 'eva_ZL3b_virgules_jointes' if ed=='ZL' else 'eva_IT2a'
            text = [x for x in data[row['locus']][4] if x!='|']
            assert '.'.join(text[a-1:b])==row[key]
    save_csv(out/'arcs.csv',mapped)
    save_csv(out/'angular_steps.csv',points)
    stats.update(dict(mapped=len(mapped),unmapped=len(omitted),one_turn=sum(r['turns']==1 for r in mapped),
                      backsteps=sum(r['backsteps'] for r in mapped)))
    save_json(out/'geometry.json',dict(summary=dict(stats),unmapped=omitted))
    return stats


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=RESULT)
    print(inventory(parser.parse_args().out))

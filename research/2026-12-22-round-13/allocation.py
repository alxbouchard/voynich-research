"""Allocate pairs in three specific printed books without looking at text features."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import argparse
import random
from validate import read_scores, check, save

HERE=Path(__file__).resolve().parent
# The plate series in Step ends at 155. The ornament at the end is not a plate.
BOOKS={'Reed':(45676,192),'Curtis':(17198,324),'Step':(59035,155)}
BLOCKS=(1,2,2,4,4,3,2)
REPEAT={2,7,12}

def inventory(folder):
    prose=read_scores(folder/'prose.csv')
    images={z['key']:z for z in read_scores(folder/'images.csv')}
    check(len(images)==len(prose)==len(set(z['key'] for z in prose)),'unique plates')
    for x in prose:
        y=images[x['key']]
        for k in ('position','words','volume','literal_blue'):
            x[k]=int(x[k])
        for k in ('blue','red','colour_ok'):
            x[k]=int(y[k])
        reason=x['reason']
        if not reason and x['words']<32:reason='under_32_tokens'
        if not reason and not x['colour_ok']:reason='insufficient_chroma'
        x['exclusion']=reason
    return prose

def order(a,b):
    return (abs(a['position']-b['position']), abs(a['words']-b['words']),
            a['position'],b['position'],a['key'],b['key'])

def match(pages):
    pages=sorted(pages,key=lambda p:(p['position'],p['key']))
    edges=[(order(a,b),a,b) for a,b in combinations(pages,2)
           if a['volume']==b['volume'] and a['red']==b['red'] and a['blue']!=b['blue']]
    used=set()
    chosen=[]
    for _,a,b in sorted(edges,key=lambda item:item[0]):
        if a['key'] in used or b['key'] in used:continue
        used.update([a['key'],b['key']])
        chosen.append((a,b))
    return sorted(chosen,key=lambda pair:(sum(x['position'] for x in pair),
                  *(x['position'] for x in pair),*(x['key'] for x in pair)))

def assign(book,selected):
    n=len(selected)
    if book=='Curtis':
        return [(x['volume'],i+1,1.) for i,(x,y) in enumerate(selected)]
    if n<21:
        q,r=divmod(n,min(7,n))
        groups=[g for g in range(1,min(7,n)+1) for _ in range(q+(g<=r))]
        return [(b,i+1,1.) for i,b in enumerate(groups)]
    plan=[]
    unit=0
    for block,count in enumerate(BLOCKS,1):
        for _ in range(count):
            unit+=1
            k=2 if unit in REPEAT else 1
            plan.extend([(block,unit,1/k)]*k)
    check([Counter(p[0] for p in plan)[i] for i in range(1,8)]==[1,3,2,5,5,3,2],'block sizes')
    return plan

def allocate(out):
    data=inventory(out)
    coverage=[]; rows=[]; decisions={}
    codes={r['key']:r['context'] for r in read_scores(HERE/'controls/mention_context.csv')}
    check(set(codes)=={r['key'] for r in data if r['literal_blue']},'coding coverage')
    for book,(pg,total) in BOOKS.items():
        series=[x for x in data if x['book']==book]
        check(max(x['position'] for x in series)==total,'scale')
        valid=[x for x in series if not x['exclusion']]
        # Deliver only identifiers, physical attributes and lengths to matching.
        pairs=match([{k:x[k] for k in ('key','position','volume','red','blue','words')}
                     for x in valid])
        actual=pairs[:21]
        groups=assign(book,actual)
        rng=random.Random(131500000+pg)
        for i,(a,b) in enumerate(pairs):
            used=i<21
            block,unit,w=groups[i] if used else ('','','')
            first,second=(b,a) if used and rng.getrandbits(1) else (a,b)
            for item in (a,b):
                check(item['key'] not in decisions,'plate reuse')
                decisions[item['key']]='selected' if used else 'past_first_21'
            rows.append(dict(book=book,rank=i+1,selected=int(used),volume=a['volume'],
                        block=block,unit=unit,weight=w,red=a['red'],gap=b['position']-a['position'],
                        word_gap=abs(a['words']-b['words']),first=first['key'],second=second['key'],
                        truth=1 if first['blue'] else -1))
        lit=[p for p in valid if p['literal_blue']]
        flower=[p for p in lit if codes[p['key']]=='flower']
        coverage.append(dict(book=book,screened=len(series),eligible=len(valid),
                         blue=sum(p['blue'] for p in valid),mentions=len(lit),
                         mentions_over=sum(p['blue'] for p in lit),flower=len(flower),
                         flower_over=sum(p['blue'] for p in flower),matched=len(pairs),
                         retained=len(actual),units=len(set(t[1] for t in groups)),
                         blocks=len(set(t[0] for t in groups))))
    records=[dict(key=x['key'],status=x['exclusion'] or decisions.get(x['key'],'no_match'),
                  literal=int(x['literal_blue']>0),context=codes.get(x['key'],''),
                  above_blue=x['blue'],above_red=x['red']) for x in data]
    return rows,coverage,records

def main(out):
    rows,coverage,records=allocate(out)
    save(out/'matching.csv',rows)
    save(out/'coverage.csv',coverage)
    save(out/'eligibility.csv',records)
    for c in coverage:print(c)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    main(p.parse_args().out)

"""Apply the previously frozen reader to printed controls only. Offline."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
import random
from allocation import BOOKS,allocate,inventory
from botanical import sha
from reader import Row,measure,passed
from validate import check,save,read_scores,METRICS

def shuffle(page,widths,rng):
    out=list(page)
    for base in range(0,len(page),8):
        stop=min(len(page),base+8)
        groups=defaultdict(list)
        for j in range(base+1,stop-1):
            groups[widths[j]].append(j)
        for slots in groups.values():
            for i in range(len(slots)-1,0,-1):
                x,y=slots[i],slots[rng.randrange(i+1)]
                out[x],out[y]=out[y],out[x]
        check(page[base]==out[base] and page[stop-1]==out[stop-1],'edges')
        check(Counter(zip(page[base:stop],widths[base:stop]))==
              Counter(zip(out[base:stop],widths[base:stop])),'word lengths')
    return tuple(out)

def make(book,matched,labels,words):
    # The arbitrary IDs never enter the layout features. The only operation
    # involving their value is equality. The supplier retains the surface labels.
    table={}
    rows=[]
    explicit=[]
    pg,total=BOOKS[book]
    rng=random.Random(131500000+pg)
    for i,m in enumerate(matched):
        a,b=(labels[m[k]] for k in ('first','second'))
        order=(a['position'],a['key'])>(b['position'],b['key'])
        check(order==bool(rng.getrandbits(1)),'presentation')
        check(a['blue']!=b['blue'] and a['red']==b['red'] and
              a['book']==b['book']==book and a['volume']==b['volume'],'match')
        pair=[words[t['key']] for t in (a,b)]
        for t,z in zip((a,b),pair):
            check(len(z)==t['words'] and sha(' '.join(z).encode('utf8'))==t['token_sha256'],'text')
        opaque=tuple(tuple(table.setdefault(token,len(table)) for token in page) for page in pair)
        widths=tuple(tuple(map(len,page)) for page in pair)
        rows.append(Row(m['block'],m['unit'],m['weight'],m['truth'],opaque,
                        (a['position'],b['position']),widths))
        if all(t['blue']==int(bool(t['literal_blue'])) for t in (a,b)):
            explicit.append(i)
    altered=[[tuple(shuffle(q,w,rng) for q,w in zip(r.pages,r.widths))
              for r in rows] for _ in range(16)]
    return rows,altered,explicit,total

def rounded(d):
    return {k:round(v,12) if isinstance(v,float) else v for k,v in d.items()}

def main(out,private):
    data=inventory(out)
    labels={x['key']:x for x in data}
    words=json.loads((private/'words.json').read_text())
    chosen,_,_=allocate(out)
    check([{k:str(v) for k,v in r.items()} for r in chosen]==read_scores(out/'matching.csv'),
          'allocation mismatch')
    t=json.loads((out/'threshold.json').read_text())['strict_threshold']
    results=[]; choices=[]; refits=[]
    for book in BOOKS:
        matched=[x for x in chosen if x['book']==book and x['selected']]
        rows,alt,explicit,total=make(book,matched,labels,words)
        for tag,ids in (('main',list(range(len(rows)))),('literal',explicit)):
            pick=[rows[i] for i in ids]
            groups=sorted({x.block for x in pick})
            changes=[[a[i] for i in ids] for a in alt]
            identifier=dict(book=book,sample=tag)
            base=dict(**identifier,rows=len(pick),blocks=len(groups),
                      units=len({x.unit for x in pick}),weight=sum(x.weight for x in pick))
            if len(groups)<2:
                results.append(dict(**base,**{k:'' for k in METRICS},meets_rule='NA'))
                continue
            q,credits=measure(pick,changes,total)
            results.append(rounded(dict(**base,**q,meets_rule=int(passed(q,t)))))
            print(book,tag,len(pick),len(groups),{k:round(q[k],4) for k in ('C','U','L','B','S','G')},flush=True)
            for item in credits:
                x=matched[ids[item.pop('index')]]
                choices.append(rounded(dict(**identifier,rank=x['rank'],first=x['first'],second=x['second'],
                        truth=x['truth'],**item)))
            if len(groups)>2:
                for omit in groups:
                    score,output=measure(pick,changes,total,omit)
                    refits.append(rounded(dict(**identifier,omit=omit,rows=len(output),**score)))
    save(out/'printed_summary.csv',results)
    save(out/'printed_choices.csv',choices)
    save(out/'printed_refits.csv',refits)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--private',type=Path,required=True)
    a=p.parse_args()
    main(a.out,a.private)

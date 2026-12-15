"""Apply the pre-specified constraints to alternative transcriptions of MS 408."""
from common122 import *
from limits122 import Limits,maximum
from forward122 import knapp_zl
sys.path.insert(0,str(HERE.parent/'2026-12-14-ordre-des-signes'))
from data120 import load


def align(lines,other):
    right={l.loc:l for l in other}
    for l in lines:
        r=right.get(l.loc)
        if r is None or r.group!=l.group:
            yield l,(),None,None
            continue
        mid=()
        if len(r.words)==len(l.words) and l.breaks==r.breaks:
            mid=tuple(w for w,v in zip(l.words[1:-1],r.words[1:-1]) if w and w==v)
        yield l,mid,l.words[0] if l.words[0]==r.words[0] else None,l.words[-1] if l.words[-1]==r.words[-1] else None


def strata():
    for tr in ('ZL-char','IT-char','ZL','IT','GC','CD','ZI-char','ZI'):
        if tr.startswith('ZI'):
            lines,_=load(tr.replace('ZI','ZL'))
            obs=list(align(lines,load(tr.replace('ZI','IT'))[0]))
        else:
            lines,_=load(tr)
            obs=[(l,tuple(l.interiors()),l.words[0],l.words[-1]) for l in lines]
        for field,levels in [('group','AB'),('hand','12345')]:
            for level in levels:
                sel=[a for a in obs if getattr(a[0],field)==level]
                groups=[w for l,m,x,y in sel for w in m]
                if field=='hand' and len(groups)<1000:
                    continue
                first=[(l.loc,x) for l,m,x,y in sel if x]
                last=[(l.loc,y) for l,m,x,y in sel if y]
                yield tr,field,level,len(sel),groups,first,last
    p=knapp_zl()
    rows=[(f'{page}@{i+1}',r) for page,rs in p.items() for i,r in enumerate(rs)]
    yield 'round15','all','all',len(rows),[w for j,r in rows for w in r[1:-1]],[(j,r[0]) for j,r in rows],[(j,r[-1]) for j,r in rows]


def comparison():
    assert all(s['amount_pass'] for s in json.loads((OUT/'gate.json').read_bytes()).values())
    rows=[]
    names=[]
    ends=[]
    for tr,field,level,n,groups,first,last in strata():
        for way in ('right','left'):
            ws=groups if way=='right' else [w[::-1] for w in groups]
            facts=dict(transcription=tr,stratum=field,level=level,direction=way)
            data=Limits(ws)
            options=data.exact()
            val,keys=maximum(options)
            stamp=hashlib.sha256('\n'.join(ws).encode()).hexdigest()
            limit=data.bound(len(ws)//100)
            assert limit['upper']>=val
            obs=last if way=='right' else first
            counter=Counter(w[-1 if way=='right' else 0] for loc,w in obs)
            x,score=counter.most_common(1)[0]
            ends.append(dict(**facts,lines=n,readable=len(obs),top=x,count=score,
                            exceptions=len(obs)-score,share=round(100*score/len(obs),6),
                            counts=' '.join(f'{k}/{v}' for k,v in sorted(counter.items()))))
            rows.append(dict(**facts,words=len(ws),types=len(set(ws)),symbols=data.size,
                        different=len(data.alpha),sets=len(options),exact=val,exact_pct=round(100*val/data.size,6),
                        candidates=' '.join(keys),**limit,upper_pct=round(100*limit['upper']/data.size,6),
                        sha256=stamp))
            for m,(qty,edges) in sorted(options.items()):
                names.append(dict(**facts,markers=m,quantity=qty,edges=' '.join(b+c for b,c in edges)))
            if field!='hand' and way=='right':
                print(tr,level,len(ws),data.size,score,len(obs),keys,rows[-1]['exact_pct'],rows[-1]['upper_pct'],limit['witness'],flush=True)
    write('bounds.csv',rows)
    write('edges.csv',names)
    write('endings.csv',ends)


if __name__=='__main__':
    comparison()

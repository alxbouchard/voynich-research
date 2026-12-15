"""Cross-tabulate the diagnostic. Verify typed certificates against the sources."""
from support142 import *
from motifs142 import *
from bords142 import edges
from statistics import mean,median
import re,json


def audit():
    rows=read(OUT/'paragraphes.csv')
    sol=read(OUT/'solutions.csv')
    assert len(set((r['edition'],r['paragraph'],r['model'],r['unit_or_R'],r['direction'],r['bar']) for r in sol))==len(sol)
    index={(m['edition'],str(m['paragraph'])):(m,s,j) for m,s,j in load()}
    for c in sol:
        m,s,j=index[c['edition'],c['paragraph']]
        grp=words_list(s)
        seq=grp if c['model'].startswith('pair') else stream(j)
        forward=c['direction']=='+'
        seq=seq if forward else seq[::-1]
        q=tuple(c['code'+str(n)] for n in NEED)
        occ=[]
        for item in c['positions'].split():
            a,b,t=map(int,re.split(r'[-/]',item))
            j=NEED.index(t)
            start,end=(a-1,b) if forward else (len(seq)-b,len(seq)-a+1)
            occ.append((start,end,j,q[j]))
        verify(seq,c['unit_or_R'],(q,sorted(occ)),
               'pair' if c['model'].startswith('pair') else c['model'],c['bar'],c['model']=='pair_free')
    print('validated',len(sol),'certificates')
    for c in read(OUT/'bords.csv'):
        m,s,j=index[c['edition'],c['paragraph']]
        seq=words_list(j)
        if c['direction']=='-':seq=[w[::-1] if w else None for w in seq[::-1]]
        data=''.join(w or '|' for w in seq)
        e=edges(seq)
        seen=Counter()
        fields=c['certificate'].split()
        assert len(fields)==8 and sum('·' in f for f in fields)==int(c['min_crossings'])
        last=0
        for pos,v in zip(c['offsets'].split(),fields,strict=True):
            a,b=map(int,pos.split('-'))
            assert last<a<=b<=len(data)
            assert v==''.join(('·' if i in e and i>a-1 else '')+data[i] for i in range(a-1,b))
            last=b
            seen[v.replace('·','')]+=1
        w=c['tail'];x=c['stroke']
        assert seen==Counter({w:5,x+w:1,x+x+w:2})


def summary():
    records=read(OUT/'bords_permutations.csv')
    for ed in ('IT','ZL'):
        for mode in ('free','first','last','both','first2_last'):
            seq=[r for r in records if r['edition']==ed and r['method']==mode]
            assert len(seq)==499
            [real]={int(v['real']) for v in seq}
            ys=sorted(int(v['found']) for v in seq)
            yield dict(edition=ed,mode=mode,known=seq[0]['fields'],movable=seq[0]['movable'],
                       changed=round(mean(int(v['changed']) for v in seq),1),observed=real,draws=len(ys),
                       average=round(mean(ys),4),low=ys[12],median=median(ys),high=ys[486],
                       at_least=sum(t>=real for t in ys))


def detail():
    borders=read(OUT/'bords.csv')
    pairs=defaultdict(set)
    for entry in borders:
        if entry['min_crossings']==entry['maximal_min_crossings']=='0':
            pairs[entry['edition']].add((entry['paragraph'],entry['direction'],entry['tail'],entry['stroke']))
    common=pairs['IT']&pairs['ZL']
    for m,strict,joined in load():
        for para,sign,tail,bar in sorted(common):
            if para!=str(m['paragraph']):continue
            data=Counter(q for q in words_list(joined) if q)
            matches=Counter()
            whole=Counter()
            for w,n in data.items():
                y=w if sign=='+' else w[::-1]
                if tail in y:
                    matches[w]=n
                    if y in [tail,bar+tail,bar*2+tail]:whole[w]=n
            yield dict(**m,sign=sign,tail=tail,bar=bar,contains=sum(matches.values()),
                       groups=' '.join(f'{w}={matches[w]}' for w in sorted(matches)),
                       whole=sum(whole.values()))


if __name__=='__main__':
    audit()
    write('bords_resume',summary())
    write('cas_interieurs',detail())

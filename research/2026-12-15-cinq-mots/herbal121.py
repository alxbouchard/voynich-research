"""Conditional input reconstructions, not the unidentified 2016 input file."""
from solve121 import *


def pages():
    first=h.original()
    g=[]
    for i,(n,ls) in first.items():
        for j,w in enumerate(ls,1):
            g.append((f'f1r.{i}:{j}',w.rstrip(',')))
    assert g[31]==('f1r.4:1','[O82*]OM')
    assert g[71][0]=='f1r.10:1'
    for x in ('','O82*','2','O','8','*'):
        page=[(p,w.replace('[O82*]',x)) for p,w in g]
        assert all(re.fullmatch('[A-Z0-9*]+',w) for p,w in page)
        if x=='':
            main=page
            assert sum(len(s) for p,s in page[:72])==241
        if x=='2':
            alt=page
        yield 'G-'+x.replace('*','star')+'OM',page
    data=h.source('CD2a-n.txt').read_text('latin1').splitlines()
    for name in ('f1r','f1v','f2r','f26r'):
        page=[]
        for line in data:
            m=re.match(r'^<('+name+r'\.\d+),.P[0t]>\s+(.+)',line)
            if not m:
                continue
            s=m[2].strip().replace('<%>','').replace('<$>','').replace('<->','.').replace('?','*')
            for j,w in enumerate(re.split('[.,]',s),1):
                if w:
                    page.append((f'{m[1]}:{j}',w))
        assert len(page)>=72 and all(re.fullmatch('[A-Z0-9*]+',s) for p,s in page[:72])
        if name=='f1r':
            assert alt[:72]==page[:72]
        yield 'CD-'+name,page


def oldkeys():
    tabs=defaultdict(dict)
    for x in h.read(h.OUT/'03-ligne/keys.csv'):
        if x['witness']=='Moment' and x['forms']=='27':
            tabs[int(x['solution'])][x['code']]=x['value']
    assert len(tabs)==4 and all(len(k)==14 for k in tabs.values())
    return tabs


def main():
    results=[]
    positions=[]
    entries=[]
    main_solutions=[]
    after=[]
    detail=[]
    for name,page in pages():
        groups=[s for p,s in page[:72]]
        for rank,(p,s) in enumerate(page[:72],1):
            entries.append(dict(test=name,rank=rank,locus=p,group=s))
        for mode in ('literal','clean','holes'):
            tag={'test':name,'star':mode}
            pairs=matches(groups,HINTS,mode)
            for pair in pairs:
                check(groups,HINTS,pair,mode)
            facts,pos,keys=stats(groups,HINTS,pairs,mode)
            if name=='G-OM':
                for loc,key in pairs:
                    main_solutions.append(dict(**tag,bags='/'.join(loc),mapping=fmt(key)))
                for i,val in predict([x[1] for x in page[72:]],HINTS,keys):
                    loc,s=page[71+i]
                    after.append(dict(**tag,rank=72+i,locus=loc,group=s,sorted_letters=val))
            loose=next(solve(groups,HINTS,mode,False),None)
            if loose:
                check(groups,HINTS,loose,mode,False)
            prev=[j for j,tab in oldkeys().items() if next(solve(groups,HINTS,mode,True,tab),None)]
            for j,ranks in enumerate(pos):
                positions.append(dict(**tag,index=j+1,hint=HINTS[j],n=len(ranks),
                            ranks=' '.join(map(str,ranks)),loci=' '.join(page[i-1][0] for i in ranks),
                            groups=' '.join(groups[i-1] for i in ranks)))
            results.append(dict(**tag,symbols=sum(map(len,groups)),alphabet=len(set(''.join(groups))),
                                stars=''.join(groups).count('*'),**facts,
                                homophones=int(bool(loose)),example='/'.join(loose[0]) if loose else '',
                                loose_key=fmt(loose[1]) if loose else '',extends_2018=' '.join(map(str,prev))))
            print(name,mode,results[-1]['symbols'],facts['placements'],facts['keys'],
                  facts['forced_positions'],facts['forced_values'],int(bool(loose)),prev,flush=True)
    h.write(OUT/'inputs.csv',entries)
    h.write(OUT/'fits.csv',results)
    h.write(OUT/'sites.csv',positions)
    h.dump(OUT/'assignments.json',main_solutions)
    h.dump(OUT/'new.json',after)


if __name__=='__main__':
    main()

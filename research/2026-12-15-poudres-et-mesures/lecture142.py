"""Record all unit spellings, not only the longest or the best-looking one."""
from motifs142 import *
from support142 import *
import statistics


def record(ident,m,sign,w,x,hit,N):
    am,occ=hit
    positions=sorted((a+1,b,j) if sign=='+' else (N-b+1,N-a,j) for a,b,j,q in occ)
    return dict(**ident,model=m,direction=sign,unit_or_R=w,bar=x,
                code5=am[0],code2=am[1],code1=am[2],
                positions=' '.join(f'{a}-{b}/{NEED[j]}' for a,b,j in positions))


def classify(meta,strict,joined):
    seq=words_list(strict)
    s=stream(joined)
    n=len(seq)
    unknown,mx,d=deficit(seq)
    row=dict(**meta,fields=n,invalid=unknown,characters=len(s)-s.count('|'),barriers=s.count('|'),
             single_max=mx,single_free=mx+unknown,merged_deficit=d,
             merged_exact=int(d==0),merged_free=int(d<=unknown))
    cert=[]
    for sign in ('+','-'):
        w=seq if sign=='+' else seq[::-1]
        for free in (False,True):
            if free and not unknown:continue
            form='pair_free' if free else 'pair_exact'
            for u,match in spaced(w,free):
                verify(w,u,match,'pair',free=free)
                cert.append(record(meta,form,sign,u,'',match,n))
        y=s if sign=='+' else s[::-1]
        for m in ('U','R'):
            for u,x,hit in continuous(y,m):
                verify(y,u,hit,m,x)
                cert.append(record(meta,m,sign,u,x,hit,len(y)))
    for form in ('pair_exact','pair_free'):
        row[form]=int(any(r['model']==form for r in cert))
    row['pair_free']=max(row['pair_exact'],row['pair_free'])
    for m in ('U','R'):
        lengths=Counter(len(r['unit_or_R']) for r in cert if r['model']==m)
        maximum=max(lengths,default=0)
        assert not maximum or sorted(lengths)==list(range(1 if m=='U' else 2,maximum+1))
        row[m+'_max']=maximum
        row[m+'_possible']=sum(lengths.values())
    return row,cert


def inspect():
    data=[]
    allcert=[]
    for args in load():
        row,cert=classify(*args)
        data.append(row);allcert.extend(cert)
    assert len(data)==522
    write('paragraphes',data)
    write('solutions',allcert)
    index=defaultdict(set)
    for c in allcert:
        index[(c['edition'],c['paragraph'],c['model'])].add(
            (c['direction'],c['unit_or_R'],c['bar']))
    common=[]
    for i in range(1,262):
        row=dict(paragraph=i)
        for m in ('U','R'):
            same=index['IT',i,m]&index['ZL',i,m]
            row[m+'_max']=max((len(w) for sign,w,x in same),default=0)
            row[m+'_all']=' '.join(sign+w+('/'+x if x else '') for sign,w,x in sorted(same))
        common.append(row)
    write('commun',common)
    for ed in ('IT','ZL'):
        v=[t for t in data if t['edition']==ed]
        for col in ['invalid','barriers','single_max','single_free','merged_exact','merged_free',
                    'pair_exact','pair_free','U_max','R_max']:
            print(ed,col,sorted(Counter(r[col] for r in v).items()) if col not in ('invalid','barriers')
                  else (sum(r[col] for r in v),sum(r[col]==0 for r in v)))
    for m in ('U','R'):print('both',m,sorted(Counter(x[m+'_max'] for x in common).items()))


def shuffled(lines,rng):
    for raw in lines:
        ws=[w for w in raw if w]
        rng.shuffle(ws)
        it=iter(ws)
        yield tuple(next(it) if v else None for v in raw)


def null_counts(book,rng,shuffle):
    count=Counter()
    for meta,strict,joined in book:
        seq=words_list(shuffled(strict,rng) if shuffle else strict)
        s=stream(shuffled(joined,rng) if shuffle else joined)
        if max(Counter(q for q in seq if q).values(),default=0)>=8:
            count['pair_exact']+=int(any(next(spaced(v),None) is not None for v in (seq,seq[::-1])))
        for m,levels in [('U',(1,2,3)),('R',(2,3,4))]:
            best=0
            for y in (s,s[::-1]):
                for u,x,cert in continuous(y,m,cap=levels[-1],one=True):best=max(best,len(u))
                if best>=levels[-1]:break
            for t in levels:count[m+str(t)]+=int(best>=t)
    return {k:count[k] for k in ('pair_exact','U1','U2','U3','R2','R3','R4')}


def permute():
    raw=list(load())
    table=read(OUT/'paragraphes.csv')
    values=[]
    summaries=[]
    for ed in ('IT','ZL'):
        book=[p for p in raw if p[0]['edition']==ed]
        data=[p for p in table if p['edition']==ed]
        rng=random.Random(142177 if ed=='IT' else 142188)
        real=null_counts(book,rng,False)
        assert real['pair_exact']==sum(int(r['pair_exact']) for r in data)
        for m,levels in [('U',(1,2,3)),('R',(2,3,4))]:
            for t in levels:assert real[m+str(t)]==sum(int(r[m+'_max'])>=t for r in data)
        draws=[real]
        for i in range(1,200):
            draws.append(null_counts(book,rng,True))
            if not i%50:print(ed,i,flush=True)
        for i,v in enumerate(draws):values.append(dict(edition=ed,sample=i,**v))
        for k,n in real.items():
            ys=sorted(d[k] for d in draws[1:])
            summaries.append(dict(edition=ed,condition=k,observed=n,draws=len(ys),average=round(sum(ys)/len(ys),4),
                                  low=ys[4],median=ys[99],high=ys[194],at_least=sum(t>=n for t in ys),
                                  zero=ys.count(0)))
    write('permutations',values);write('distribution',summaries)


if __name__=='__main__':
    if sys.argv[1]=='inspect':inspect()
    elif sys.argv[1]=='shuffle':permute()
    else:raise ValueError()

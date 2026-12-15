"""Alternative transcriptions, reading units and length weighting."""
from measure125 import *


def processed_fields(body,tr,policy):
    if tr=='CD':
        fields=re.sub(r'<[^>]*>','',body).strip().split('.')
        return tuple(w if re.fullmatch('[A-Z0-9]+',w) else None for w in fields)
    base,unit=tr.split('_')
    ed='GC' if base=='GC' else base+('-char' if unit!='unit' else '')
    w=iv.split_fields(body,ed,policy)[0]
    if unit=='cur':
        return tuple((v if '*' not in v else None) if (v:=convert(t or '')) else None for t in w)
    return w


@cache
def details(tr,policy):
    base=tr.split('_')[0]
    if base=='CD':
        source=h.source('CD2a-n.txt').read_bytes()
    else:
        source=iv.read_pin((h.CD if base=='GC' else iv.IVT)/iv.FNS[base])
    pages=defaultdict(list)
    for row in source.decode('latin1').splitlines():
        m=iv.LINE.match(row)
        if m and m[1] in PAGES:
            pg,pos,_,kind,body=m.groups()
            fields=processed_fields(body,tr,policy)
            pages[pg].append((pos,kind,fields))
    assert list(pages)==(PAGES[:20] if tr=='CD' else PAGES)
    return pages


def subsets():
    idx=rk.get('B')[0]
    yield 'RK','43','all','raw',dict(idx)
    yield 'RK','43','all','clear',{p:[w if '*' not in w else None for w in ws] for p,ws in idx.items()}
    yield 'IT_cur','43','all','raw',{p:rk.corpus([p]) for p in PAGES}
    for tr in ('IT_cur','IT_char','IT_unit','ZL_cur','ZL_char','ZL_unit','GC_v101','CD'):
        for policy in (['strict','join','split'] if tr.startswith(('GC','ZL')) else ['strict']):
            pages=details(tr,policy)
            for sub,keys in [('43',PAGES),('20',PAGES[:20])]:
                if tr=='CD' and sub=='43':
                    continue
                for target in (['all','P0'] if sub=='43' else ['P0']):
                    mapping={k:[w for n,t,ws in pages[k] if target=='all' or t=='P0' for w in ws] for k in keys}
                    yield tr,sub,target,policy,mapping


def comparisons():
    meta=[]
    prof=[]
    for ed,sub,kind,policy,page in subsets():
        key='/'.join((ed,sub,kind,policy))
        words=[w for ws in page.values() for w in ws if w]
        r=info(key,words)
        prof.append(r)
        meta.append(dict(query=key,edition=ed,pages=len(page),scope=kind,treatment=policy,
                         skipped=sum(len(v) for v in page.values())-r.n,**description(r)))
    assert len(prof)==len(set(r.name for r in prof))
    return prof,meta


def table(tests,refs,mode,detailed):
    d=matrices(tests,refs)
    names=[x.name for x in refs]
    rows=[]
    distances=[]
    for i,q in enumerate(tests):
        dist={m:v[i,:] for m,v in d.items()}
        rks={m:ranks(v) for m,v in dist.items()}
        for method,values in dist.items():
            stats=summary(values,names,'heb')
            j=names.index('heb')
            idx=np.where(rks[method]==1)[0]
            rows.append(dict(query=q.name,reference=mode,method=method,**stats,
                             first_distance=show(values[idx[0]]) if len(idx) else '',
                             **{k:(int(rks[method][names.index(k)]) or '') for k in ('mly_arab','arb','amh','mzi','mxi','ita','lad')}))
        for j,n in enumerate(names):
            if detailed or n in SEVEN or any(r[j] in (1,2,3,4) for r in rks.values()):
                distances.append(dict(query=q.name,reference=mode,id=n,
                       **{m:show(ds[j]) for m,ds in dist.items()},
                       **{m+'_rank':int(rs[j]) or '' for m,rs in rks.items()}))
    return rows,distances


def main():
    tests,meta=comparisons()
    h.write(OUT/'queries.csv',meta)
    rows=[]
    distances=[]
    for mode in ['full','tra','eth','raw']:
        refs=refset(mode)
        if mode=='full':
            h.write(OUT/'reference_sizes.csv',[dict(id=r.name,**description(r)) for r in refs])
        sub=tests if mode=='full' else tests[:1]
        a,b=table(sub,refs,mode,mode!='full')
        rows+=a
        distances+=b
    # All ranks for the manuscript on the authors' file.
    a,b=table(tests[:1],refset(),'full',True)
    distances=[r for r in distances if not (r['query']==tests[0].name and r['reference']=='full')]+b
    h.write(OUT/'hebrew.csv',rows)
    h.write(OUT/'distances.csv',distances)
    for n,q in zip(meta,tests):
        if n['treatment'] in ('join','split'):
            continue
        scores=[r for r in rows if r['query']==q.name and r['reference']=='full']
        print(q.name,q.n,*(r['rank'] for r in scores),scores[0]['top'],scores[3]['top'])
    print('Reference variants')
    for r in rows:
        if r['query']==tests[0].name:
            print(r['reference'],r['method'],r['top'],r['rank'],r['distance'],r['n'],r['amh'])


if __name__=='__main__':
    main()

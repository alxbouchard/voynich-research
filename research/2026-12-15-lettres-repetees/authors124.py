"""Compare all pinned Reddy files to one another and to the earlier, frozen reconstruction."""
from recover124 import *
from other124 import adjacent

TAG='643b881b2937bae8193814d8ff5d6e99a48bf7c5'
REMOTE=f'https://raw.githubusercontent.com/sravanareddy/deciphervoynich/{TAG}/data/'
PINS={
    'voy.b.paged.wds':'723cb2746da37c8272005f71298917abfed60412b23597b2b8aecb95dc7a0ee4',
    'voy.b.ann.wds':'7f6ee35b7ae7a0663f4b67d7b60effe9d539d8c2adb3d24de1153c3fbb4ae24b',
    'voy.paged.wds':'92cd656360e2c0b728ce7338c59149e1f3d17263881fc9c4dc9514131f764a04',
    'voy.ann.wds':'a3a1fb64a8f227e0fb0b81e7fe6aecec719888a4efeb5c1f7df5e2539c91d1d4',
}


def checked(file):
    raw=(UDHR/file).read_bytes()
    if sha256(raw).hexdigest()!=PINS[file]:
        raise ValueError(file)
    return raw.decode('ascii')


def trim(w):
    return re.sub(r'[*]{4,}','***',w)


def get(part):
    assert part in ['all','B']
    stem='voy.b.' if part=='B' else 'voy.'
    rows=[l for l in checked(stem+'ann.wds').splitlines() if l.strip()]
    index=defaultdict(list)
    lines=defaultdict(list)
    for r in rows:
        prefix,rest=r.split('>')
        pg,field,i,who=prefix[1:].split()
        assert prefix[0]=='<' and who=='H'
        lines[pg].append(tuple(rest.split()))
        index[pg].extend(rest.split())
    space=' ' if part=='B' else ''
    pgtext=checked(stem+'paged.wds')
    assert pgtext==''.join(' '.join(ws)+space+'\n' for ws in index.values())
    return index,lines,rows,pgtext


def main():
    idx0,_,allrows,_=get('all')
    idx,lines,brows,raw=get('B')
    assert list(idx)==PAGES and len(brows)==1999
    assert brows==[r for r in allrows if r[1:].split()[0] in idx]
    assert idx=={p:idx0[p] for p in PAGES}
    refs=[dict(file=k,sha256=v,url=REMOTE+k) for k,v in PINS.items()]
    h.write(OUT/'author_sources.csv',refs)
    remap={'f101r1':'f101r','f101v2':'f101v'}
    assert [remap.get(p,p) for p in idx0]==list(edition()[0])
    table=[]
    cases=[]
    for p,aw in idx0.items():
        q=remap.get(p,p)
        it=corpus([q])
        assert len(aw)==len(it)
        assert Counter(map(trim,aw))==Counter(it),p
        da,di=Counter(aw)-Counter(it),Counter(it)-Counter(aw)
        assert sum(da.values())==sum(di.values())
        assert Counter(map(trim,da.elements()))==di
        for w in da:
            cases.append(dict(page=p,rk=w,it=trim(w),count=da[w],extra=(len(w)-len(trim(w)))*da[w]))
        grouped=''
        if p in idx:
            # Additional diagnostic. Compare sequences of multiword records after
            # reattaching the isolated s of IT f75v.11 to f75v.10, as in RK.
            long_rk=[tuple(map(trim,w)) for w in lines[p] if len(w)>1]
            records=[tuple(convert(w) for w in ws) for _,k,ws in input_it()[p]]
            if p=='f75v':
                assert input_it()[p][9][0]=='10' and input_it()[p][10][:2]==('11','L0')
                assert records[10]==('2',)
                records[9]+=records.pop(10)
            long_it=[w for w in records if len(w)>1]
            assert Counter(map(tuple,long_rk))==Counter(long_it)
            assert Counter((w,) for w in map(trim,(ls[0] for ls in lines[p] if len(ls)==1)))==Counter(
                ls for ls in records if len(ls)==1)
            grouped=int(long_rk==long_it)
            if p=='f75v':
                assert long_rk==long_it[:27]+long_it[30:]+long_it[27:30]
            else:
                assert grouped
        table.append(dict(page=p,it_page=q,in_B=int(p in idx),n=len(aw),ordered_differences=sum(a!=b for a,b in zip(aw,it)),
                          changed_counts=sum(da.values()),multigroup_equal_after_adjustment=grouped,
                          prefix72=len(''.join(aw[:72])) if len(aw)>=72 else '',sha256_rk=fp(aw),sha256_it=fp(it)))
    h.write(OUT/'author_comparison.csv',table)
    h.write(OUT/'long_gaps.csv',cases)
    first=list(idx0['f1r'][:72])
    assert first==corpus(['f1r'])[:72]
    assert sum(r['prefix72']==241 for r in table)==0
    result={'all':profile([w for ws in idx0.values() for w in ws]),
            'B':profile(raw.split()),'B_entropy':round(entropy(raw.split()),10),
            'first72_f1r':profile(first),'all_nonempty_records':len(allrows),'B_nonempty_records':len(brows),
            'lengths_first10':[len(idx[p]) for p in PAGES[:10]],
            'first10_sum':sum(len(idx[p]) for p in PAGES[:10]),
            'B_bytes':len(raw),'B_space':raw.count(' '),'B_newline':raw.count('\n'),
            'separator_diff':raw.count(' ')+raw.count('\n')-(len(corpus())-1),
            'B_extra_stars':raw.count('*')-''.join(corpus()).count('*')}
    for label,ix in [('all',idx0),('B',idx)]:
        stats,tab=adjacent(list(ix),ix)
        h.write(OUT/f'author_closest_{label}.csv',tab)
        sub=[r for r in table if r['page'] in ix]
        result['comparison_'+label]=dict(
            closest=stats,n=len(sub),n_distinct_order=sum(r['ordered_differences']>0 for r in sub),
            changed_counts=sum(r['changed_counts'] for r in sub),
            different_positions=sum(r['ordered_differences'] for r in sub),
            pages_ge72=sum(r['n']>=72 for r in sub),
            eligible_prefixes_241=[r['page'] for r in sub if r['prefix72']==241])
    assert result['B_bytes']==95465 and result['first10_sum']==3726
    assert result['comparison_B']['changed_counts']==1
    assert result['B_space']+result['B_newline']+result['B']['letters']==result['B_bytes']
    h.dump(OUT/'author_checks.json',result)
    print(result)
    print('unequal multiword records',[r['page'] for r in table if r['multigroup_equal_after_adjustment']==0])


if __name__=='__main__':
    main()

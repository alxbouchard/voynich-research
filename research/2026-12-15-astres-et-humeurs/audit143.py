"""Post-observation audit. Recount by direct intersections on sign word sets."""
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from functools import lru_cache
import hashlib, json
from pathlib import Path
from corpus143 import read, save, OUT, HERE, RINGS, SIGNS, EDITIONS, BITS, roles, names, TABLES
from solve143 import domains, result


def from_fields():
    bank={ed:{s:set() for s in SIGNS} for ed in EDITIONS}
    book={}
    for r in read(OUT/'champs.csv'):
        w=r['field']
        if w.isascii() and w.isalpha() and w.islower():
            bank[r['edition']][r['sign']].add(w)
            book[r['edition'],r['ring'],int(r['index'])]=w
    bank['both']={s:bank['IT'][s]&bank['ZL'][s] for s in SIGNS}
    return bank,book


def photo(bank,book):
    data=(RINGS.parent/'POSITIONS.json').read_bytes()
    assert hashlib.sha256(data).hexdigest()=='3760ed19f2683baf3bb9ffc5fd0ef8d9316bd0452d1ce292465b5f9e7ad3a2e6'
    where={r['ring']:r['sign'] for r in read(OUT/'anneaux.csv')}
    pos=[]
    for rec in json.loads(data):
        loc=rec['locus']
        ranks=rec['rangs_stricts']
        x,y=rec['milieu_xy']
        oid=rec['oid_yale']
        url=f'https://collections.library.yale.edu/iiif/2/{oid}/{x-200},{y-150},400,300/full/0/default.jpg'
        for e,i in ranks.items():
            if i is not None:
                assert book[e,loc,i]=='oteos'
        pos.append(dict(sign=where[loc],required=int(where[loc] in ('PI','CA','LE','SC')),
                        loc=loc,**ranks,x=x,y=y,oid=oid,detail=url))
    for e in EDITIONS:
        assert {(e,r['loc'],r[e]) for r in pos if r[e] is not None}=={k for k,v in book.items() if k[0]==e and v=='oteos'}
    assert {r['sign'] for r in pos if r['IT'] and r['ZL']}=={s for s in SIGNS if 'oteos' in bank['both'][s]}
    save('reperes_oteos',pos)


def planted(bank):
    inputs=defaultdict(list)
    for r in read(OUT/'injections.csv'):
        inputs[r['injected'],r['trial']].append(r)
    rows=[]
    checks=[]
    for r in read(OUT/'temoins.csv'):
        t,i=r['injected'],r['trial']
        q=inputs[t,i]
        code={v['role']:v['word'] for v in q}
        needs=roles(t)
        assert len(set(code.values()))==len(needs)==len(code)
        for ed in EDITIONS:
            for k,m in needs.items():
                got=[v['sign'] for v in q if v['role']==k and v['edition']==ed]
                assert sorted(got)==sorted(names(m).split())
                assert not any(code[k] in bank[ed][s] for s in got)
        new=defaultdict(int)
        private=defaultdict(int)
        for s in SIGNS:
            for w in bank['both'][s]:
                new[w]|=BITS[s]
                private[s.lower()+'x'+w]|=BITS[s]
        assert not set(private)&set(code.values())
        old=domains(needs,new)
        for v in q:
            new[v['word']]|=BITS[v['sign']]
            private[v['word']]|=BITS[v['sign']]
        add=domains(needs,new)
        assert all(set(old[k])<=set(add[k]) and code[k] in add[k] and code[k] not in old[k] for k in needs)
        orig=result(old)[0]
        assert orig['solutions']>=1
        enlarged=result(add)[0]
        assert enlarged['forced']==0 and enlarged['solutions']==int(r['solutions'])
        easy,ok=result(domains(needs,private))
        assert easy['solutions']==1 and all(ok[k]==(code[k],) for k in needs)
        _,s,role=r['erased'].split('-')
        private[code[role]] ^= BITS[s]
        absent=result(domains(needs,private))[0]['complete']
        assert absent==0
        checks.append(dict(table=t,trial=i,base=orig['solutions'],after=enlarged['solutions'],
                           private_forced=easy['forced'],private_key=easy['solutions'],after_removal=absent))
    save('prives',checks)
    for t in TABLES:
        xs=[r for r in checks if r['table']==t]
        assert len(xs)==100
        rows.append(dict(table=t,games=len(xs),previous=xs[0]['base'],
                         unique=sum(x['private_key'] for x in xs),slots=sum(x['private_forced'] for x in xs),
                         success_after_deletion=sum(x['after_removal'] for x in xs)))
    save('prives_bilan',rows)


REC={'A_luna':(0,3,7),'A_mercurius':(2,8),'A_venus':(1,6),'T_fle':(3,4,7,9),'T_mel':(1,2,5)}


def direct(bank):
    def build(seq,book):
        return tuple(tuple(sorted(set.intersection(*(bank[book][seq[j]] for j in indices))))
                     for indices in REC.values())
    def keys(opts):
        return [row for row in product(*opts) if len(set(row))==5]
    ref={k:keys(build(SIGNS,k)) for k in bank}
    assert set(ref['both'])==set(ref['IT'])&set(ref['ZL'])
    for k in bank:
        expected=next(r for r in read(OUT/'tables.csv') if r['table']=='AT' and
                      r['book']==k and r['mode']=='literal' and r['exclusive']=='0')
        assert int(expected['solutions'])==len(ref[k])
    save('les_46',[dict(zip(REC,row)) for row in ref['both']])
    assert len(ref['both'])==46
    assert {row[3] for row in ref['both']}=={'oteos'}

    @lru_cache(None)
    def support(ix):
        return tuple(sorted(set.intersection(*(bank['both'][s] for s in ix))))

    @lru_cache(None)
    def metrics(opts):
        # An exhaustive, independent count of complete keys, then of all subsets if needed.
        kk=keys(opts)
        if not kk:
            for k in range(4,0,-1):
                if any(any(len(set(z))==k for z in product(*subset)) for subset in combinations(opts,k)):
                    return k,0,()
            return 0,0,()
        forced=tuple((r,z[0]) for r,z in zip(REC,zip(*kk)) if len(set(z))==1)
        return 5,len(kk),forced

    out=[]
    details=[]
    for group in ('all','f72'):
        if group=='all':
            iterator=(a+b for a in permutations(SIGNS[:2]) for b in permutations(SIGNS[2:]))
        else:
            iterator=(SIGNS[:2]+a+SIGNS[7:] for a in permutations(SIGNS[2:7]))
        hist=Counter()
        counts=Counter()
        marks=Counter()
        for seq in iterator:
            opts=tuple(support(tuple(sorted(seq[j] for j in idx))) for idx in REC.values())
            size,n,forced=metrics(opts)
            hist[size]+=1
            if not n:
                continue
            counts['solutions_1_to_46']+=int(n<=46)
            counts['one_key']+=int(n==1)
            counts['anything_forced']+=bool(forced)
            counts['oteos_same']+=int(('T_fle','oteos') in forced)
            counts['oteos_elsewhere']+=any(w=='oteos' and r!='T_fle' for r,w in forced)
            counts['oteos_same_and_1_to_46']+=int(('T_fle','oteos') in forced and n<=46)
            marks.update(forced)
        perm=next(r for r in read(OUT/'permutations.csv') if r['test']==group and r['mode']=='literal'
                  and r['table']=='AT' and r['exclusive']=='0')
        assert all(hist[i]==int(perm['n'+str(i)]) for i in range(6))
        out.append(dict(test=group,allocations=sum(hist.values()),fits=hist[5],**counts))
        for (role,word),n in sorted(marks.items()):
            details.append(dict(test=group,role=role,word=word,allocations_forced=n))
    save('diagnostic',out)
    save('autres_imposes',details)
    print(out)


if __name__=='__main__':
    bank,book=from_fields()
    photo(bank,book)
    planted(bank)
    direct(bank)

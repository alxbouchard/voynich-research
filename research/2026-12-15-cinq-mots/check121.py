"""Compare with sign tables enumerated on very small alphabets."""
from solve121 import *


def brute(groups,hints,mode,inject):
    letters=sorted(set(''.join(hints)))
    out=set()
    # Explicit positional choices first, then all maps on the union.
    candidates=[[i for i,g in enumerate(groups) if len(g)==len(w)
                 and ('*' not in g or mode!='clean')] for w in hints]
    for ranks in itertools.product(*candidates):
        if len(set(ranks))!=len(hints):
            continue
        keyspace=set(''.join(groups[i] for i in ranks))
        if mode=='holes':
            keyspace.discard('*')
        signs=sorted(keyspace)
        f=(itertools.permutations(letters,len(signs)) if inject else
           itertools.product(letters,repeat=len(signs)))
        for k in f:
            dic=dict(zip(signs,k))
            for idx,w in zip(ranks,hints):
                expected=Counter(w)
                read=Counter(dic[s] for s in groups[idx] if s in dic)
                if read-expected:
                    break
            else:
                out.add((tuple(bag(groups[i]) for i in ranks),tuple(sorted(dic.items()))))
    return out


def tests():
    rng=random.Random(SEED+1)
    details=Counter()
    for i in range(70):
        groups=[''.join(rng.choices('123*',k=rng.randint(1,3))) for j in range(4)]
        hints=rng.sample('a b c ab ac bc abc'.split(),2)
        if i==0:
            groups,hints=['*1','*1','1*'],['ab','ac']
        for mode,inject in itertools.product(('literal','clean','holes'),(True,False)):
            found=list(solve(groups,hints,mode,inject))
            expected=brute(groups,hints,mode,inject)
            assert len(found)==len(expected) and set(found)==expected
            facts=stats(groups,hints,found,mode)[0]
            if i==0 and mode=='holes':
                assert facts['placements']==facts['placements_with_keys']==6 and facts['keys']==1
            details[f'{mode}/{inject}/{bool(found)}']+=1
    assert not list(solve(['12','34'],['ab','bc']))
    assert list(solve(['12','34'],['ab','bc'],inject=False))
    assert not list(solve(['12','23'],['ab','cd'],inject=False))
    assert not list(solve(['12','23'],['ab','bc'],start={'2':'a'}))
    assert len(list(solve(['12','23'],['ab','bc'],start={'2':'b'})))==2
    for j in range(30):
        letters=sorted(set(''.join(HINTS)))
        tab=dict(zip(letters,rng.sample('ABCDEFGHIJKLMNOPQRSTUVW',len(letters))))
        planted=[''.join(tab[c] for c in rng.sample(w,len(w))) for w in HINTS]
        truth=tuple(map(bag,planted)),tuple(sorted((s,l) for l,s in tab.items()))
        inp=planted+['00']*67
        rng.shuffle(inp)
        test=matches(inp,HINTS)
        counts,positions,keys=stats(inp,HINTS,test)
        assert truth in test and counts['keys']==2 and counts['forced_positions']==5
        assert counts['forced_values']==6
        assert len(list(predict([tab['ה'],tab['צ'],tab['צ']+tab['ה'],tab['א']],HINTS,keys)))==2
        planted[2]='012'
        assert not matches(planted,HINTS)
    h.dump(OUT/'checks.json',dict(tiny=details,positive=30,negative=30))
    print(sum(details.values()),'tiny tests and 30 pairs OK')


if __name__=='__main__':
    tests()

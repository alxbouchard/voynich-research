"""Exact inverse of the published one-turn model. No decoding of natural language."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product, permutations
from math import comb, factorial, fsum, log2, prod
from pathlib import Path
import hashlib
import json
import csv
import sys

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'resultats'
OLD = ROOT.parent/'2026-11-18-noms-dans-les-notices'
sys.path.insert(0,str(ROOT.parent/'2026-12-15-deux-lectures'))
from table136 import factors, form, iv, law, strict
from controle136 import drawer


def checked(name):
    hashes = {'historique/corpus.jsonl':'ab401a75ae802158f96fa5d9daa4b2ff09958f1dc9e6a1ad79bccef82fdf5e43',
              'historique/premieres_formes.tsv':'b4ccdcce64659c4fa6ef25f39b43713d75e8346ad952a21fe08aa537c1562a4e',
              'comparer.py':'86ec2b7f46aee6cdc4f5d758f767121ad92586a545534725e1d5ae6d346f81a0',
              'registre/registre.json':'1a94bf0e57f4841bd312caf01c15c44f40b98c8e86b7ba7a86a13b61327a3b32'}
    data=(OLD/name).read_bytes()
    assert hashlib.sha256(data).hexdigest()==hashes[name]
    return data.decode('utf8')


def inverse():
    dist = factors()
    joint = defaultdict(Counter)
    for z in product(*(d.items() for d in dist)):
        entries, weights = zip(*z)
        joint[form(*entries)][entries[0]] += prod(weights)
    marginal, paths = law()
    assert joint.keys() == marginal.keys()
    assert all(marginal[w] == v.total() and v.keys() == paths[w].keys() for w,v in joint.items())
    return dist, joint


def conventional(w):
    m = strict(w)
    if m:
        return tuple(m[k] or '' for k in [1,2,3,5])


def code(t):
    return '|'.join(t)


def entropy(c):
    n = sum(c.values())
    return fsum((v/n)*log2(n/v) for v in c.values() if v)


def metrics(joint):
    row = Counter()
    for v in joint.values():
        row.update(v)
    n = row.total()
    unique = sum(v.total() for v in joint.values() if len(v)==1)
    best = sum(max(v.values()) for v in joint.values())
    baseline = max(row.values())
    conditional = fsum(entropy(v)*(v.total()/n) for v in joint.values())
    return dict(outcomes=len(joint), rows=len(row), weight=n, unique_weight=unique,
                unique_rate=unique/n, best_weight=best, best_rate=best/n,
                prior_rate=baseline/n, entropy=entropy(row),
                remaining=conditional, mutual=entropy(row)-conditional)


def exact_unique(d):
    """Permutation distribution. Each row suggests at most one column."""
    n = len(d)
    counts = Counter(next(iter(z)) for z in d if len(z)==1)
    # For j nonattacking choices from the nominated cells, multiply j factors.
    rooks = [1]
    for value in counts.values():
        rooks.append(0)
        for j in reversed(range(1,len(rooks))):
            rooks[j] += rooks[j-1]*value
    out = Counter()
    for j, r in enumerate(rooks):
        for k in range(j+1):
            out[k] += (-1)**(j-k)*comb(j,k)*r*factorial(n-j)
    assert out.total()==factorial(n) and min(out.values())>=0
    return +out


def exact_general(d):
    """Subset recurrence for an arbitrary binary board."""
    states = {0:Counter({0:1})}
    for z in d:
        advance = defaultdict(Counter)
        for mask, scores in states.items():
            for j in range(len(d)):
                if (1<<j)&mask:
                    continue
                bucket = advance[mask|(1<<j)]
                for k, n in scores.items():
                    bucket[k+(j in z)] += n
        states = advance
    return states[(1<<len(d))-1]


def combine(a, b):
    c=Counter()
    for i,x in a.items():
        for j,y in b.items():
            c[i+j] += x*y
    return c


def assess(boards, single=True):
    expected = Fraction()
    good = named = n = 0
    dist = Counter({0:1})
    for board in boards:
        m = len(board)
        if m <= 1:
            continue
        n += m
        d = [r if not single or len(r)==1 else set() for r in board]
        named += sum(bool(z) for z in d)
        expected += Fraction(sum(map(len,d)),m)
        good += sum(i in z for i,z in enumerate(d))
        dist = combine(dist,exact_unique(d) if single else exact_general(d))
    tail = sum(v for i,v in dist.items() if i >= good)
    assert expected == Fraction(sum(i*v for i,v in dist.items()),dist.total())
    return dict(n=n, guesses=named, correct=good, expected=float(expected),
                as_good=tail, permutations=dist.total(), p=tail/dist.total(),
                passed=int(n==18 and single and good>=5 and 40*tail<=dist.total()))


def test_math():
    distinct=metrics({'x':Counter(a=1), 'y':Counter(b=1)})
    shared=metrics({'x':Counter(a=1,b=1)})
    mixed=metrics({'x':Counter(a=3,b=1),'y':Counter(b=4)})
    assert distinct['remaining']==0 and distinct['best_rate']==distinct['entropy']==1
    assert shared['remaining']==1 and shared['best_rate']==.5 and shared['unique_rate']==0
    assert mixed['best_rate']==7/8 and mixed['unique_rate']==.5
    tested=0
    for size in range(1,5):
        for marked in product(range(-1,size), repeat=size):
            d=[set() if j<0 else {j} for j in marked]
            brute=Counter(sum(j in z for j,z in zip(order,d))
                          for order in permutations(range(size)))
            assert exact_unique(d)==exact_general(d)==brute
            tested+=1
    for flags in product([0,1], repeat=9):
        d=[{j for j in range(3) if flags[3*i+j]} for i in range(3)]
        assert exact_general(d)==Counter(sum(j in z for j,z in zip(order,d))
                                         for order in permutations(range(3)))
        tested+=1
    return tested


def inventory(dist,joint):
    v=metrics(joint)
    n=v['weight']
    rows=[]
    for w,m in sorted(joint.items()):
        g=conventional(w)
        best=max(m.values())
        rows.append(dict(word=w, possible=len(m), weight=m.total(),
                         prior=m.total()/n, success=best/m.total(),
                         unique_max=int(sum(x==best for x in m.values())==1),
                         conventional_possible=int(g in m), conventional_correct=m[g],
                         best_weight=best))
    v.update(conventional_rate=sum(r['conventional_correct'] for r in rows)/n,
             inaccessible_conventional=sum(r['weight'] for r in rows if not r['conventional_possible'])/n,
             multiple_optima=sum(r['weight'] for r in rows if not r['unique_max'])/n,
             outputs_by_preimages=dict(Counter(len(m) for m in joint.values())))
    iv.dump(OUT/'inverse.json',v)
    printed=[]
    for r in sorted(rows, key=lambda r:(-r['weight'],r['word'])):
        if r['possible']<=1:
            continue
        if len(printed)>=20 and r['possible']<3:
            continue
        w=r['word']
        printed.append(dict(**r,parser=code(conventional(w)),
                            alternatives=' '.join(f'{code(k)}={y}' for k,y in sorted(joint[w].items()))))
    iv.write_csv(OUT/'ambiguite.csv', printed)
    print(v)

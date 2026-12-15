"""Exact lower bounds. Separate command for synthetic verification before real data."""
from collections import Counter, defaultdict
from itertools import chain, groupby, pairwise, permutations, product
from pathlib import Path
from math import factorial, prod
from random import Random
import argparse
import json

from check159 import HERE, cycle, factor, inputs, table, valid
from corpus import csv_rows, save_csv, save_json


def signature(word):
    return word[0]+word[-1]


def determinant(matrix):
    """Bareiss elimination. Only integer operations, including exact division."""
    a = [r[:] for r in matrix]
    if not a:
        return 1
    sign = denominator = 1
    n = len(a)
    for k in range(n-1):
        if a[k][k] == 0:
            r = next((i for i in range(k+1,n) if a[i][k]), None)
            if r is None:
                return 0
            a[r], a[k] = a[k], a[r]
            sign *= -1
        pivot = a[k][k]
        for i in range(k+1,n):
            for j in range(k+1,n):
                numerator = pivot*a[i][j]-a[i][k]*a[k][j]
                a[i][j], remainder = divmod(numerator,denominator)
                assert not remainder
        denominator = pivot
    return sign*a[-1][-1]


def multiplicities(xs):
    return prod(factorial(n) for n in Counter(xs).values())


def divide(x,y):
    quotient, remainder = divmod(x,y)
    assert quotient >= 1 and not remainder
    return quotient


def count_run(run):
    """Number of fixed-end signature paths and word assignments per path."""
    if len(run)<=2:
        return 1, 1
    sig = list(map(signature,run))
    arcs = Counter(pairwise(sig))
    degree = Counter(sig[:-1])
    terminal = sig[-1]
    other = sorted(set(sig)-{terminal})
    matrix = [[(degree[u] if u==v else 0)-arcs[u,v] for v in other] for u in other]
    trees = determinant(matrix)
    tours = trees * factorial(degree[terminal]) * prod(factorial(degree[u]-1) for u in other)
    paths = divide(tours,prod(factorial(n) for n in arcs.values()))
    assignments = divide(multiplicities(sig[1:-1]),multiplicities(run[1:-1]))
    return paths, assignments


def draw(run, rng):
    """Shuffled Hierholzer walk. Existence witness only, no uniform sampling claim."""
    if len(run)<=3:
        return run
    sig = list(map(signature,run))
    bags, arcs = defaultdict(list), defaultdict(list)
    for word in run[1:-1]:
        bags[signature(word)].append(word)
    for a,b in pairwise(sig):
        arcs[a].append(b)
    for q in chain(bags.values(),arcs.values()):
        rng.shuffle(q)
    stack, reverse = [sig[0]], []
    while stack:
        following = arcs[stack[-1]]
        if following:
            stack.append(following.pop())
        else:
            reverse.append(stack.pop())
    return [run[0]]+[bags[s].pop() for s in reverse[-2:0:-1]]+[run[-1]]


def invariant(run):
    return (run[0],run[-1],tuple(sorted(run[1:-1])),
            tuple(sorted(pairwise(map(signature,run)))))


def spans(xs):
    return [(ok,list(g)) for ok,g in groupby(xs,valid)]


def rotation(xs,ys):
    return len(xs)==len(ys) and any(xs[j:]+xs[:j]==ys for j in range(len(xs)))


def junctions(xs):
    return Counter(x[-1]+y[0] for x,y in cycle(xs) if valid(x) and valid(y))


def certify(xs,ys):
    assert xs[0]==ys[0] and xs[-1]==ys[-1] and Counter(xs)==Counter(ys)
    for (ok,x),(other,y) in zip(spans(xs),spans(ys),strict=True):
        assert other==ok
        if ok:
            assert invariant(x)==invariant(y)
        else:
            assert x==y
    assert junctions(xs)==junctions(ys)
    assert junctions(xs[::-1])==junctions(ys[::-1])


def small():
    """All words over a tiny vocabulary. Exact classes, no graph counting in oracle."""
    rng, summaries = Random(15902), []
    assert determinant([[0,1],[1,1]])==-1 and determinant([[2,4],[1,2]])==0
    for n in range(1,9):
        classes = defaultdict(list)
        for xs in product(('a','aa','ab','b'),repeat=n):
            classes[invariant(xs)].append(xs)
        ntot = unique = anchored = 0
        for group in classes.values():
            xs = list(group[0])
            paths, assignments = count_run(xs)
            assert len(group)==paths*assignments
            assert paths==len({tuple(map(signature,y)) for y in group})
            m = min(xs.count(xs[0]),xs.count(xs[-1]))
            orbits = {min(t[i:]+t[:i] for i in range(n)) for t in group}
            assert len(orbits) >= (len(group)+m-1)//m
            ys = draw(xs,rng)
            certify(xs,ys)
            assert tuple(ys) in group
            unique += len(group)==1
            ntot += len(group)
            anchored += paths>1
        summaries.append(dict(n=n, sequences=ntot, classes=len(classes), unique=unique,
                              multiple_assignments_or_paths=len(classes)-unique,
                              multiple_paths=anchored))
    assert summaries[-1]['multiple_paths']>0 and summaries[-1]['unique']>0
    x = ['x','ab','ab','b','aab','y','?','p','p','p']
    y = ['x','aab','ab','b','ab','y','?','p','p','p']
    certify(x,y)
    # Check the mixed example directly. There are TWO signature paths
    # (the loop may come before or after the excursion), not just one.
    oracle = {('x',*p,'y') for p in permutations(x[1:5])
              if invariant(('x',*p,'y'))==invariant(x[:6])}
    assert len(oracle)==6 and count_run(x[:6])==(2,3) and not rotation(x,y)
    assert prod(count_run(x[:6]))==len(oracle)
    return dict(total=sum(r['sequences'] for r in summaries), tests=summaries)


def words(xs):
    return Counter((x,y) for x,y in cycle(xs) if valid(x) and valid(y))


def explore(xs, rng, draws):
    parts = spans(xs)
    options = [count_run(segment) for ok,segment in parts if ok]
    paths = prod(c[0] for c in options)
    assignments = prod(c[1] for c in options)
    anchored = paths*assignments
    cap = min(xs.count(xs[0]),xs.count(xs[-1]))
    lower = (anchored+cap-1)//cap
    before = words(xs)
    best, found, lost = xs, False, 0
    if anchored>1:
        for _ in range(draws):
            ys = list(chain.from_iterable(draw(s,rng) if ok else s for ok,s in parts))
            dist = sum((before-words(ys)).values())
            if (not found or dist>lost) and not rotation(xs,ys):
                best, lost, found = ys, dist, True
    certify(xs,best)
    return dict(signature_paths=paths, allocations=assignments, anchored=anchored, cap=cap,
                circular_min=lower, witness=int(found), lost_pairs=lost, pairs=sum(before.values())), best


def example(xs, weights):
    # A small, post hoc example shared by all four preparations of f67r1.5.
    pool = ['chokeody','choteedy','choteoky','chockhy','choikhedy']
    assert all(xs.count(x)==1 for x in pool)
    assert xs.count(xs[0])==1 and xs[2]==pool[0] and xs[9]==pool[1]
    indices = [xs.index(x) for x in pool]
    original = prod(factor(weights,a,b) for a,b in cycle(xs))
    seen = set()
    same_length = 0
    for perm in permutations(pool):
        ys = xs.copy()
        for i,word in zip(indices,perm):
            ys[i]=word
        certify(xs,ys)
        assert prod(factor(weights,a,b) for a,b in cycle(ys))==original
        assert ys==xs or not rotation(ys,xs)
        same_length += list(map(len,xs))==list(map(len,ys))
        seen.add(tuple(ys))
    assert (len(seen),same_length)==(120,6)
    return dict(words=pool, slots=[i+1 for i in indices], checked=len(seen), matched_lengths=same_length)


def run(where, tested):
    if not json.loads((where/'ring159.json').read_text())['status']=='favour':
        raise RuntimeError('Check original prerequisite')
    all_positive = {r['locus'] for r in csv_rows(where/'agreement159.csv')
                    if all(v=='1' for k,v in r.items() if k!='locus')}
    counts, witnesses, by_variant, examples = [], [], {}, {}
    for var,rows,freq,_,_ in inputs():
        rng = Random(1592602)
        weights = table(freq)
        numbers = []
        for key, (sheet,_,_,_,xs) in rows.items():
            info, ys = explore(xs, rng, 256)
            assert prod(factor(weights,a,b) for a,b in cycle(xs)) == prod(
                factor(weights,a,b) for a,b in cycle(ys))
            if key=='f67r1.5':
                examples[var] = example(xs, weights)
            item = dict(variant=var,locus=key,sheet=sheet,unanimous_forward=int(key in all_positive),**info)
            numbers.append(item)
            counts.append(item)
            if info['witness']:
                witnesses.append(dict(variant=var,locus=key,source=' '.join(xs),alternative=' '.join(ys)))
        by_variant[var]={}
        for tag,subset in [('all',numbers),('unanimous_forward',[r for r in numbers if r['unanimous_forward']])]:
            lows = sorted(r['circular_min'] for r in subset)
            by_variant[var][tag]=dict(n=len(subset),bound_above_one=sum(x>1 for x in lows),
                explicit=sum(x['witness'] for x in subset),median=lows[len(lows)//2],maximum=max(lows),
                no_example=[x['locus'] for x in subset if not x['witness']])
    save_csv(where/'bounds159.csv',counts)
    save_csv(where/'examples159.csv',witnesses)
    summary = dict(tested=tested, variants=by_variant, small_example=examples)
    save_json(where/'bounds159.json',summary)
    return summary


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, default=HERE/'resultats')
    p.add_argument('--score',action='store_true')
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    tested = small()
    print('Synthetic:',tested['total'],tested['tests'][-1],flush=True)
    if args.score:
        print(run(args.out,tested)['variants'])

"""Post-score certificates for 159 and 160. No additional fit or prediction."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import groupby, pairwise, product
from math import comb, prod
from pathlib import Path
import argparse

from check159 import inputs, cycle, table, factor, valid
from choices160 import second
from corpus import RESULT, csv_rows, save_json, save_csv


def borders(x):
    return x[0], x[-1]


def interleavings(items):
    # Count positions available to each distinct value, without factorials.
    result = 1
    available = len(items)
    for n in Counter(items).values():
        result *= comb(available, n)
        available -= n
    return result


def last_exits(seq):
    """Count queues of successors instead of evaluating a determinant."""
    codes = list(map(borders, seq))
    end = codes[-1]
    outgoing = defaultdict(list)
    bags = defaultdict(list)
    for a,b in pairwise(codes):
        outgoing[a].append(b)
    for word in seq[1:-1]:
        bags[borders(word)].append(word)
    # Every nonterminal vertex must have a last exit that leads to the
    # terminal, possibly through other vertices. A loop is never such an exit.
    vertices = sorted(set(codes)-{end})
    options = []
    for v in vertices:
        choices = []
        for nxt in sorted(set(outgoing[v])-{v}):
            rest = outgoing[v].copy()
            rest.remove(nxt)
            choices.append((nxt, interleavings(rest)))
        options.append(choices)
    total = 0
    for picked in product(*options):
        parent = {u:p for u,(p,k) in zip(vertices,picked,strict=True)}
        done = {end}
        for u in vertices:
            pending = set()
            while u not in done and u not in pending:
                pending.add(u)
                u = parent[u]
            if u in pending:
                break
            done.update(pending)
        else:
            total += prod(n for _,n in picked)
    return total*interleavings(outgoing[end]), prod(map(interleavings, bags.values()))


def count_example(seq):
    """For the lead example only, walk all possible suffixes with memoization."""
    codes = list(map(borders, seq))
    counts = Counter(pairwise(codes))
    succ = defaultdict(list)
    for i,(u,v) in enumerate(counts):
        succ[u].append((i,v))

    @cache
    def visit(u, remaining):
        if not any(remaining):
            return int(u == codes[-1])
        return sum(visit(v, remaining[:i]+(remaining[i]-1,)+remaining[i+1:])
                   for i,v in succ[u] if remaining[i])

    n = visit(codes[0], tuple(counts.values()))
    visit.cache_clear()
    return n


def shape(xs):
    return [(x[0],len(x),x[-1]) for x in xs]


def circuits(xs):
    links = list(cycle(xs))
    # Compare every oriented letter pair at each position, with gaps preserved.
    forward = [(x[-1],y[0]) if valid(x) and valid(y) else None for x,y in links]
    reverse = [(y[-1],x[0]) if valid(x) and valid(y) else None for x,y in links]
    distance = sum(second(x,y) for x,y in links if valid(x) and valid(y))
    return shape(xs),forward,reverse,distance


def substitutions(xs, ties):
    # Only tie choices from the frozen matching. Do not look for better pairs.
    expected = circuits(xs)
    shapes = expected[0]
    assert all(shapes!=shapes[i:]+shapes[:i] for i in range(1,len(xs)))
    seen = set()
    for mask in product((False,True), repeat=len(ties)):
        ys = xs.copy()
        for move,(i,j) in zip(mask,ties,strict=True):
            if move:
                ys[i],ys[j] = ys[j],ys[i]
        assert Counter(xs)==Counter(ys)
        assert circuits(ys)==expected
        assert tuple(ys) not in seen
        seen.add(tuple(ys))
    # The unchanged, aperiodic sequence of shapes rules out equivalence by rotation.
    return len(seen)


def run(where):
    limits = {(r['variant'],r['locus']):r for r in csv_rows(where/'bounds159.csv')}
    choices = defaultdict(list)
    for r in csv_rows(where/'choices160.csv'):
        choices[r['variant'],r['locus']].append(r)
    certs, stats = [], {}
    for tag, rows, freq, *_ in inputs():
        weights = table(freq)
        counts = []
        details = {}
        for k,(*_,xs) in rows.items():
            ref = limits.pop((tag,k))
            paths = allocations = 1
            for ok, chunk in groupby(xs,valid):
                if ok:
                    p,a = last_exits(list(chunk))
                    paths *= p
                    allocations *= a
            assert paths==int(ref['signature_paths']) and allocations==int(ref['allocations'])
            cap = min(xs.count(xs[0]),xs.count(xs[-1]))
            assert (paths*allocations+cap-1)//cap == int(ref['circular_min'])
            assert allocations>cap
            if k=='f67r1.5':
                direct = count_example(xs)
                assert all(map(valid,xs)) and direct==paths
                details['f67r1.5'] = dict(direct_paths=direct,allocations=allocations)
            ties = []
            matches = choices.pop((tag,k),[])
            for r in matches:
                i,j = int(r['i'])-1, int(r['j'])-1
                x,y = xs[i],xs[j]
                sides = (xs[i-1],xs[(i+1)%len(xs)],xs[j-1],xs[(j+1)%len(xs)])
                assert (x,y,*sides)==tuple(r[key] for key in (
                    'group_i','group_j','left_i','right_i','left_j','right_j'))
                dx = [second(x,u) for u in sides]
                dy = [second(y,u) for u in sides]
                actual = sum(dx[:2]+dy[2:])
                swapped = sum(dy[:2]+dx[2:])
                assert swapped-actual==Fraction(r['advantage'])
                assert ('tie' if actual==swapped else 'hit' if actual<swapped else 'miss')==r['result']
                if actual==swapped:
                    ties.append((i,j))
                if (k,i+1,j+1) in {('f67r1.6',14,22),('f70v1.12',5,15)}:
                    assert actual==swapped
                    if k=='f70v1.12':
                        assert x=='okeodal' and y=='okeolol' and dx==dy
                    details[k] = dict(words=[x,y],neighbours=sides,
                        dx=list(map(str,dx)),dy=list(map(str,dy)),sum_each=str(actual))
            n = substitutions(xs,ties)
            assert n==2**len(ties)
            counts.append(n)
            certs.append(dict(variant=tag,locus=k,paths=paths,allocations=allocations,
                slots_including_drawings=len(xs),pairs=len(matches),ties=len(ties),
                orders_from_ties=n))
        assert set(details)=={'f67r1.5','f67r1.6','f70v1.12'}
        stats[tag] = dict(verified=len(counts),tours_with_ties=sum(n>1 for n in counts),
            combinations=prod(counts),examples=details)
    assert not limits and not choices
    save_csv(where/'proofs.csv',certs)
    save_json(where/'proofs.json',stats)
    return stats


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=RESULT)
    if not __debug__:
        raise RuntimeError('Use assertions.')
    for tag,d in run(parser.parse_args().out).items():
        print(tag,d['verified'],d['tours_with_ties'],d['combinations'],d['examples']['f70v1.12'])

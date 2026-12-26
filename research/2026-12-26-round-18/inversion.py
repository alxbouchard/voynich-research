"""Internal parallel lists, and a deliberately over-flexible label sensitivity."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
import re
from comparaison import interval
from controle import check, read_csv, SIGNS, tables, gate, counts, passes
from relecture import inspect, intervals

TWELVE = SIGNS[:9] + ['Cp','Aq','Pi']


def positions(s, literal_zero=False):
    numbers = list(map(int, s.split()))
    # Zero is visible in Virgo on the wheel. Preserve it as an unmatched glyph.
    check(numbers and (0 if literal_zero else 1) <= min(numbers) and max(numbers) <= 30, s)
    return numbers


def records(fname, keys):
    rows = read_csv(fname)
    check([r['sign'] for r in rows] == TWELVE, fname)
    return {r['sign']:positions(' '.join(r[k] for k in keys), fname=='erfurt.csv') for r in rows}


def swap_tests(one, two, target, distinct):
    rows = []
    def bag(q):
        return Counter(set(q) if distinct else q)
    g = {s:bag(v) for s,v in one.items()}
    h = {s:bag(v) for s,v in two.items()}
    for pair in [()] + list(combinations(TWELVE, 2)):
        remap = dict(zip(pair, pair[::-1]))
        per = [sum((g[s] & h[remap.get(s,s)]).values()) for s in TWELVE]
        a = sum(sum(u.values()) for u in g.values())
        b = sum(sum(u.values()) for u in h.values())
        rows.append(dict(target=target, distinct=int(distinct),
                         swap='-'.join(pair) or 'identity', grid=a, other=b,
                         agree=sum(per), grid_only=a-sum(per), other_only=b-sum(per),
                         by_sign=' '.join(map(str,per))))
    return rows


def historical():
    grid = records('regensburg.csv',['grid254r'])
    listing = records('regensburg.csv',['list255r'])
    wheel = records('erfurt.csv',['outer','inner'])
    results = []
    for key, other in [('255r',listing),('169v',wheel)]:
        for distinct in (False,True):
            results += swap_tests(grid, other, key, distinct)
    return results


def distance(lo, hi, a, b):
    return max(lo-b, a-hi, 0)


def assignment(costs, cap):
    n = len(costs)
    check(all(len(row) == n for row in costs), 'square')
    @lru_cache(None)
    def solve(remaining):
        if not remaining:
            return 0, ()
        i = n - len(remaining)
        best = (10000, ())
        for j in remaining:
            c = costs[i][j]
            if c <= cap:
                tail, perm = solve(tuple(k for k in remaining if k != j))
                best = min(best, (c + tail, (j,) + perm))
        return best
    cost, order = solve(tuple(range(n)))
    return order if cost < 10000 else ()


def relabel(t,obs):
    identity = tuple(range(len(SIGNS)))
    swap = tuple(SIGNS.index({'Sc':'Sg','Sg':'Sc'}.get(s,s)) for s in SIGNS)
    results = []
    for (method, channel), rows in obs.items():
        if channel == 'vessel':
            continue
        for source in ['A','envelope']:
            costs = [[distance(*rows[s], *interval(t, q, 'L', source))
                      for q in SIGNS] for s in SIGNS]
            for mode, perm in [('fixed',identity), ('swap',swap),
                               ('best',assignment(costs,30)), ('cap3',assignment(costs,3))]:
                d = [costs[i][j] for i,j in enumerate(perm)]
                check(not perm or sorted(perm) == list(identity), mode)
                results.append(dict(method=method,channel=channel,source=source,mode=mode,
                      labels=' '.join(SIGNS[i] for i in perm), costs=' '.join(map(str,d)),
                      total=sum(d) if d else '', worst=max(d) if d else '',
                      compatible=int(bool(d) and passes(d))))
    return results


def manuscripts(t,obs):
    ms = read_csv('temoins.csv')
    check([r['book']+r['sign'] for r in ms] ==
          [b+s for b in ['1414','1408','1376','1340'] for s in SIGNS]+['1382Ar'],'ms')
    info = []
    for row in ms:
        b,s = row['book'],row['sign']
        check(re.fullmatch(r'[LTFVX][0-9]{1,2}( [LTFVX][0-9]{1,2})*',row['series']),row)
        items = row['series'].split()
        n = sum(int(k[1:]) for k in items)
        nl = sum(int(k[1:]) for k in items if k[0] == 'L')
        valid = row['quality'] in ['usable','prose']
        check(not valid or (n==30 and 'X' not in row['series']),row)
        base = counts(t,('A',s),'L')
        info.append(dict(book=b, sign=s, raw_sum=n, raw_L=nl, usable=int(valid),
                         source_L=base, difference=abs(nl-base) if valid else '',
                         **{h:distance(*obs['review',h][s],nl,nl) if valid else ''
                            for h in ['rays','any']}))
    return info


def extra(t):
    gate(t)
    obs = intervals(*inspect())
    return {'ratisbonne.csv':historical(),'permutations.csv':relabel(t,obs),
            'variantes.csv':manuscripts(t,obs)}


if __name__ == '__main__':
    data = extra(tables())
    for name in ['255r','169v']:
        a = [r for r in data['ratisbonne.csv'] if r['target']==name and r['distinct']]
        print(name, a[0], [(r['swap'],r['agree']) for r in
              sorted(a[1:],key=lambda r:-r['agree'])[:4]])
    for r in data['permutations.csv']:
        if r['method'] in ('review','hull_review'):
            print(r['method'],r['channel'],r['source'],r['mode'],r['total'],r['worst'])

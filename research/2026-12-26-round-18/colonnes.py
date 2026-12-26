"""Three systems under one set of headings in Pal. lat. 1376.
Standard library. The two ancillary series are never used to retune the first.
"""
from functools import lru_cache
from itertools import combinations, permutations

from controle import check, read_csv
from inversion import TWELVE as Z, records

PLANETS = 'RJMSVEL'
NAMES = 'Saturn Jupiter Mars Sun Venus Mercury Moon'.split()
KEYS = 'domicile exaltation triplicity terms faces'.split()
W = (5, 4, 3, 2, 1)
PAIR = ('Sc', 'Sg')
PAIRS = [()] + list(combinations(Z, 2))
UNSTABLE = {
    'grid': {'Le':[28], 'Vi':[21], 'Pi':[29]},
    'list': {'Pi':[4,4], 'Aq':[29,29], 'Sc':[28], 'Sg':[25]},
    'wheel': {'Le':[2], 'Vi':[0], 'Sc':[2], 'Sg':[22,22]}
}


def dignity():
    data = read_csv('dignites.csv')
    prose = read_csv('maisons.csv')
    check([r['sign'] for r in data] == [r['sign'] for r in prose] == Z, 'order')
    features, actual = {}, {}
    for r, m in zip(data, prose):
        s = r['sign']
        check(set(''.join(r[k] for k in KEYS)) <= set(PLANETS + '-'), s)
        check([len(r[k]) for k in KEYS] == [1,1,3,5,3], s)
        check(set(r['terms']) == set('RJMVE'), s)
        check(r['domicile'] == m['domicile'], 'domicile ' + s)
        if m['confidence'] in ('explicit','pronoun'):
            check(r['exaltation'] == m['exaltation'], 'exaltation ' + s)
        features[s] = [tuple(r[k].count(p) for k in KEYS) for p in PLANETS]
        actual[s] = tuple(int(r[k]) for k in NAMES)
    # A separate reconstruction from five pre-existing cells.
    def cell(s,p):
        return actual[s][PLANETS.index(p)]
    face = cell('Ge','S')
    term = cell('Ar','E')
    trip = cell('Vi','L')
    exalt = cell('Ca','J') - term
    dom = cell('Le','S') - trip
    check((dom,exalt,trip,term,face) == W, 'five cells')
    def model(w):
        return {s:tuple(sum(a*b for a,b in zip(w,row)) for row in features[s]) for s in Z}
    diag = []
    for w in permutations(W):
        predicted = model(w)
        per = [same(predicted[s], actual[s]) for s in Z]
        diag.append(dict(weights=' '.join(map(str,w)), cells=sum(per),
                         rows=per.count(7), other_nine=sum(per)-per[0]-per[7]-per[8],
                         by_sign=' '.join(map(str,per))))
    return model(W), actual, diag


def same(a,b):
    return sum(x == y for x,y in zip(a,b))


def overlap(a,b):
    return len(set(a) & set(b))


def compare(a,b,test,score):
    rows = []
    for pair in PAIRS:
        swap = dict(zip(pair,pair[::-1]))
        counts = [score(a[s], b[swap.get(s,s)]) for s in Z]
        rows.append(dict(series=test, swap='-'.join(pair) or 'identity',
                         total=sum(counts), pair=counts[7]+counts[8],
                         by_sign=' '.join(map(str,counts))))
    return rows


def best_two(a,b,score):
    weight = [[score(a[x], b[y]) for y in Z] for x in Z]
    @lru_cache(None)
    def solve(remaining):
        if not remaining:
            return [(0,())]
        i = len(Z) - len(remaining)
        cand = []
        for j in remaining:
            rest = tuple(t for t in remaining if t != j)
            for n,p in solve(rest):
                cand.append((n+weight[i][j],(j,)+p))
        return sorted(cand,key=lambda x:(-x[0],x[1]))[:2]
    return solve(tuple(range(len(Z))))


def without(data, remove):
    d = {s:list(row) for s,row in data.items()}
    for s,nums in remove.items():
        for num in nums:
            d[s].remove(num)
    return d


def omissions(a,b,name,winning):
    cases = []
    for src,cur in enumerate((a,b)):
        for s in Z:
            for i,num in enumerate(cur[s]):
                change = without(cur,{s:[num]})
                x,y = (a,change) if src else (change,b)
                rows = compare(x,y,name,overlap)
                ours = next(r['total'] for r in rows if r['swap']==winning)
                other = max(r['total'] for r in rows if r['swap']!=winning)
                cases.append(dict(series=name,side=src+1,sign=s,position=i+1,
                                  omitted=num,preferred=winning,score=ours,
                                  best_competitor=other,margin=ours-other))
    return cases


def analyse():
    grid = records('regensburg.csv',['grid254r'])
    listing = records('regensburg.csv',['list255r'])
    wheel = records('erfurt.csv',['outer','inner'])
    ref = records('voisine.csv',['grid254r'])
    other = records('voisine.csv',['list255r'])
    pred, obs, diag = dignity()
    rows, top, robustness = [], [], []
    def run(a,b,name,metric):
        rows.extend(compare(a,b,name,metric))
        first,second = best_two(a,b,metric)
        def order(z):
            return ' '.join(Z[i] for i in z[1])
        top.append(dict(series=name, best=first[0], order=order(first),
                        second=second[0], next_order=order(second)))
    for u,v,a,b,win in [('grid','list',grid,listing,'Sc-Sg'),
                         ('grid','wheel',grid,wheel,'identity'),
                         ('wheel','list',wheel,listing,'Sc-Sg')]:
        name = u+'_'+v
        run(a,b,name,overlap)
        run(without(a,UNSTABLE[u]),without(b,UNSTABLE[v]),name+'_trim',overlap)
        robustness += omissions(a,b,name,win)
    run(ref,other,'adjacent',overlap)
    run(pred,obs,'planets',same)
    two = []
    for source in ('Venice1485','Bonatti1491','Lilly1647','grid254r'):
        x = {r['sign']:list(map(int,r[source].split())) for r in read_csv('voisine.csv')}
        for s in PAIR:
            t = PAIR[1-PAIR.index(s)]
            two.append(dict(source=source, series='adjacent', sign=s, numbers=len(x[s]),
                            direct=overlap(x[s],other[s]), crossed=overlap(x[s],other[t])))
    for name,d in [('1376_grid',grid),('1340_wheel',wheel),
                   ('1414_f4r',{'Sc':[9,10],'Sg':[7,12]})]:
        for s in PAIR:
            t = PAIR[1-PAIR.index(s)]
            two.append(dict(source=name,series='first_two',sign=s,numbers=2,
                            direct=same(d[s][:2],listing[s][:2]),
                            crossed=same(d[s][:2],listing[t][:2])))
    return {'colonnes.csv':rows, 'ajustements.csv':top, 'robustesse.csv':robustness,
            'poids.csv':diag,'debuts.csv':two}


if __name__ == '__main__':
    results = analyse()
    for r in results['colonnes.csv']:
        if r['swap'] in ('identity','Sc-Sg'):
            print(r['series'],r['swap'],r['total'],r['pair'])
    print('Smallest single-deletion margin', min(x['margin'] for x in results['robustesse.csv']))
    print('Best weights', sorted(results['poids.csv'],key=lambda r:-r['cells'])[:2])

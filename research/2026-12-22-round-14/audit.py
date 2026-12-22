"""Post-score cross-check from the original stimuli and the frozen weight table.

Share input loaders and sentence construction only. Do not call the main fitting,
prediction, counter, decision or interval routines. Not an independent annotator.
"""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import json
from math import comb
from pathlib import Path
from random import Random
from zlib import crc32

from inventory import HERE, readcsv, require
from stimuli import book, training

WEIGHTS = {crc32(k.encode()) + 4: v for k, v in {
    'first': 4, 'former': 1, 'last': -1, 'second': -1, 'other': -1,
    'latter': -1, 'rest': -1, 'markrho': 1, 'marktau': -1
}.items()}
FAMILIES = ('direct','reference','distant','mechanical','template',
            'picture','copy','twin','unfamiliar')
METHODS = ('full', 'bag', 'bigram', 'rank', 'proximity', 'layout', 'scramble')
RESULTS = HERE / 'results'


def decode(seq, detail=False):
    # Binary preference for keeping or reversing the first-to-first association.
    pos = tuple(seq.index(i) for i in range(4))
    order = sorted(range(4), key=pos.__getitem__)
    i,j,k,l = [pos[s] for s in order]
    same = order[0] + order[1] in (1,5)
    rank = int((pos[0] < pos[1]) != (pos[2] < pos[3]))
    vote = []
    if same:
        vote = [WEIGHTS[w] for w in seq[j+1:k] if w in WEIGHTS]
        vote.extend(-WEIGHTS[w] for w in seq[k+1:l] if w in WEIGHTS)
    signed = sum(vote)
    answer = 1-rank if signed < 0 else rank
    mode = 'cue' if vote else 'rank'
    if vote and not signed:
        answer, mode = -1, 'conflict'
    if not detail:
        return answer
    # The only geometries with a zero training contrast were two lists
    # and binned gaps (1,2,2). All other geometries follow mention order.
    geo = -1 if same and 2 <= j-i < 4 and 4 <= k-j < 8 and 4 <= l-k < 8 else rank
    spots = [[a for a,x in enumerate(seq) if x == v] for v in range(4)]
    def dist(a,b):
        return min(abs(p-q) for p in spots[a] for q in spots[b])
    costs = [dist(0,2)+dist(1,3), dist(1,2)+dist(0,3)]
    near = -1 if costs[0] == costs[1] else costs.index(min(costs))
    return mode, (answer, -1, -1, rank, near, geo)


def verify_table():
    # Derive the same 9 entries with signed counts in presentation order.
    scores, layouts = Counter(), Counter()
    bags, pairs = (Counter(),Counter()), (Counter(),Counter())
    for seq, label in training():
        bags[label].update(seq)
        pairs[label].update(zip(seq,seq[1:]))
        p = sorted(seq.index(s) for s in range(4))
        types = tuple(seq[q]//2 for q in p)
        _, (_,_,_,rank,_,_) = decode(seq, True)
        sign = 1 if label == rank else -1
        layouts[types,tuple((b-a).bit_length()-1 for a,b in zip(p,p[1:]))] += sign
        if types[0] == types[1]:
            for i,w in enumerate(seq):
                if w >= 4 and p[1] < i < p[3]:
                    scores[w] += sign if i < p[2] else -sign
    require(bags[0] == bags[1] and pairs[0] == pairs[1], 'unbalanced training lexical controls')
    require({w:n for w,n in scores.items() if n} == {w:16*v for w,v in WEIGHTS.items()},
            'frozen weights')
    require(dict(layouts) == {((0,0,1,1),(1,2,2)):0, ((1,1,0,0),(1,2,2)):0,
                              ((0,1,0,1),(1,1,1)):8, ((1,0,1,0),(2,1,1)):8},
            'training geometry')


def family_check(args):
    stage, name, rows = args
    num = FAMILIES.index(name)
    n = 200 if stage == 'development' else 1000
    require(len(rows) == n, name+' count')
    total = Counter()
    seen = 0
    for index, r in enumerate(rows):
        hits = Counter()
        seed = (14100000 if stage == 'development' else 14900000)
        seed += (1 if num == 7 else num)*10000 + index
        require(int(r['index']) == index and int(r['seed']) == seed and
                r['family'] == name and r['split'] == stage, 'wrong lot')
        primary = Random(seed*16+4)
        flip = Random(seed*16+2)
        target = Random(seed*16+(3 if num == 7 else 1))
        reference = iter(book(stage,'reference',index)) if num == 7 else None
        for xx, y, v, shuffled in book(stage,name,index):
            seen += 1
            require(y == (target.getrandbits(1) ^ flip.getrandbits(1)) and
                    v == primary.getrandbits(1), 'target or presentation stream')
            if reference is not None:
                other, _, ov, os = next(reference)
                require(ov == v and xx[:2] == other[:2] and os == shuffled, 'different twin')
            if 4 <= num <= 7:
                require(xx[0:2] == xx[2:4], 'changed blind writer')
            elif num != 0:
                for a,b in zip(xx[:2],xx[2:]):
                    require(a != b and [a.index(i) for i in range(4)] ==
                            [b.index(i) for i in range(4)], 'anchor positions')
                    require(sorted(a) == sorted(b) and
                            sorted(zip(a,a[1:])) == sorted(zip(b,b[1:])), 'matched bags')
                    hits['matched'] += 1
            require(sorted(xx[v]) == sorted(shuffled) and
                    all(xx[v].index(j) == shuffled.index(j) for j in range(4)), 'shuffle')
            predictions = [decode(z) for z in xx]
            hits['joint'] += predictions == [y,y,1-y,1-y]
            hits['flip'] += all({predictions[t], predictions[t+2]} == {0,1} for t in [0,1])
            hits['stable'] += (-1 not in predictions and predictions[::2] == predictions[1::2])
            mode, guesses = decode(xx[v],True)
            hits['mode_'+mode] += 1
            hits['choice1'] += y
            hits['v1'] += v
            hits['predict1'] += guesses[0] == 1
            for code,guess in zip(METHODS,guesses+(decode(shuffled),)):
                hits[code] += guess == y
                hits['na_'+code] += guess == -1
        hits['best'] = max(20, max(hits[m] for m in METHODS[1:]))
        hits['gain'] = hits['full']-hits['best']
        hits['P'] = int(hits['full'] > 27)
        hits['R'] = int(bool(hits['P']) and hits['joint'] > 23)
        hits['G'] = int(bool(hits['R']) and hits['gain'] > 3)
        for k in r.keys()-{'split','family','seed','index'}:
            require(hits[k] == int(r[k]), (stage,name,index,k,hits[k],r[k]))
        total.update(hits)
    require(seen == 40*n, 'lot length')
    return stage, name, dict(total)


@lru_cache(None)
def boundary(n, positive):
    # Direct integer binomial probabilities at exactly 4/5 or 1/20.
    a,b = (4,1) if positive else (1,19)
    denominator = (a+b)**n
    cumulative = 0
    for i in (range(n,-1,-1) if positive else range(n+1)):
        cumulative += comb(n,i)*a**i*b**(n-i)
        if 20*cumulative > denominator:
            return i+1 if positive else i-1
    raise ValueError('invalid binomial bound')


def check_all(workers):
    verify_table()
    todo, summaries = [], {}
    for stage in ('development', 'reserve'):
        data = readcsv(RESULTS/(stage+'.csv'))
        summaries[stage] = readcsv(RESULTS/(stage+'_summary.csv'))
        require([r['family'] for r in summaries[stage]] == list(FAMILIES),'family list')
        require(len(data) == 9*(200 if stage == 'development' else 1000),'row count')
        for name in FAMILIES:
            todo.append((stage,name,[r for r in data if r['family'] == name]))
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            checks = list(pool.map(family_check,todo))
    else:
        checks = list(map(family_check,todo))
    for stage, name, total in checks:
        row = summaries[stage][FAMILIES.index(name)]
        n = 200 if stage == 'development' else 1000
        require(int(row['books']) == n and int(row['cases']) == 40*n,'summary size')
        neg = name in FAMILIES[4:8]
        for k in ('P','R','G'):
            required = neg or k=='R' and name in FAMILIES[:4] or k=='G' and name in FAMILIES[1:3]
            good = total[k] <= boundary(n,False) if neg else total[k] >= boundary(n,True)
            require(row[k+'_gate'] == (('pass' if good else 'fail') if required else 'descriptive'),
                    'wrong gate '+name+k)
        for k, count in row.items():
            if k in ('books','cases','split','family','overall') or k.endswith(('_gate','_low','_high')):
                continue
            require(int(count) == total.get(k.removeprefix('sum_'),0), 'total '+name+k)
        require(row['overall'] == ('stress' if name == 'unfamiliar' else 'pass'),'unexpected decision')
    return dict(lots=10800, questions=432000, simulated_versions=1728000,
                twin_pairs=48000, matching_opposites=384000, verified_weights=len(WEIGHTS),
                positive_min_per_1000=boundary(1000,True), negative_max_per_1000=boundary(1000,False),
                probability_at_least_28_of_40=sum(comb(40,k) for k in range(28,41))/2**40)


def printed_again(source):
    from printed import control_input
    controls = control_input(source)
    rows = readcsv(RESULTS/'printed.csv')
    require(len(controls) == len(rows) == 157,'input cases')
    a,b,c = (Random(i) for i in (14210001,14210000,14210002))
    for (tier,num,idx,tag,line,seq,y),r in zip(controls,rows):
        order, flip = a.getrandbits(1), b.getrandbits(1)
        mapping = [order,1-order,2+flip,3-flip]
        seq = tuple(mapping[w] if w < 4 else w for w in seq)
        mode, guesses = decode(seq,True)
        others = [w for w in seq if w>=4]
        c.shuffle(others)
        it = reversed(others)
        mixed = tuple(w if w<4 else next(it) for w in seq)
        reference = dict(tier=tier,book=num,case=idx,tag=tag,line=line,mode=mode,
                         subject_flip=order, option_flip=flip, truth=y^order^flip,
                         tokens=len(seq),anchors=sum(seq.count(j) for j in range(4)))
        for method, response in zip(METHODS,guesses+(decode(mixed),)):
            reference[method] = response if response != -1 else 'NA'
        require(r == {k:str(v) for k,v in reference.items()},('printed result',idx))
    return len(rows)


if __name__ == '__main__':
    p = ArgumentParser()
    p.add_argument('--source',type=Path)
    p.add_argument('--workers',type=int,default=1,choices=range(1,10))
    args = p.parse_args()
    out = check_all(args.workers)
    if args.source:
        out['printed_cases'] = printed_again(args.source)
    print(json.dumps(out,sort_keys=True,indent=2))

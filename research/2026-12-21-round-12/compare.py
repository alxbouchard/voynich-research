"""Learn and test the two rankings. Python integers throughout the decision."""
from collections import Counter, defaultdict
from bisect import bisect_left
from dataclasses import dataclass
from fractions import Fraction
from math import lcm
from random import Random
from string import ascii_lowercase as ABC

import layout as l

ORDER = ('M', 'T')  # target quire, not source
OTHER = {'M':'T', 'T':'M'}
CHANNELS = ('L_M', 'L_T', 'right_M', 'right_T')
GRID = (550, 575, 600, 625, 650, 675, 700, 725, 750)  # thousandths


def design(slots, lists, train):
    """Precompute training weights, membership, deletion blocks. No letters."""
    fits = {}
    support = True
    for q, ii in train.items():
        denom = Counter((slots[i].loc, slots[i].j == 0) for i in ii)
        scale = lcm(2, *denom.values())
        if min(sum(t == is_head for _, t in denom) for is_head in (False, True)) < 30:
            support = False
        # Each class on a line gets a total vote of 1. Removing whole
        # training sheets or hand 2 in T never splits a line.
        plan = [(i, 0 if slots[i].j == 0 else 1, scale // denom[(slots[i].loc, slots[i].j == 0)],
                 slots[i].sheet, slots[i].hand) for i in ii]
        omit = sorted({s for _, _, _, s, _ in plan})
        if q == 'T':
            omit.append('hand2')
        fits[q] = (scale, plan, omit)
    groups = {}
    for tag, pairs in lists.items():
        for q in ORDER:
            pp = [(i,k) for i,k in pairs if slots[i].q == q]
            if len(pp) < 12 or len({slots[i].sheet for i,_ in pp}) < 3:
                support = False
            groups[(tag,q)] = pp
    return support, fits, groups


def rank(votes):
    """Rank by exact (weighted L+0.5)/(weighted I+0.5). Equal ratios tie."""
    ratios = [Fraction(x,y) for x,y in zip(*votes)]
    order = {r:i for i,r in enumerate(sorted(set(ratios)))}
    return tuple(order[r] for r in ratios)


def fit_one(plan, letters, details=False):
    """Access only the enumerated training keys of the provided letter map."""
    scale, sites, omit = plan
    total = [[scale//2]*26 for _ in range(2)]
    parts = {nm:[[0]*26 for _ in range(2)] for nm in omit}
    for i, role, weight, sheet, hand in sites:
        c = ord(letters[i])-97
        if not (0 <= c < 26):
            raise ValueError('expected an ASCII letter')
        total[role][c] += weight
        parts[sheet][role][c] += weight
        if hand == '2' and 'hand2' in parts:
            parts['hand2'][role][c] += weight
    result = {'full':rank(total)}
    for nm, adj in parts.items():
        counts = [[a-b for a,b in zip(v,w)] for v,w in zip(total,adj)]
        result[nm] = rank(counts)
    if details:
        return {'scale':scale, 'votes_including_half':total, 'drops':parts, 'ranks':result}
    return result


def train_both(design_spec, letters, details=False):
    """The four rankings are learned separately, before making any choices."""
    return {ed: {q:fit_one(fit, letters[ed], details) for q,fit in design_spec[1].items()}
            for ed in l.ED}


def presentation(lists, seed):
    rng = Random(seed)
    return {(tag,i,k):rng.getrandbits(1) for tag, pp in lists.items() for i,k in pp}


def blind_pick(ranks, x, y):
    """Only this comparison makes the choice. 1 selects left, -1 right."""
    a,b = ranks[ord(x)-97], ranks[ord(y)-97]
    return (a > b) - (a < b)


def judge(table, u, v, flip):
    return -blind_pick(table, v, u) if flip else blind_pick(table, u, v)


def cell(slots, pp, tag, ranks, letters, flips, swapped, detail=False):
    """Signed margin in {-1,0,1} per pair. A zero is worth half a hit."""
    n = len(pp)
    full = ranks['full']
    w = loss = identical = 0
    remove = defaultdict(int)
    sizes = Counter()
    block = defaultdict(int)
    refit = {nm:0 for nm in ranks if nm != 'full'}
    rows = []
    for i,k in pp:
        a,b = slots[i],slots[k]
        u,v = letters[i],letters[k]
        if a.sheet in swapped:
            u,v = v,u
        flip = flips[tag,i,k]
        delta = judge(full,u,v,flip)
        w += (delta == 1)
        loss += (delta == -1)
        identical += (u == v)
        block[a.sheet] += delta
        for label in ((a.sheet,a.x) if a.sheet==b.sheet else (a.sheet,b.sheet,a.x)):
            remove[label] += delta
            sizes[label] += 1
        for nm in refit:
            refit[nm] += judge(ranks[nm],u,v,flip)
        if detail:
            rows.append((i,k,u,v,flip,delta))
    net = w-loss
    # Even a balanced reversal to 50% after one removal blocks the claim.
    min_eval = net - max(remove.values())
    min_refit = min(refit.values())
    c = dict(n=n, w=w, loss=loss, ties=n-w-loss, same=identical,
             net=net, min_eval=min_eval, min_refit=min_refit, blocks=dict(block))
    if detail:
        c['pairs'] = rows
        c['deletions'] = [('test_sheet' if isinstance(k,str) else 'test_X',
                           str(k), n-sizes[k], net-d) for k,d in remove.items()]
        c['deletions'].extend([('train_'+('hand' if nm=='hand2' else 'sheet'),nm,n,d)
                               for nm,d in refit.items()])
    return c


def signed_sums(nums):
    values = [0]
    for v in nums:
        values = [x-v for x in values] + [x+v for x in values]
    return values


def exact_blocks(a,b):
    """Count all sign assignments with a statistic >= the equally weighted mean."""
    v = signed_sums([x*b['n'] for x in a['blocks'].values()])
    u = sorted(signed_sums([x*a['n'] for x in b['blocks'].values()]))
    obs = a['net']*b['n'] + b['net']*a['n']
    den = len(v)*len(u)
    return den - sum(bisect_left(u, obs-t) for t in v), den


def pair_mean(a,b):
    # score in a single cell is (n+net)/(2*n)
    return Fraction(1,2) + (Fraction(a['net'],a['n']) + Fraction(b['net'],b['n']))/4


def evaluate(slots, design_spec, models, letters, flips, swapped=(), detail=False):
    valid, fits, groups = design_spec
    if not valid:
        return None
    cells, joint = {}, {}
    for ed in l.ED:
        for tag in l.LISTS:
            for q in ORDER:
                c = cell(slots,groups[tag,q],tag,models[ed][OTHER[q]],letters[ed],
                         flips,swapped,detail)
                cells[ed,tag,q] = c
            a,b = cells[ed,tag,'M'], cells[ed,tag,'T']
            extreme, total = exact_blocks(a,b)
            joint[ed,tag] = dict(score=pair_mean(a,b), ext=extreme, total=total)
    return cells, joint


def verdict(out, cut):
    if out is None:
        return dict(support=False, direction=False, robust=False, blocks=False,
                    score=False, called=False)
    cells,joint=out
    direction = all(c['net']>0 for c in cells.values())
    robust = all(min(c['min_eval'],c['min_refit'])>0 for c in cells.values())
    blocks = all(j['ext']*20<=j['total'] for j in joint.values())
    score = min(j['score'] for j in joint.values())>=Fraction(cut,1000)
    return dict(support=True,direction=direction,robust=robust,blocks=blocks,
                score=score,called=(direction and robust and blocks and score))

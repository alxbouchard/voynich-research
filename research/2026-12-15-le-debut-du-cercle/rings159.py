"""Run the predeclared ring discrimination test once all controls pass."""
import argparse
from collections import Counter, defaultdict
from itertools import product
import math
from pathlib import Path
import random

from corpus import (DRAW, EDITIONS, RESULT, corpus, extremities,
                    save_csv, save_json)
from direction159 import EPS, SIM_SEED, prepare, sign, paired
from control159 import VARIANTS, gate159, name

SHAPES = {'f70r1.1': 'arc', 'fRos.36': 'spiral', 'fRos.113': 'arc', 'fRos.114': 'arc'}
SHEETS = {'I1','J1','K1','L1'}


def scope(editions):
    out = []
    selected = []
    for locus, a in editions['ZL'].items():
        b = editions['IT'].get(locus)
        if b:
            assert (a.page, a.hand, a.sheet, a.kind) == (b.page, b.hand, b.sheet, b.kind)
        lengths = [sum(x!=DRAW for x in row.fields()) if row else 0 for row in [a, b]]
        if a.hand != '4':
            reason = 'other hand'
        elif locus in SHAPES:
            reason = SHAPES[locus]
        elif a.page == 'f71r':
            reason = 'pilot'
        elif not b:
            reason = 'missing second edition'
        elif a.kind != 'Cc':
            reason = 'not Cc'
        elif min(lengths) < 18:
            reason = 'less than 18'
        else:
            reason = 'in'
            selected.append(locus)
        out.append(dict(locus=locus, panel=a.page, sheet=a.sheet,
                        hand=a.hand, kind=a.kind, line_ZL=a.line_num,
                        line_IT=b.line_num if b else '', n_ZL=lengths[0],
                        n_IT=lengths[1] if b else '', decision=reason))
    assert editions['IT'].keys() <= editions['ZL'].keys()
    if len(selected)<30 or {editions['ZL'][l].sheet for l in selected} != SHEETS:
        raise RuntimeError('Ineligible sample. Do not score.')
    return selected, out


def count_tail(n, observed):
    return sum(math.comb(n,k) for k in range(observed, n+1)) / (2**n)


def flip_tail(scores):
    sums = list(scores)
    obs = math.fsum(sums)
    n = len(sums)
    return sum(math.fsum(f*s for f,s in zip(bits,sums)) >= obs - EPS
               for bits in product((-1, 1), repeat=n))/(2**n)


def test_one(reader, seqs, edition, split):
    rows, edges = [], []
    rng = random.Random(SIM_SEED)
    orientations = []
    by_sheet = defaultdict(list)
    for line in seqs:
        raw = list(line.fields(split))
        items = [extremities(x) for x in raw]
        orientations.append(items)
        metrics = reader.details(items)
        full = reader.score(items)
        assert sign(full)==-sign(reader.score(items[::-1]))
        assert abs(full-reader.score(items[1:]+items[:1])) < EPS
        by_sheet[line.sheet].append(full)
        rows.append(dict(variant=name(edition,split), locus=line.name, sheet=line.sheet,
                         panel=line.page, line=line.line_num,
                         fields=sum(w != DRAW for w in raw),
                         missing=sum(x is None for x in items), **metrics))
        for j,(x,y) in enumerate(paired(items)):
            weight = reader.weight(x,y)
            edges.append(dict(variant=name(edition,split), locus=line.name, slot=j+1,
                              next_slot=(j+1)%len(items)+1, end_begin=x[-1]+y[0] if x and y else '',
                              reverse=y[-1]+x[0] if x and y else '',
                              valid=int(bool(x and y)), closing=int(j+1==len(items)),
                              delta=round(weight, 9)))
    n = len(rows)
    wins = sum(r['verdict']==1 for r in rows)
    ties = sum(r['verdict']==0 for r in rows)
    sums = {k: math.fsum(vals) for k,vals in by_sheet.items()}
    hist = Counter()
    for _ in range(4999):
        score = 0
        for tour in orientations:
            permutation = list(tour)
            rng.shuffle(permutation)
            score += int(reader.score(permutation) > EPS)
        hist[score] += 1
    exceed = sum(c for v,c in hist.items() if v>=wins)
    p_shuffle = (1+exceed)/5000
    p_coin = count_tail(n-ties,wins)
    strat = {}
    for sheet in sorted(by_sheet):
        subset = [r for r in rows if r['sheet']==sheet]
        strat[sheet] = dict(n=len(subset), correct=sum(r['verdict']==1 for r in subset),
                           tied=sum(r['verdict']==0 for r in subset), bits=round(sums[sheet],8))
    report = dict(n=n, wins=wins, ties=ties, losses=n-wins-ties,
                  min_strict=(2*n+2)//3, sheets=strat, p_coin=p_coin,
                  p_invert_sheets=flip_tail(sums.values()), p_shuffle=p_shuffle,
                  null_at_least=exceed, shuffles=sum(hist.values()),
                  total_bits=round(math.fsum(sums.values()),8),
                  possible_2of3=(wins+ties)*3>=2*n, passes=(wins*3>=2*n and
                      min(sums.values())>EPS and p_coin<=.025 and p_shuffle<=.025))
    for key in ['open_verdict','no_q_verdict','worst_for_winner']:
        report[key] = dict(correct=sum(r[key]==1 for r in rows), ties=sum(r[key]==0 for r in rows))
    null = [dict(variant=name(edition,split), successes=k, count=hist[k]) for k in range(n+1)]
    return report, rows, edges, null


def run(output=RESULT, verbose=True):
    gates = gate159(output)
    if not gates['proceed']:
        raise RuntimeError('Research stopped at the controls.')
    readings = {e: corpus(e,'ring') for e in EDITIONS}
    selected, sizes = scope(readings)
    result, details, edges, null = {}, [], [], []
    for e, split in VARIANTS:
        reader = prepare(e, split)[0]
        key = name(e, split)
        summary, rows, links, shuffle = test_one(
            reader,[readings[e][k] for k in selected],e,split)
        result[key] = summary
        if verbose:
            print(key, summary['wins'], '/',summary['n'],summary['ties'],
                  summary['p_coin'],summary['p_shuffle'],summary['passes'], flush=True)
        details.extend(rows)
        edges.extend(links)
        null.extend(shuffle)
    decisions = list(result.values())
    if all(x['passes'] for x in decisions):
        status = 'favour'
    elif not any(x['possible_2of3'] for x in decisions):
        status = 'abandon'
    else:
        status = 'inconclusive'
    by_locus = defaultdict(dict)
    for r in details:
        by_locus[r['locus']][r['variant']] = r['verdict']
    agreement = [dict(locus=k, **v) for k,v in by_locus.items()]
    report = dict(variants=result, status=status,
                  all_correct=sum(min(v.values())==1 for v in by_locus.values()),
                  all_reverse=sum(max(v.values())==-1 for v in by_locus.values()),
                  panels=len(set(r['panel'] for r in details)))
    if verbose:
        print(status, 'same direction in all runs:',report['all_correct'],
              'opposite in all:',report['all_reverse'])
    save_json(output/'ring159.json',report)
    for key, body in [('scope',sizes),('rings',details),('edges',edges),
                      ('permutations',null),('agreement',agreement)]:
        save_csv(output/(key+'159.csv'),body)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=RESULT)
    run(parser.parse_args().out)

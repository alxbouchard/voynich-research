"""Open the answers only when the matched selection and calibration pass."""
from collections import Counter
from fractions import Fraction
from functools import cache
from pathlib import Path
import argparse
from check159 import inputs, cycle
from control160 import challenge, dist, key, margin, pairs, tails, run as controls
from corpus import RESULT, csv_rows, save_csv, save_json


def second(x,y):
    """Independent top-down edit distance on suffixes, normalized at the end."""
    @cache
    def cost(a,b):
        if not a or not b:
            return len(a)+len(b)
        if a[-1]==b[-1]:
            return cost(a[:-1],b[:-1])
        return 1+min(cost(a[:-1],b),cost(a,b[:-1]),cost(a[:-1],b[:-1]))
    return Fraction(cost(x,y),max(len(x),len(y)))


def crosscheck(a,b,x,y):
    total = 0
    for w in a:
        total += second(w,y)-second(w,x)
    for w in b:
        total += second(w,x)-second(w,y)
    return total


def run(output,verbose=False):
    report = controls(output,False)
    if not report['proceed']:
        raise RuntimeError('Stop at the controls. No positions revealed.')
    blind = {(r['variant'],r['locus'],int(r['i']),int(r['j'])):Fraction(r['absolute_gap'])
             for r in csv_rows(output/'blind160.csv')}
    answers, summary = [], {}
    for name,rows,*_ in inputs():
        hits, miss, ties = Counter(), Counter(), Counter()
        for k,(sheet,_,_,_,xs) in rows.items():
            switched = xs.copy()
            for i,j in pairs(xs):
                a,b,opts = challenge(xs,i,j)
                assert key(xs[i])==key(xs[j]) and xs[i]!=xs[j]
                swapped = xs.copy()
                swapped[i],swapped[j] = swapped[j],swapped[i]
                assert challenge(swapped,i,j)==(a,b,opts)
                observed = margin(a,b,(xs[i],xs[j]),dist)
                assert observed==crosscheck(a,b,xs[i],xs[j])
                assert abs(observed)==blind.pop((name,k,i+1,j+1))
                assert observed == -margin(a,b,(swapped[i],swapped[j]))
                if observed>0:
                    hits[sheet] += 1
                    status = 'hit'
                elif observed<0:
                    miss[sheet] += 1
                    status = 'miss'
                else:
                    ties[sheet] += 1
                    status = 'tie'
                answers.append(dict(variant=name, locus=k, sheet=sheet, i=i+1, j=j+1,
                                    left_i=a[0], group_i=xs[i], right_i=a[1],
                                    left_j=b[0], group_j=xs[j], right_j=b[1],
                                    advantage=str(observed), result=status))
                switched[i],switched[j] = switched[j],switched[i]
            assert list(map(key,xs))==list(map(key,switched))
            assert list(pairs(switched))==list(pairs(xs))
            assert [(a[-1],b[0],b[-1],a[0]) for a,b in cycle(xs)]==[
                (a[-1],b[0],b[-1],a[0]) for a,b in cycle(switched)]
            for i,j in pairs(xs):
                assert challenge(xs,i,j)==challenge(switched,i,j)
        h, m = sum(hits.values()), sum(miss.values())
        n = h+m
        assert n==report['capacity'][name]['n']
        p50, p75 = tails(n,h)
        strata = {}
        for sh in sorted({'I1','J1','K1','L1'}):
            strata[sh] = dict(hits=hits[sh], miss=miss[sh], ties=ties[sh],
                              balance_excluding=h-m-hits[sh]+miss[sh])
        dispersed = min(v['balance_excluding'] for v in strata.values())>0
        reject = p75<=Fraction(1,40)
        favour = not reject and p50<=Fraction(1,40) and dispersed
        summary[name] = dict(n=n, hits=h, miss=m, ties=sum(ties.values()),
                             p50=float(p50), p75=float(p75),sheets=strata,
                             reject_even=p50<=Fraction(1,40), reject_strong=reject,
                             favour_strong=favour)
        if verbose:
            print(name,summary[name])
    assert not blind
    if all(v['favour_strong'] for v in summary.values()):
        decision = 'favour_strong'
    elif all(v['reject_strong'] for v in summary.values()):
        decision = 'reject_strong'
    else:
        decision = 'inconclusive'
    result = dict(decision=decision, variants=summary)
    save_csv(output/'choices160.csv',answers)
    save_json(output/'choices160.json',result)
    return result


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=RESULT)
    print(run(parser.parse_args().out,True)['decision'])

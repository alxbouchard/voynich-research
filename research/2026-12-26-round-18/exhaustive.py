"""Optional second implementation using NumPy. Read ecarts.csv directly."""
from itertools import permutations
import numpy as np
from controle import read_csv, check, SIGNS


def costs(data, case):
    rows = [r for r in data if (r['method'], r['source'], r['channel']) == case]
    check([r['sign'] for r in rows] == SIGNS, 'sign order')
    limits = [(int(x['obs_min']), int(x['obs_max']),
               int(x['want_min']), int(x['want_max'])) for x in rows]
    return [[max(0,a[0]-b[3],b[2]-a[1]) for b in limits] for a in limits]


def run():
    data = read_csv('ecarts.csv')
    cases = sorted({(x['method'],x['source'],x['channel']) for x in data
                    if x['channel']!='vessel'})
    matrix = np.array([costs(data,q) for q in cases], dtype=np.uint8)
    # Sentinel 500 exceeds the worst possible cost of 300.
    best = np.full(len(cases),500)
    capped = np.full(len(cases),500)
    valid = np.zeros(len(cases),int)
    total = 0
    for i in range(10):
        rest = tuple(j for j in range(10) if i!=j)
        orders = np.array([(i,)+q for q in permutations(rest)], dtype=np.uint8)
        total += len(orders)
        for k in range(len(cases)):
            diff = matrix[k][np.arange(10),orders]
            score = diff.sum(1)
            ok = score[diff.max(1)<=3]
            best[k] = min(best[k],int(score.min()))
            capped[k] = min(capped[k],int(ok.min(initial=500)))
            valid[k] += (ok<=10).sum()
    check(total==3628800 and len(cases)==24, 'coverage')
    for q in read_csv('permutations.csv'):
        j = cases.index((q['method'],q['source'],q['channel']))
        if q['mode']=='best':
            check(int(q['total'])==best[j], q)
        elif q['mode']=='cap3':
            check(int(q['total'] or 500)==capped[j], q)
            check(int(q['compatible'])==int(valid[j]>0), q)
    print('Assignments per case',total,'cases',len(cases),
          'cases passing both limits',int((valid>0).sum()))


if __name__=='__main__':
    run()

"""Study 160. Calibration and feasibility without opening the manuscript answers."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache, lru_cache
from hashlib import sha256
from math import comb
from pathlib import Path
from random import Random

from corpus import RESULT, ROOT, check_inputs, save_csv, save_json
from check159 import inputs, valid

TIMM = ROOT / 'voynich_phase6/data/timm_generated_text.txt'
T_DIGEST = '75e3bab72b7b9104d43efa048a17d53986df8f54088f9b4a2a9c9fb578c1bce2'


def key(x):
    return x[0],len(x),x[-1]


def pairs(xs):
    """Matches use no interior letters. Discard identical pairs only after blocking."""
    n, groups, used = len(xs), defaultdict(list), set()
    for i,x in enumerate(xs):
        if all(valid(xs[j%n]) for j in (i-1,i,i+1)):
            groups[key(x)].append(i)
    for slots in sorted(groups.values(),key=lambda a: (len(a),a[0])):
        for i in slots:
            if i in used:
                continue
            j = next((k for k in slots if k>i and k not in used and 1<k-i<n-1),None)
            if j is None:
                continue
            for p in (i,j):
                used.update([(p-1)%n, p, (p+1)%n])
            if xs[i]!=xs[j]:
                yield i,j


@lru_cache(maxsize=8192)
def dist(x,y):
    """Integer Levenshtein distance, then exact length normalization."""
    prev = list(range(len(y)+1))
    for i,a in enumerate(x,1):
        now = [i]
        for j,b in enumerate(y,1):
            now.append(min(prev[j]+1, now[-1]+1, prev[j-1]+(a!=b)))
        prev = now
    return Fraction(prev[-1],max(len(x),len(y)))


def challenge(xs,i,j):
    # Present as an unordered pair of answers, never choose by alphabetical order.
    n = len(xs)
    return ((xs[i-1],xs[(i+1)%n]),(xs[j-1],xs[(j+1)%n]),tuple(sorted((xs[i],xs[j]))))


def margin(left,right,options,metric=dist):
    """Positive if keeping the order in options is preferred."""
    x,y = options
    return (sum(metric(y,a)-metric(x,a) for a in left)
            + sum(metric(x,b)-metric(y,b) for b in right))


@cache
def tails(n,success):
    counts = [comb(n,i) for i in range(n+1)]
    return (Fraction(sum(counts[success:]),2**n),
            Fraction(sum(counts[i]*3**i for i in range(success+1)),4**n))


@cache
def power(n):
    prefer = next((k for k in range(n+1) if tails(n,k)[0]<=Fraction(1,40)),n+1)
    reject = max((k for k in range(n+1) if tails(n,k)[1]<=Fraction(1,40)),default=-1)
    at75 = sum(comb(n,k)*3**k for k in range(prefer,n+1))/4**n
    at50 = sum(comb(n,k) for k in range(reject+1))/2**n
    return dict(n=n, reject_even_from=prefer, reject_strong_through=reject,
                power_at75=round(at75,9),power_at50=round(at50,9),
                enough=n>=30 and min(at75,at50)>=.8)


def synthetic():
    rng = Random(160231)
    alphabet = 'acdehikloqrsty'

    def mutate(x):
        i = rng.randrange(len(x))
        b = rng.choice(alphabet.replace(x[i],''))
        return rng.choice([x[:i]+b+x[i:], x[:i]+x[i+1:], x[:i]+b+x[i+1:]])

    rows = []
    for trial in range(1000):
        n = h75 = h50 = 0
        for _ in range(50):
            x = ''.join(rng.choices(alphabet,k=rng.randint(5,9)))
            y = x
            while x==y:
                y = x[0]+''.join(rng.choices(alphabet,k=len(x)-2))+x[-1]
            a,b = (mutate(x),mutate(x)),(mutate(y),mutate(y))
            assert key(x)==key(y)
            value = margin(a,b,(x,y))
            switched = rng.randrange(4)==0
            uniform = rng.randrange(2)==0
            if value:
                n += 1
                h75 += (value>0)!=switched
                h50 += (value>0)!=uniform
        rows.append(dict(trial=trial+1,n=n,hits75=h75,hits50=h50))
    summary = dict(trials=len(rows), selections=sum(r['n'] for r in rows))
    for tag in ('75','50'):
        summary[tag] = dict(hits=sum(r['hits'+tag] for r in rows))
        for idx,at in enumerate(('50','75')):
            summary[tag]['reject'+at] = sum(
                tails(r['n'],r['hits'+tag])[idx]<=Fraction(1,40) for r in rows)
    summary['ok'] = (summary['75']['reject50']>=800 and summary['50']['reject75']>=800
                     and summary['75']['reject75']<=50 and summary['50']['reject50']<=50)
    return summary,rows


def timm():
    assert sha256(TIMM.read_bytes()).hexdigest()==T_DIGEST
    lines = [r.split() for r in TIMM.read_text().splitlines() if r.strip() and not r.startswith('#')]
    assert len(lines)==1200
    xs = [x for r in lines[1:] for x in r]
    assert all(map(valid,xs))
    wins = lost = ties = 0
    for p in range(0,len(xs)-29,30):
        loop = xs[p:p+30]
        for i,j in pairs(loop):
            a,b,_ = challenge(loop,i,j)
            value = margin(a,b,(loop[i],loop[j]))
            wins += value>0
            lost += value<0
            ties += value==0
    return dict(n_groups=len(xs), blocks=len(xs)//30,unused=len(xs)%30,
                hits=wins, missed=lost, ties=ties)


def feasibility():
    info, forms = {}, []
    for variant,rows,*_ in inputs():
        seen = Counter()
        n = assigned = 0
        for k,(sheet,_,_,_,xs) in rows.items():
            if not n and len(rows)!=41:
                raise RuntimeError('Wrong scope')
            match = list(pairs(xs))
            swapped = xs.copy()
            for i,j in match:
                swapped[i],swapped[j] = swapped[j],swapped[i]
            assert list(pairs(swapped))==match
            for i,j in match:
                presentation = challenge(xs,i,j)
                assert presentation==challenge(swapped,i,j)
                difference = abs(margin(*presentation))
                n += 1
                if difference:
                    seen[sheet] += 1
                    assigned += 1
                forms.append(dict(variant=variant,locus=k,sheet=sheet,i=i+1,j=j+1,
                                  absolute_gap=str(difference)))
        info[variant] = dict(eligible=n,tied=n-assigned,by_sheet=dict(seen),
                             **power(assigned))
        info[variant]['ok'] = (info[variant]['enough'] and set(seen)=={'I1','J1','K1','L1'})
    return info, forms


def run(where,verbose=True):
    check_inputs()
    if not __debug__:
        raise RuntimeError('Use assertions.')
    assert dist('kitten','sitting')==Fraction(3,7) and dist('x','x')==0
    assert power(40)['reject_even_from']==27 and power(40)['reject_strong_through']==23
    control, trials = synthetic()
    if verbose:
        print(control,flush=True)
    report = dict(synthetic=control,timm=timm(),proceed=False)
    save_csv(where/'sim160.csv',trials)
    if control['ok']:
        info, forms = feasibility()
        report['capacity'] = info
        save_csv(where/'blind160.csv',forms)
        report['proceed'] = all(v['ok'] for v in info.values())
    save_json(where/'control160.json',report)
    return report


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, default=RESULT)
    print(run(p.parse_args().out))

"""Fixed-margin tests for two positional variants in IVTFF ASCII."""
from collections import defaultdict
from functools import lru_cache
from math import comb, fsum, prod
from itertools import product

from corpus import check, shape


@lru_cache(maxsize=2048)
def hyper(a, b, m):
    """Integer weights for u of m successes in the first a slots."""
    return tuple(comb(a, i) * comb(b, m-i) if 0 <= m-i <= b else 0
                 for i in range(min(m, a)+1))


def tail_p(rows):
    # In every stratum n=a+b slots have a fixed m=u+v successes.
    # The weighted difference is sum(u - a*m/n) / sum(ab/n).
    # At fixed margins the one-sided count of sums >= observed is exact.
    coeff = [1]
    target = 0
    den = 1
    for a, b, u, v in rows:
        check(a > 0 and b > 0 and 0 <= u <= a and 0 <= v <= b, "Margins")
        m = u+v
        h = hyper(a, b, m)
        den *= comb(a+b, m)
        target += u
        new = [0] * (len(coeff)+len(h)-1)
        for j, w in enumerate(h):
            if w:
                for i, z in enumerate(coeff):
                    new[i+j] += w*z
        coeff = new
    check(sum(coeff) == den, "Convolution")
    return sum(coeff[target:]) / den


def enumerate_test():
    for rows in [[(2,3,2,1),(2,2,0,1)], [(1,1,1,0)]*4,
                 [(1,2,0,0),(2,3,2,3)], [(3,1,1,0),(1,4,1,0),(3,2,2,1)]]:
        arm = []
        for a,b,u,v in rows:
            arm.append([sum(x[:a]) for x in product([0,1], repeat=a+b) if sum(x)==u+v])
        total = prod(map(len, arm))
        hits = sum(sum(seq) >= sum(r[2] for r in rows) for seq in product(*arm))
        check(hits / total == tail_p(rows), "Exact tail failed")
    check(tail_p([(1,1,1,0)]*4)==1/16, "Paired sign case")


def margins(cells, test):
    target = "y" if test == "Y" else "qo"
    return [(len(a), len(b), sum(s.prefix==target for s in a),
             sum(s.prefix==target for s in b)) for a,b in cells.values()]


def detail(keys, rows):
    if not rows:
        return dict(diff=None, p=None, targets_a=0, targets_b=0)
    weights = [a*b/(a+b) for a,b,u,v in rows]
    delta = [(b*u-a*v)/(a+b) for a,b,u,v in rows]
    w = fsum(weights)
    wa = fsum(b*u/(a+b) for a,b,u,v in rows)
    wb = fsum(a*v/(a+b) for a,b,u,v in rows)
    q = dict(targets_a=sum(r[2] for r in rows), targets_b=sum(r[3] for r in rows),
             rate_a=round(wa/w,9), rate_b=round(wb/w,9), weight=round(w,9),
             diff=round(fsum(delta)/w,9), p=float(f"{tail_p(rows):.10g}"))
    for name, j in (("quire",0), ("tail",1)):
        by = defaultdict(list)
        for k, t in zip(keys, zip(weights,delta)):
            by[k[j]].append(t)
        sub = {}
        for key, parts in sorted(by.items()):
            den = fsum(t[0] for t in parts)
            num = fsum(t[1] for t in parts)
            sub[key] = {"within":round(num/den,9),
                        "without":round((fsum(delta)-num)/(w-den),9)
                        if w-den>1e-10 else None}
        q[name] = sub
        q["min_without_"+name] = min([r["without"] for r in sub.values()
                                       if r["without"] is not None], default=None)
    q["positive"] = sum(r["within"]>0 for r in q["quire"].values())
    q["negative"] = sum(r["within"]<0 for r in q["quire"].values())
    return q


def decide(info, d):
    return bool(info["restarts"]>=35 and info["tails"]>=15 and info["quires"]>=6
                and d["diff"]>=.15 and d["p"]<=.01 and d["min_without_quire"]>0
                and d["min_without_tail"]>0 and d["positive"]>=4
                and d["positive"]>d["negative"])


def result(cells, test, primary=False):
    info = shape(cells, test)
    d = detail(list(cells), margins(cells,test))
    if primary:
        d["pass"] = decide(info,d)
    else:
        d.pop("p",None)
        d.pop("tail",None)
        d.pop("quire",None)
        d.pop("min_without_quire",None)
        d.pop("min_without_tail",None)
        d.pop("positive",None)
        d.pop("negative",None)
    return {**info,**d}

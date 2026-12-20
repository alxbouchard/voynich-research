"""Local calibration. No scoring of historical choices on the evaluation set."""
from collections import Counter, defaultdict
from itertools import accumulate
from math import fsum, log2
from pathlib import Path
import argparse
import bisect
import random

from corpus import FILES, check, dump, records, shape, sites, strata, table
from matched import detail, decide, enumerate_test
from locate import examples, masked_choices, one, summary

REPS = 1000
BASE = 11261220731
FAMILIES = ("heterogeneous","sheet","reverse","moderate","strong")
LOCATIONS = ("B","L","H","mixed","moderate","D")


def seed(ed, test, i):
    return BASE+10000*list(FILES).index(ed)+100*("Y","Q","location").index(test)+i


def basic_tests():
    enumerate_test()
    # Twins with two different hidden answers give the exact same inputs.
    w = ("ny","ykol","qotol","scho","chey")
    for sep in (("D",".",".","."),(".",".",".","D")):
        x = masked_choices(w,tuple("." if e=="D" else e for e in sep))
        check(x==masked_choices(w,(".",)*4), "Mask leaks")
        check(tuple(r[0] for r in x)==(1,2,3,4),"Allowed edges")
    check(not masked_choices(("ny","kol","tain"),(".",".")),"Bare")
    check(not masked_choices(("ny","okol?","scho"),(".",".")),"Unknown")
    check(not masked_choices(("ny","okol","scho"),(".",",")),"Comma")
    check(len(masked_choices(("ny","okol","scho"),(".",".")))==2, "Lookalike")
    check(len(masked_choices(("ny","okol","kol"),(".",".")))==1, "Trivial")


def centered(rng, keys):
    return {k:rng.random()-.5 for k in sorted(set(keys))}


def fake_variants(rng, keys, design, test, mechanism):
    """Plant a new ASCII choice, discarding all original y/o/qo outcomes."""
    rd = centered(rng, (k[1] for k in keys))
    qd = centered(rng, (k[0] for k in keys))
    sd = centered(rng, (sh for cell in design for arm in cell for sh in arm))
    move = {"reverse":-.40, "strong":.40, "moderate":.15}.get(mechanism,0)
    rows = []
    for key, arms in zip(keys, design):
        # Same basic probability on both sides in each stratum.
        base = (.29+.12*rd[key[1]]+.10*qd[key[0]]
                +(.04 if key[-1]=="Y" else -.04)+.02*(rng.random()-.5))
        check(.129999 <= base <= .450001, "Base rate")
        totals = []
        for side, arm in enumerate(arms):
            u = 0
            for sheet in arm:
                prob = base + (max(move,0) if not side else max(-move,0))
                if mechanism=="sheet":
                    prob += .24*sd[sheet]
                check(0<=prob<=1, "Probability")
                hit = rng.random() < prob
                if test=="Y":
                    w = ("y" if hit else "o")+key[1]
                    u += int(w.startswith("y"))
                else:
                    w = ("qo" if hit else ("y" if rng.random()<.4 else "o"))+key[1]
                    u += int(w.startswith("qo"))
            totals.append(u)
        rows.append((len(arms[0]),len(arms[1]),*totals))
    return rows


def checks_variants(lines, ed, test, out):
    groups = strata(sites(lines,test,masked=True),test)
    info = shape(groups,test)
    # Only the stratum keys, arm counts and sheet indices are used as templates.
    keys = list(groups)
    design = [tuple(tuple(s.line.sheet for s in arm) for arm in arms)
              for arms in groups.values()]
    cases, counts = [], {}
    for i, mechanism in enumerate(FAMILIES):
        sd = seed(ed,test,i)
        rng = random.Random(sd)
        success = 0
        for j in range(REPS):
            rows = fake_variants(rng,keys,design,test,mechanism)
            d = detail(keys, rows)
            take = int(decide(info,d))
            success += take
            cases.append(dict(mechanism=mechanism,rep=j+1,diff=d["diff"],p=d["p"],
                              positive=d["positive"],negative=d["negative"],
                              lo_quire=d["min_without_quire"],lo_R=d["min_without_tail"],
                              decision=take))
        counts[mechanism] = success
    table(out,ed+"_"+test+"_controls.csv",cases)
    return dict(design=info, occurrences=counts, seed0=seed(ed,test,0),
                gate=counts["strong"]>=800 and
                max(counts[k] for k in ("heterogeneous","sheet","reverse"))<=50)


def prepare(t):
    weights = {c:t.weights(c) for c in "BLHD"}
    weights["moderate"] = [a+b for a,b in zip(weights["B"],weights["D"])]
    totals = {c:sum(w) for c,w in weights.items()}
    cum = {c:list(accumulate(w)) for c,w in weights.items()}
    top = {c:w.index(max(w)) for c,w in weights.items()}
    cache = []
    for i in range(len(t.choices)):
        gain = tuple(log2(weights["D"][i]*totals[c]/(weights[c][i]*totals["D"]))
                     for c in "BLH")
        cache.append((*gain,int(i==top["D"])-int(i==top["B"])))
    return cum, cache


def checks_positions(lines, ed, out):
    pilot = list(examples(lines,True))
    design = sorted(Counter(t.q for t in examples(lines,False)).items())
    n = sum(k for _,k in design)
    pool = [prepare(t) for t in pilot]
    cases, counts = [], {}
    for i,mechanism in enumerate(LOCATIONS):
        rng = random.Random(seed(ed,"location",i))
        yes = 0
        for j in range(REPS):
            totals = [0.0,0.0,0.0]
            peak = [-1e9]*3
            lead = 0
            for _,m in design:
                src = rng.choice("BLH") if mechanism=="mixed" else mechanism
                b = l = h = 0.0
                for _ in range(m):
                    cum, values = rng.choice(pool)
                    c = cum[src]
                    pos = bisect.bisect_right(c,rng.randrange(c[-1]))
                    x,y,z,adv = values[pos]
                    b += x
                    l += y
                    h += z
                    lead += adv
                for u,score in enumerate((b,l,h)):
                    totals[u] += score
                    peak[u] = max(peak[u],score)
            gain = [x/n for x in totals]
            loo = min(x-y for x,y in zip(totals,peak))
            take = int(n>=200 and len(design)>=7 and min(gain)>=.02 and loo>0 and lead>0)
            yes += take
            cases.append(dict(mechanism=mechanism,rep=j+1,B=round(gain[0],8),
                              L=round(gain[1],8),H=round(gain[2],8),extra_hits=lead,
                              min_removed_bits=round(loo,8),decision=take))
        counts[mechanism] = yes
    table(out,ed+"_location_controls.csv",cases)
    return dict(design=dict(design),pilot=summary([one(t) for t in pilot]),
                occurrences=counts,seed0=seed(ed,"location",0),
                gate=counts["D"]>=800 and max(counts[k] for k in ("B","L","H","mixed"))<=50)


def run(data,out):
    basic_tests()
    out.mkdir(parents=True,exist_ok=True)
    results = {"series_per_arm":REPS}
    for ed in FILES:
        lines = records(data,ed)
        results[ed] = {}
        for test in ("Y","Q","location"):
            if test=="location":
                r = checks_positions(lines,ed,out)
            else:
                r = checks_variants(lines,ed,test,out)
            results[ed][test] = r
            print(ed, test, r["occurrences"], r["gate"],flush=True)
    results["open"] = {t:all(results[ed][t]["gate"] for ed in FILES)
                       for t in ("Y","Q","location")}
    dump(out,"controls.json",results)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("data",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    run(a.data,a.out)

"""Read the published registers directly with the standard library.

No import from the analysis. With data, audit.py also checks inclusion and
exclusion, annotation positions, prefixes and method weights from the raw text.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import comb, fsum, isclose, log2, prod
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
ED = ("ZL", "IT")
MODELS = ("B", "L", "H", "D", "uniform", "no_q", "no_ys")


def check(value, message):
    if not value:
        raise ValueError(message)


def same(x, y, name, atol=5.1e-10):
    check(isclose(float(x), float(y), abs_tol=atol, rel_tol=1e-11), (name, x, y))


def rows(path):
    with (RESULTS / path).open("r", encoding="ascii", newline="") as f:
        yield from csv.DictReader(f)


def obj(path):
    return json.loads((RESULTS / path).read_text(encoding="ascii"))


def integrity():
    lines = (ROOT / "MANIFEST.sha256").read_text("ascii").splitlines()
    seen = set()
    for line in lines:
        digest, key = line.split("  ", 1)
        path = ROOT / key
        check(key not in seen and path.resolve().is_relative_to(ROOT)
              and not path.is_symlink() and path.is_file(), key)
        seen.add(key)
        check(sha256(path.read_bytes()).hexdigest() == digest, key)
    actual = {x.relative_to(ROOT).as_posix() for x in ROOT.rglob("*")
              if x.is_file() and "__pycache__" not in x.parts and x != ROOT / "MANIFEST.sha256"}
    check(seen == actual, str(seen ^ actual))
    print(f"{len(seen)} matched digests. The manifest does not authenticate itself.")


def simulations(ed):
    n = 0
    for test in ("Y", "Q", "location", "three", "short"):
        if test == "three":
            name = "three/" + ed + "_controls.csv"
            expected = {k: d["fixed"] for k, d in obj("three/controls.json")[ed]["counts"].items()}
            group, rep = "scenario", "repetition"
        elif test == "short":
            name = "short/" + ed + "_controls.csv"
            expected = obj("short/controls.json")[ed]["counts"]
            group, rep = "scenario", "repetition"
        else:
            name = ed + "_" + test + "_controls.csv"
            expected = obj("controls.json")[ed][test]["occurrences"]
            group, rep = "mechanism", "rep"
        cases = defaultdict(dict)
        for r in rows(name):
            k = int(r[rep])
            check(k not in cases[r[group]], "Repeated simulation")
            cases[r[group]][k] = int(r["decision"])
        check(set(cases) == set(expected), name)
        for key, outcomes in cases.items():
            check(set(outcomes) == set(range(1, 1001)) and set(outcomes.values()) <= {0, 1}, key)
            count = sum(outcomes.values())
            check(count == expected[key], (name, key))
            if key in ("strong", "D"):
                check(count >= 800, "Positive control")
            elif key != "moderate":
                check(count <= 50, "Specificity control")
            n += len(outcomes)
    return n


def variants(ed, test):
    """Enumerate selections of arm A from fixed targets, not targets from A/B."""
    if test == "short":
        report = obj("short/observed.json")[ed]["primary"]
        root = "short/" + ed
        arm_a, arm_b, target = "D", "M", {"d", "y", "s"}
    else:
        report = obj("observed/" + test + ".json")[ed]["primary"]
        root = "observed/" + ed + "_" + test
        arm_a, arm_b, target = ("D", "M", {"y"}) if test == "Y" else ("L", "D", {"qo"})
    obs = defaultdict(lambda: defaultdict(list))
    unique = set()
    for r in rows(root + "_members.csv"):
        check(r["id"] not in unique and r["position"] in (arm_a, arm_b), r["id"])
        unique.add(r["id"])
        obs[r["stratum"]][r["position"]].append(int(r["prefix"] in target))
    weights, high, low = [], [], []
    distribution = {0: F(1)}
    total_u = 0
    qsum = defaultdict(F)
    for r in rows(root + "_cells.csv"):
        pair = obs.pop(r["stratum"])
        x, y = pair[arm_a], pair[arm_b]
        a, b, u, v = len(x), len(y), sum(x), sum(y)
        check((a, b, u, v) == tuple(int(r[k]) for k in
              ("first", "second", "target_first", "target_second")), r["stratum"])
        total_u += u
        qsum[r["quire"]] += F(b*u-a*v, a+b)
        m, n = u + v, a + b
        weights.append(F(a*b, n))
        high.append(F(sum(i for i in x for _ in y), n))
        low.append(F(sum(i for _ in x for i in y), n))
        temp = defaultdict(F)
        for j in range(max(0, a-(n-m)), min(a, m)+1):
            chance = F(comb(m, j)*comb(n-m, a-j), comb(n, a))
            for k, p in distribution.items():
                temp[j+k] += chance*p
        distribution = temp
    check(not obs and sum(distribution.values()) == 1, "Incomplete strata")
    exact = sum(x for k, x in distribution.items() if k >= total_u)
    for val, key in ((sum(high), "rate_a"), (sum(low), "rate_b"), (sum(high)-sum(low), "diff")):
        same(val/sum(weights), report[key], ed+test+key)
    check(float(f"{float(exact):.10g}") == report["p"], "Exact one-sided probability")
    check(len(unique) == report["restarts"] + report["comparison"], "Site total")
    require_pos = sum(v > 0 for v in qsum.values())
    require_neg = sum(v < 0 for v in qsum.values())
    check((require_pos, require_neg) == (report["positive"], report["negative"]), "Signs")
    if test == "short":
        check((require_pos, require_neg, len(qsum)) == (5, 0, 9), "Sheet-stratified signs")
    print(f"{ed} {test}  n={len(unique)}  delta={report['diff']:.6f}  p={float(exact):.8g}")
    return len(unique)


def positions(ed):
    pools = defaultdict(dict)
    for c in rows("observed/" + ed + "_candidates.csv"):
        group = pools[c["locus"]]
        j = int(c["after"])
        check(j not in group, "Duplicate blank")
        group[j] = c
    keys = {}
    for r in rows("observed/" + ed + "_lines.csv"):
        sub = pools.pop(r["locus"])
        truth, = [i for i, x in sub.items() if x["answer"] == "1"]
        check(len(sub) == int(r["candidates"]) >= 2 and truth == int(r["actual_after"]), "Answer")
        key = r["locus"], int(r["fields"]), truth, tuple(sorted(sub))
        pred = {}
        for m in MODELS:
            w = {i: int(x[m]) for i, x in sub.items()}
            best = min(w, key=lambda i: (-w[i], i))
            check(best == int(r[m + "_after"]) and min(w.values()) > 0, key)
            p = F(w[truth], sum(w.values()))
            same(p, r[m+"_prob"], m+" probability", 5.1e-12)
            credit = F(int(w[truth] == w[best]), sum(v == w[best] for v in w.values()))
            same(credit, r[m+"_credit"], m+" credit", 5.1e-12)
            pred[m] = (int(best == truth), p)
        keys[key] = pred
    check(not pools, "Unaccounted candidates")
    return keys


def score_positions(ed, keys, shared):
    doc = obj("observed/location.json")[ed]
    for bank, report in ((keys, doc["primary"]), (shared, doc["sensitivity"]["same_candidates"])):
        check(len(bank) == report["lines"], "Line count")
        for m in MODELS:
            wins = sum(keys[k][m][0] for k in bank)
            gain = fsum(log2(keys[k]["D"][1]/keys[k][m][1]) for k in bank)/len(bank)
            check(wins == report[m]["hits"], (m, "wins"))
            same(gain, report[m]["gain_D"], m+" gain")
        print(ed, len(bank), "lines", {m: report[m]["hits"] for m in "BLHD"})


def three(ed):
    data = obj("three/diagnostic.json")[ed]["base"]
    by_q = defaultdict(list)
    ranks = ("qo", "o", "y")
    for r in rows("three/" + ed + "_cells.csv"):
        choices = {p: [i for i, name in enumerate(ranks)
                       for _ in range(int(r[p+"_"+name]))] for p in "DML"}
        check(all(len(choices[p]) == len(r[p+"_loci"].split()) for p in choices), "Triplet sizes")
        factors = []
        for side in "ML":
            pairs = [(u > v)-(u < v) for u in choices["D"] for v in choices[side]]
            value = F(sum(pairs), len(pairs))
            same(value, r["a_"+side], "Pairwise rank")
            factors.append(1+F(3, 5)*value)
        by_q[r["quire"]].append(factors)

    def lower(pairs):
        return min(prod(col) for col in zip(*pairs))
    all_pairs = [pair for block in by_q.values() for pair in block]
    fixed = lower(all_pairs)
    quire = prod(lower(g) for g in by_q.values())
    flexible = prod(min(p) for p in all_pairs)
    for k, v in (("fixed", fixed), ("quire", quire), ("stratum", flexible)):
        same(v, data["score"][k], k)
    margins = [sum(p[j]-1 for q, block in by_q.items() if q != drop for p in block)
               for j in range(2) for drop in by_q]
    check(int(fixed >= 20 and min(margins) > 0) == data["score"]["decision"], "Decision")
    print(f"{ed} mixture  {len(all_pairs)} strata  lower bound={float(fixed):.5f}")


def run():
    keys, n, nsites = {}, 0, 0
    for ed in ED:
        n += simulations(ed)
        for test in ("Y", "Q", "short"):
            nsites += variants(ed, test)
        keys[ed] = positions(ed)
        three(ed)
    shared = set(keys["IT"]) & set(keys["ZL"])
    for ed in ED:
        score_positions(ed, keys[ed], shared)
    check(n == 60000 and nsites == 1091 and len(shared) == 104, "Unexpected audit totals")
    print(f"OK  {n} simulation rows  {nsites} matched entries (including overlaps)")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--tables-only", action="store_true", help="skip manifest verification")
    if not parser.parse_args().tables_only:
        integrity()
    run()

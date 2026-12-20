"""Contrôle numérique interne de la calibration du Round 9, Python 3.10+.

Après ouverture, exécuter python3 -I -B audit.py DOSSIER_ROUND_9.
L'import n'ouvre aucun fichier. audit_fold(fold, "weighted") vérifie un pli
anonyme. Le poids "count" utilise le seul compte conjoint. Le verdict
numérique n'atteste ni l'aveugle, ni l'invariance des entrées, ni la validité
historique. Les intervalles binomiaux portent sur les titres indépendants.
"""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from math import comb, lcm, sqrt
from pathlib import Path
import json
import re
import sys


FAMILIES = ("source", "exchange", "blocks", "pool", "formula", "planted")
VERSIONS = ("clean", "stress")
SIZES = (1, 1, 1, 1, 1, 3, 3, 4, 5, 7, 7, 8)
NCHOICES = sum(SIZES)
LCM = lcm(*SIZES)
DEN = 2 * len(SIZES) * LCM


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def _window(v):
    check(len(v) == 3 and all(type(x) is int for x in v), "Invalid masked window")
    return set(v)


def _winner(direct, crossed):
    return -1 if direct == crossed else int(crossed > direct)


def audit_fold(fold, weight="weighted"):
    """Return choice and literal vectors in the input query order."""
    check(weight in ("weighted", "count"), "Expected weighted or count")
    opens, ends, joint = Counter(), Counter(), Counter()
    n = len(fold["train"])
    for u, v in fold["train"]:
        a, b = _window(u), _window(v)
        opens.update(a)
        ends.update(b)
        joint.update(product(a, b))

    def association(i, j):
        c = joint[i, j]
        if weight == "count":
            return c
        x, y = opens[i], ends[j]
        # A zero joint count with both marginals present can be negative.
        return (1_000_000 * (n*c - x*y)) // ((x+4)*(y+4))

    def score(u, v):
        return sum(association(i, j) for i in u for j in v)

    choice, literal = [], []
    for query in fold["queries"]:
        a, b, x, y = map(_window, query)
        literal.append(_winner(len(a & x) + len(b & y), len(a & y) + len(b & x)))
        shared = (a | b) & (x | y)
        a, b, x, y = (w - shared for w in (a, b, x, y))
        choice.append(_winner(score(a, x) + score(b, y), score(a, y) + score(b, x)))
    return {"choice": choice, "literal": literal}


def _tail(groups, target):
    """Integer count and denominator of weighted fair flips reaching target.

    Each informative trial on a sheet of size n has weight LCM/n even if
    its neighbours abstained. Ties contribute the same constant to each
    possible assignment. Pool only independent flips of identical weight.
    """
    total = 1 << sum(groups.values())
    if target == 0:
        return total, total
    maximum = sum(w*m for w, m in groups.items())
    # By symmetry count <= maximum-target, or subtract the strict lower tail.
    mirror = maximum-target < target
    bound = maximum-target if mirror else target-1
    masses = {0: 1}
    for w, m in sorted(groups.items(), reverse=True):
        new = defaultdict(int)
        for k in range(min(m, bound//w) + 1):
            move, ways = k*w, comb(m, k)
            for v, count in masses.items():
                if v + move <= bound:
                    new[v+move] += ways * count
        masses = new
    small = sum(masses.values())
    return (small if mirror else total-small), total


def measure(prediction, bits, sheets):
    """Score one reading. Both the weighted score and its tail remain exact."""
    sizes = Counter(sheets)
    check(tuple(sorted(sizes.values())) == SIZES, "Invalid sheet sizes")
    check(len(bits) == len(prediction) == NCHOICES and
          all(type(b) is int and b in (0, 1) for b in bits) and
          all(type(y) is int and y in (-1, 0, 1) for y in prediction), "Invalid bits or choices")
    groups = Counter()
    hits = ties = observed = credit = 0
    for s, y, truth in zip(sheets, prediction, bits):
        w = LCM // sizes[s]
        if y == -1:
            ties += 1
            credit += w
        else:
            groups[w] += 1
            if y == truth:
                hits += 1
                observed += w
    numerator = 2*observed + credit
    high, possible = _tail(groups, observed)
    return dict(correct=hits, wrong=NCHOICES-hits-ties, abstain=ties,
                score_num=numerator, score=numerator/DEN,
                tail=[high, possible], alert=(20*high <= possible))


def _binomial(n, k, p, upper):
    indices = range(k, n+1) if upper else range(k+1)
    return sum(comb(n, i) * p**i * (1-p)**(n-i) for i in indices)


def _limit(n, k, lower, alpha):
    if (lower and k == 0) or (not lower and k == n):
        return k/n
    a, b = 0.0, 1.0
    for _ in range(60):
        mid = (a+b)/2
        mass = _binomial(n, k, mid, upper=lower)
        if (mass < alpha) == lower:
            a = mid
        else:
            b = mid
    return (a+b)/2


@lru_cache(maxsize=None)
def intervals(k, n=80):
    """Clopper-Pearson intervals by test inversion; one-sided limits separately."""
    if n == 0:
        return None
    return dict(n=n, detections=k, rate=k/n,
                two_sided_95=[_limit(n, k, True, .025), _limit(n, k, False, .025)],
                lower_95=_limit(n, k, True, .05), upper_95=_limit(n, k, False, .05))


def _criteria(family, k):
    # Compare the CP limits to the fixed targets with integer arithmetic:
    # P_{4/5}(X>=k) <= 1/20, or P_{1/20}(X<=k) <= 1/20.
    if family == "source":
        mass = sum(comb(80, i)*4**i for i in range(k, 81))
        return dict(count=k >= 64, lower_limit=20*mass <= 5**80)
    if family == "planted":
        return dict(count=k >= 76)
    mass = sum(comb(80, i)*19**(80-i) for i in range(k+1))
    return dict(count=k <= 4, upper_limit=20*mass <= 20**80)


def _unique(pairs):
    result = dict(pairs)
    check(len(pairs) == len(result), "Duplicate JSON field")
    return result


def _rows(path):
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line, object_pairs_hook=_unique)
            check(isinstance(row["id"], str) and row["id"], "Missing record ID")
            yield row


def _join(root):
    records = {}
    for row in _rows(root / "public/predictions.jsonl"):
        key = row["id"]
        check(key not in records, "Duplicate prediction ID")
        check(re.fullmatch("[0-9a-f]{64}", row["book_sha256"]), "Invalid input digest")
        records[key] = row
    check(len(records) == 960 and list(records) == sorted(records), "Unsorted or incomplete predictions")
    titles, seen = set(), set()
    for row in _rows(root / "opened/truth.jsonl"):
        key = row["id"]
        check(key in records, "Unknown or duplicated truth ID")
        pred = records.pop(key)
        truth = row["truth"]
        name, arm, version = (truth[k] for k in ("source_id", "family", "version"))
        check(type(name) in (str, int) and str(name) != "", "Invalid source ID")
        check(arm in FAMILIES and version in VERSIONS, "Unexpected case")
        slot = name, arm, version
        check(slot not in seen, "Reused title/family/version")
        seen.add(slot)
        titles.add(name)
        check(all(isinstance(x, str) and x for x in truth["sheets"]), "Invalid sheet names")
        yield slot, {k: measure(pred["response"][k], truth["bits"], truth["sheets"])
                     for k in ("choice", "literal")}
    check(not records and len(titles) == 80 and seen == set(product(titles, FAMILIES, VERSIONS)),
          "Incomplete matched evaluation")


def _summary(books, method):
    by_version = {}
    for v in VERSIONS:
        results = [b[v][method] for b in books]
        stats = {k: sum(r[k] for r in results) for k in ("correct", "wrong", "abstain")}
        by_version[v] = dict(**intervals(sum(r["alert"] for r in results)), **stats,
                             mean_score=sum(r["score_num"] for r in results)/(80*DEN))
    joint = sum(all(b[v][method]["alert"] for v in VERSIONS) for b in books)
    return dict(joint=intervals(joint), **by_version)


def _gains(books):
    values = [b["gain_num"] for b in books]
    n, scale = len(values), 2*DEN
    total = sum(values)
    wins, losses = sum(v > 0 for v in values), sum(v < 0 for v in values)
    variance = (n*sum(v*v for v in values)-total**2) / (n*n*(n-1)*scale**2)
    return dict(mean=total/(n*scale), exact=[total, n*scale], standard_error=sqrt(variance),
                wins=wins, losses=losses, ties=n-wins-losses,
                win_fraction_excluding_ties=intervals(wins, wins+losses))


def audit(root):
    detail = dict(_join(Path(root)))
    names = sorted({slot[0] for slot in detail}, key=str)
    families, failures = {}, []
    for arm in FAMILIES:
        books = []
        for name in names:
            b = {v: detail[name, arm, v] for v in VERSIONS}
            b["source_id"] = name
            b["gain_num"] = sum(b[v]["choice"]["score_num"]-b[v]["literal"]["score_num"]
                                for v in VERSIONS)
            books.append(b)
        choice, baseline = _summary(books, "choice"), _summary(books, "literal")
        gain = _gains(books)
        criteria = _criteria(arm, choice["joint"]["detections"])
        if arm == "source":
            criteria["gain"] = gain["exact"][0] > 0
        failures.extend(arm+"."+rule for rule, passed in criteria.items() if not passed)
        families[arm] = dict(choice=choice, literal=baseline, gain=gain, criteria=criteria,
                             titles=books)
    return dict(numerical_passed=not failures, failures=failures, families=families,
                score_den=DEN, gain_den=2*DEN, mechanical_checks="not assessed")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 -I -B audit.py ROUND_9")
    try:
        print(json.dumps(audit(sys.argv[1]), allow_nan=False, separators=(",", ":")))
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError) as exc:
        raise SystemExit("Audit rejected: " + str(exc))

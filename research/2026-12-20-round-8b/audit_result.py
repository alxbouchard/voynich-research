"""Recount the released results with exact fractions, independently of the scorer.

Use only the frozen original inventory, released per-pair records and 800
masked edition scores. No optimization, manuscript input or new selection.
"""
from collections import defaultdict
import csv
from fractions import Fraction as F
import io
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
R8 = BASE.parent / "2026-12-20-round-8"
ARMS = ("first", "independent", "formula", "last")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def tokens(word):
    word = re.sub(r"^(?:qo|o)(?=[ktl][a-z])", "", word)
    return re.findall(r"c[tkpf]h|[cs]h|i{2,3}|e{2,3}|[a-z]", word)


def similarity(a, b):
    x, y = tokens(a), tokens(b)
    if x == y:
        return F()
    shortest = min(len(x), len(y))
    first_diff = next((i for i, (s, t) in enumerate(zip(x, y)) if s != t), shortest)
    return F(first_diff, shortest)


def average(xs):
    return sum(xs, F()) / len(xs)


def recount(actual):
    sites = {}
    wanted = set()
    with (R8 / "inventory.csv").open(encoding="utf8", newline="") as f:
        for r in csv.DictReader(f):
            if r["exemple_etude_107"]:
                continue
            a, b = r["ligne_1"], r["ligne_2"]
            sites[a] = r["bifolio_1"]
            sites[b] = r["bifolio_2"]
            for e in ("ZL", "IT"):
                wanted.add((r["triplet"], *sorted((a, b)), e))
    check(len(wanted) == 86, "Expected 43 pairs with two readings")
    counted = []
    for triple, a, b, edition, x, y, s, t, left, right, delta in actual["details"]:
        key = triple, *sorted((a, b)), edition
        check(key in wanted, "Duplicate or extra window")
        wanted.remove(key)
        l, r = similarity(x, y), similarity(s, t)
        for exact, stored in ((l, left), (r, right), (l - r, delta)):
            check(abs(float(exact) - stored) < 1e-12, "Neighbor mismatch")
        counted.append((triple, a, b, edition, x, y, s, t, l, r, l-r))
    check(not wanted, "Missing window")
    series = {}
    omissions = sorted({s[0] for s in sites.values()})
    check(omissions == sorted(actual["omissions"]), "Unexpected omitted quire")
    for q in ["all", *omissions]:
        record = actual["full"] if q == "all" else actual["omissions"][q]
        keep = [r for r in counted if q not in (sites[r[1]][0], sites[r[2]][0])]
        lines = {s for r in keep for s in r[1:3]}
        sheets = {sites[s] for s in lines}
        groups = defaultdict(list)
        for row in keep:
            groups[row[0], row[3]].append(row[-1])
        scores = {e.lower(): average([average(g) for (_, ed), g in groups.items() if ed == e])
                  for e in ("ZL", "IT")}
        n, t, b = len(keep) // 2, len(groups) // 2, len(sheets)
        check((n, t, len(lines), b) == tuple(record[k] for k in ("pairs", "types", "lines", "sheets")),
              "Support disagreement")
        support = n >= 20 and t >= 15 and b >= 8
        check(support == record["adequate"], "Adequacy disagreement")
        for ed, rational in scores.items():
            check(round(float(rational), 12) == record[ed], "Full or omission score mismatch")
        check(min(record["zl"], record["it"]) == record["S"], "Minimum")
        series[q] = dict(zl_fraction=str(scores["zl"]), it_fraction=str(scores["it"]),
                         pairs=n, types=t, sheets=b, lines=len(lines), adequate=support,
                         zl=record["zl"], it=record["it"], S=record["S"])
    return series, counted


def interval(values):
    ordered = sorted(F(str(v)) for v in values)
    check(len(ordered) == 200, "Wrong family size")
    return tuple(ordered[i] * (1-f) + ordered[i+1] * f
                 for i, f in ((4, F(39, 40)), (194, F(1, 40))))


def verify_quantiles(gate):
    plan = json.loads((BASE / "blind/plan-ouvert.json").read_bytes())
    rows = {r["id"]: r for r in map(json.loads, (BASE / "blind/predictions.jsonl").read_bytes().splitlines())}
    out = {}
    for arm in ARMS:
        scores = [rows[r["id"]] for r in plan["rows"] if r["mechanism"] == arm]
        bounds = {e: interval([r[e] for r in scores]) for e in ("zl", "it", "S")}
        out[arm] = bounds
        for e, (lo, hi) in bounds.items():
            rule = gate["families"][arm]["score"][e]
            check(abs(rule["low"] - float(lo)) < 1e-12 and abs(rule["high"] - float(hi)) < 1e-12,
                  "Quantile mismatch")
    return out


def review_result(actual, gate, lock):
    check(gate["passed"] and actual["scored"], "No approved historical comparison")
    series, _ = recount(actual)
    bounds = verify_quantiles(gate)
    full = series["all"]
    compatible = [m for m in ARMS if all(bounds[m][e][0] <= F(str(full[e])) <= bounds[m][e][1]
                                          for e in ("zl", "it"))]
    lower = all(F(str(full[e])) < bounds["first"][e][0] for e in ("zl", "it"))
    stable = all(v["adequate"] and v["S"] > 0 for k, v in series.items() if k != "all")
    check(stable == actual["positive_and_supported_after_omissions"], "Omission rule mismatch")
    check([m for m in compatible if m != "first"] == actual["within_competitors"]
          and actual["below_first"] == lower and actual["within_first"] == ("first" in compatible),
          "Model bands mismatch")
    if full["adequate"] and full["S"] > lock["threshold"] and "first" in compatible and stable:
        return "favours_first_in_this_benchmark"
    if full["adequate"] and lower and compatible:
        return "reject_this_setting"
    return "undecided"


def csv_bytes(header, rows):
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return s.getvalue().encode()


def tables(actual):
    results, cases = recount(actual)
    pair = {}
    for trip, a, b, ed, x, y, s, t, l, r, z in cases:
        pair.setdefault((trip, a, b), {})[ed] = (x, y, s, t, l, r, z)
    header = ["triple", "line1", "line2"]
    for e in ("ZL", "IT"):
        header.extend([e+"_"+k for k in ["left1", "left2", "right1", "right2",
                                          "left_similarity", "right_similarity", "delta"]])
    fields = list(results["all"])
    pair_file = csv_bytes(header, [[*k, *v["ZL"], *v["IT"]] for k, v in sorted(pair.items())])
    omit_file = csv_bytes(["retained_or_omitted", *fields], [[k, *v.values()] for k, v in results.items()])
    return {"pairs.csv": pair_file, "by_quire.csv": omit_file}


if __name__ == "__main__":
    verdict = json.loads((BASE / "results/verdict.json").read_bytes())
    controls = json.loads((BASE / "results/controls.json").read_bytes())
    threshold = json.loads((BASE / "threshold.json").read_bytes())
    check(review_result(verdict, controls, threshold) == verdict["decision"], "Verdict mismatch")
    for file, content in tables(verdict).items():
        check((BASE / "results" / file).read_bytes() == content, file)
    print("Exact recount confirmed, 43 pairs, 2 readings, all 7 omissions,", verdict["decision"])

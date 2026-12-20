"""Evaluate the committed R8 predictions. Read the manuscript score only if authorized.

All numerical rules are specified in PROTOCOL.md and FREEZE.md.
Python 3.10+, no network, no additional packages.
"""
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import median
import argparse

import develop
import generate
import keeper
from prepare import read_raw
import score

HERE = Path(__file__).resolve().parent
METHODS = generate.FAMILIES
KEYS = ("zl", "it", "S")


def quantile(values, p):
    v = sorted(values)
    position = (len(v)-1)*p
    low = int(position)
    if low == len(v)-1:
        return v[low]
    return v[low] + (v[low+1] - v[low]) * (position-low)


def wilson(k, n):
    z = 1.959963984540054
    prop = k/n
    scale = 1.0 + z*z/n
    center = (prop + z*z/(2*n)) / scale
    radius = z / scale * math.sqrt(prop*(1-prop)/n + z*z/(4*n*n))
    return [max(0., center-radius), min(1., center+radius)]


def summarize(rows):
    return {key: {"low": quantile([r[key] for r in rows], .025),
                  "median": median(r[key] for r in rows),
                  "high": quantile([r[key] for r in rows], .975)}
            for key in KEYS}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def group_threshold(path):
    rows = [json.loads(line) for line in (path / "books.jsonl").read_bytes().splitlines()]
    expected = {(m, i) for m in METHODS for i in range(100)}
    require(len(rows) == 400 and {(r["family"], r["rep"]) for r in rows} == expected,
            "Development pairing")
    groups = {m: [r for r in rows if r["family"] == m] for m in METHODS}
    require(all(not develop.comparable(rs)["problems"] for rs in groups.values()),
            "Development realism")
    order, boundary = develop.threshold(groups)
    saved = json.loads((path / "threshold.json").read_bytes())
    require((order, boundary) == (saved["order"], saved["threshold"]), "Lock mismatch")
    return saved


def verified(folder, data_folder):
    expected = (folder / "plan.sha256").read_text().strip()
    plan = keeper.parse_plan((folder / "blind/plan-ouvert.json").read_bytes(), expected)
    known_seeds = {develop.seed_for(phase, i) for phase, n in
                   (("pilot", 32), ("development", 100)) for i in range(n)}
    require(not known_seeds.intersection(int(s, 16) for s in plan["seeds"]),
            "Cross-set seed reuse")
    payload = (folder / "blind/predictions.jsonl").read_bytes()
    receipt = json.loads((folder / "blind/manifeste.json").read_bytes())
    require(receipt["mode"] == "stream" and receipt["commitment"] == expected
            and receipt["count"] == 800, "Wrong receipt")
    require(sha256(payload).hexdigest() == receipt["predictions_sha256"],
            "Wrong predictions digest")
    require(sha256(keeper.line(receipt["sources"])).hexdigest() == receipt["bundle"],
            "Wrong bundle")
    require(receipt["sources"]["keeper_sha256"] ==
            sha256((folder / "keeper.py").read_bytes()).hexdigest(), "Keeper changed")
    for f in ("generate.py", "score.py", "verifier.py", "threshold.json", "profile.json"):
        if f == "profile.json":
            actual = generate.PROFILE_SHA256
        else:
            path = folder / "development" / f if f == "threshold.json" else folder / f
            actual = sha256(path.read_bytes()).hexdigest()
        require(receipt["sources"]["files"][f] == actual, "Source changed: " + f)
    lock = group_threshold(folder / "development")
    require(develop.shape_from_sources(data_folder) == lock["shape"], "Geometry changed")
    rows = [json.loads(r) for r in payload.splitlines()]
    require(keeper.canonical_answers(rows, plan) == payload, "Noncanonical predictions")
    lookup = {r["id"]: r for r in rows}
    groups = {m: [] for m in METHODS}
    for item in plan["rows"]:
        record = lookup[item["id"]]
        require(record["S"] == min(record["zl"], record["it"]),
                "Wrong book score")
        adequate = record["pairs"] >= 20 and record["types"] >= 15 and record["sheets"] >= 8
        require(bool(record["adequate"]) == adequate, "Different sample rule")
        require(record["prediction"] == (adequate and record["S"] > lock["threshold"]),
                "Different decision rule")
        groups[item["mechanism"]].append(dict(record, rep=item["rep"]))
    for group in groups.values():
        group.sort(key=lambda r: r["rep"])
        require([r["rep"] for r in group] == list(range(200)), "Pairing")
    return lock, groups


def decide(groups):
    report = {}
    problems = []
    for m in METHODS:
        rows = groups[m]
        require(len(rows) == 200, "Wrong family size")
        counts = sum(r["prediction"] for r in rows)
        realism = develop.comparable(rows)
        stats = summarize(rows)
        if realism["problems"]:
            problems.append(m + "_realism")
        if m == "first" and counts < 160:
            problems.append("low_sensitivity")
        if m != "first" and counts > 10:
            problems.append(m + "_false_positives")
        if m == "first" and min(stats[e]["median"] for e in ("zl", "it")) <= 0:
            problems.append("first_direction")
        if m == "last" and max(stats[e]["median"] for e in ("zl", "it")) >= 0:
            problems.append("last_direction")
        report[m] = dict(positive=counts, n=len(rows), proportion=counts/len(rows),
                         wilson95=wilson(counts, len(rows)), score=stats,
                         realism=realism, secondary={key: median(r[key] for r in rows)
                            for key in ("a_multi", "b_multi", "lines", "same_hand",
                                        "a_conc2", "a_conc3", "b_conc2", "b_conc3")})
    return dict(passed=not problems, reasons=problems, families=report)


def compatible(scores, ranges):
    return all(ranges[e]["low"] <= scores[e] <= ranges[e]["high"] for e in ("zl", "it"))


def classify(stats, threshold, manuscript, omissions):
    positive = stats["first"]["score"]
    other = [m for m in METHODS[1:] if compatible(manuscript, stats[m]["score"])]
    below = all(manuscript[e] < positive[e]["low"] for e in ("zl", "it"))
    stable = all(x["adequate"] and x["S"] > 0 for x in omissions.values())
    adequate = bool(manuscript["adequate"])
    if adequate and manuscript["S"] > threshold and compatible(manuscript, positive) and stable:
        label = "favours_first_in_this_benchmark"
    elif adequate and below and other:
        label = "reject_this_setting"
    else:
        label = "undecided"
    return dict(decision=label, within_first=compatible(manuscript, positive),
                below_first=below, within_competitors=other, positive_and_supported_after_omissions=stable)


def real_if_passed(gate, lock, data_folder):
    if not gate["passed"]:
        return {"scored": False, "decision": "stop_calibration"}
    readings = [[(s, h, loc, row) for loc, (s, h, row, _) in view.items()]
                for view in read_raw(data_folder)]
    require([score.shape(v) for v in readings] == lock["shape"], "Layout mismatch")
    details = []
    result = score.assess(readings, evaluate=True, detail=details)
    require((result["pairs"], result["types"], result["lines"], result["sheets"]) ==
            (43, 33, 61, 17), "Different historical inventory")
    pages = {loc: s[0] for s, _, loc, _ in readings[0]}
    quires = sorted({pages[r[j]] for r in details for j in (1, 2)})
    omissions = {}
    for q in quires:
        subset = [[row for row in ed if row[0][0] != q] for ed in readings]
        omissions[q] = score.assess(subset, evaluate=True)
    verdict = classify(gate["families"], lock["threshold"], result, omissions)
    return dict(scored=True, full=result, omissions=omissions,
                detail_columns=["triple", "line1", "line2", "edition",
                                "L1", "L2", "R1", "R2", "left", "right", "delta"],
                details=details, **verdict)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--data", type=Path, default=HERE.parents[1] / "voynich_20261028/data")
    args = p.parse_args()
    args.out.mkdir()
    lock, groups = verified(HERE, args.data)
    gate = decide(groups)
    develop.save(args.out / "controls.json", gate)
    print("Decision on controls", gate["passed"], gate["reasons"])
    for k,v in gate["families"].items():
        print(k, v["positive"], v["n"], v["wilson95"], v["score"]["S"])
    result = real_if_passed(gate, lock, args.data)
    develop.save(args.out / "verdict.json", result)
    print("Manuscript", result["scored"], result["decision"])
    if result["scored"]:
        print(result["full"])


if __name__ == "__main__":
    main()

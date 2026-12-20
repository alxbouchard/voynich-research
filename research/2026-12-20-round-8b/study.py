"""Round 8b, the sole prospective re-evaluation of a physical writing hypothesis.

Uses the public programs of the first round without patching them. In particular
the original report, its old cutoff and its failed decision remain immutable.
"""
from pathlib import Path
import argparse
import csv
from decimal import Decimal, ROUND_HALF_EVEN
from hashlib import sha256
import io
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "2026-12-20-round-8"
DATA = HERE.parents[1] / "voynich_20261028/data"
OLD_MANIFEST = "ae1b62b275d751ff0a0fb83dcb2c9b89b6db33dc38bcf7f21b945829e2ab5725"
PLAN = "8c7cc2e784632eb7ec1ab0497523d4f65ac9ee2a43667930ec5aba192ce37c73"
PROTOCOL = "9ad96b6cea41df26e8d8e8bf0e1482f5c2ddeadc799ad291802389ccfa59566b"
NEW = Decimal("0.077346743295")
OLD = Decimal("0.035294117647")
METHODS = ("first", "independent", "formula", "last")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return sha256(raw).hexdigest()


def fixed_file(path, checksum):
    require(path.is_file() and not path.is_symlink(), f"Missing or linked file {path.name}")
    raw = path.read_bytes()
    require(digest(raw) == checksum, "Unexpected bytes in " + path.name)
    return raw


def check_frozen():
    original = fixed_file(ORIGINAL / "MANIFEST.sha256", OLD_MANIFEST)
    wanted = {"generate.py", "keeper.py", "score.py", "verifier.py", "decide.py", "inventory.py",
              "prepare.py", "develop.py", "blind/predictions.jsonl", "blind/plan-ouvert.json",
              "development/threshold.json", "development/bundle.json", "inventory.csv"}
    for line in original.decode("utf8").splitlines():
        h, rel = line.split("  ", 1)
        if rel in wanted:
            fixed_file(ORIGINAL / rel, h)
            wanted.remove(rel)
    require(not wanted, "Missing entry in original manifest")
    require((HERE / "plan.sha256").read_text().strip() == PLAN, "Plan commitment")
    fixed_file(HERE / "PROTOCOL.md", PROTOCOL)


check_frozen()
sys.path.insert(0, str(ORIGINAL))
import decide
import develop
import keeper


def dump(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                       indent=2) + "\n").encode()


def old_plan():
    return json.loads((ORIGINAL / "blind/plan-ouvert.json").read_bytes())


def midpoint(high_control, low_positive):
    require(low_positive > high_control, "No gap in old sample")
    return ((high_control + low_positive) / 2).quantize(Decimal("1e-12"), rounding=ROUND_HALF_EVEN)


def threshold():
    source = (ORIGINAL / "blind/predictions.jsonl").read_bytes()
    obs = {v["id"]: v for v in (json.loads(r, parse_float=Decimal) for r in source.splitlines())}
    grouped = {m: [] for m in METHODS}
    for r in old_plan()["rows"]:
        grouped[r["mechanism"]].append(obs.pop(r["id"])["S"])
    require(not obs and all(len(x) == 200 for x in grouped.values()), "Old sample")
    high = max(max(grouped[m]) for m in METHODS[1:])
    low = min(grouped["first"])
    cut = midpoint(high, low)
    prev = json.loads((ORIGINAL / "development/threshold.json").read_bytes(), parse_float=Decimal)
    require(cut == NEW and prev["threshold"] == OLD, "Unexpected cutoff")
    return dict(shape=prev["shape"], threshold=float(cut), comparison="strict_greater_than",
                original=float(OLD), old_max_control=float(high), old_min_positive=float(low),
                rule="midpoint_of_opened_round_8_extremes", n_development=800)


def make_bundle(profile, config):
    spec, _ = keeper.source_bundle(ORIGINAL / "generate.py", ORIGINAL / "score.py",
                                   [ORIGINAL / "verifier.py", profile, config])
    old = json.loads((ORIGINAL / "development/bundle.json").read_bytes())["sources"]
    old["files"]["threshold.json"] = digest(dump(threshold()))
    require(spec == old, "A component other than the threshold changed")
    return dict(sources=spec, bundle=digest(keeper.line(spec)))


def put_new(root, filename, data):
    with (root / filename).open("xb") as stream:
        stream.write(data)


def freeze(profile):
    put_new(HERE, "threshold.json", dump(threshold()))
    put_new(HERE, "bundle.json", dump(make_bundle(profile, HERE / "threshold.json")))


def check_novel(plan):
    old = old_plan()
    previous = set(old["seeds"]) | {r["id"] for r in old["rows"]}
    for phase, n in (("development", 100), ("pilot", 32)):
        previous.update(f"{develop.seed_for(phase, i):032x}" for i in range(n))
    new = set(plan["seeds"]) | {r["id"] for r in plan["rows"]}
    require(len(new) == 1000 and previous.isdisjoint(new), "Seed or ID reuse")


def sealed():
    b = HERE / "blind"
    lock = threshold()
    require((HERE / "threshold.json").read_bytes() == dump(lock), "Threshold mismatch")
    bundle = json.loads((HERE / "bundle.json").read_bytes())
    old = json.loads((ORIGINAL / "development/bundle.json").read_bytes())["sources"]
    old["files"]["threshold.json"] = digest(dump(lock))
    require(old == bundle["sources"] and digest(keeper.line(old)) == bundle["bundle"], "Source mismatch")
    receipt = json.loads((b / "manifeste.json").read_bytes())
    require(receipt["mode"] == "stream" and receipt["commitment"] == PLAN
            and receipt["count"] == 800 and receipt["bundle"] == bundle["bundle"]
            and receipt["sources"] == bundle["sources"], "Receipt mismatch")
    preds = fixed_file(b / "predictions.jsonl", receipt["predictions_sha256"])
    require(receipt["predictions_sha256"] == (b / "predictions.sha256").read_text().strip(),
            "Published prediction digest")
    plan = keeper.parse_plan((b / "plan-ouvert.json").read_bytes(), PLAN)
    check_novel(plan)
    rows = [json.loads(line) for line in preds.splitlines()]
    require(keeper.canonical_answers(rows, plan) == preds, "Invalid prediction file")
    obs = {r["id"]: r for r in rows}
    groups = {m: [] for m in METHODS}
    for job in plan["rows"]:
        r = obs.pop(job["id"])
        require(r["S"] == min(r["zl"], r["it"]), "Score mismatch")
        good = r["pairs"] >= 20 and r["types"] >= 15 and r["sheets"] >= 8
        require(r["adequate"] == int(good), "Support mismatch")
        require(r["prediction"] == (good and r["S"] > lock["threshold"]), "Flag mismatch")
        require((r["a_tokens"], r["b_tokens"]) == (22579, 22797), "Size mismatch")
        groups[job["mechanism"]].append(dict(r, rep=job["rep"]))
    require(not obs, "Unassigned IDs")
    for rows in groups.values():
        rows.sort(key=lambda r: r["rep"])
        require([r["rep"] for r in rows] == list(range(200)), "Bad pairing")
    return groups, receipt, lock


def summary(groups):
    result, matched = {}, {}
    for name, cut in (("previous", OLD), ("new", NEW)):
        sets = {m: {r["rep"] for r in g if r["adequate"] and Decimal(str(r["S"])) > cut}
                for m, g in groups.items()}
        x, y = sets["independent"], sets["formula"]
        result[name] = dict(threshold=float(cut), alerts={m: len(v) for m, v in sets.items()},
                            paired=dict(both=len(x & y), independent_only=len(x - y),
                                        formula_only=len(y - x), neither=200 - len(x | y)))
        matched[name] = sets
    result["changes"] = {m: dict(removed=len(matched["previous"][m] - matched["new"][m]),
                                 added=len(matched["new"][m] - matched["previous"][m]))
                         for m in METHODS}
    result["observed_ranges"] = {m: [min(r["S"] for r in g), max(r["S"] for r in g)]
                                 for m, g in groups.items()}
    return result


def scores(groups):
    buf = io.StringIO()
    keys = "rep method id zl it S adequate prediction previous pairs types lines sheets".split()
    w = csv.DictWriter(buf, fieldnames=keys, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for rep in range(200):
        for method in METHODS:
            r = groups[method][rep]
            w.writerow(dict(r, method=method, previous=bool(r["adequate"] and r["S"] > float(OLD))))
    return buf.getvalue().encode()


def compare_checks(gate, audit):
    require(gate["passed"] == audit["passed"], "Audit disagrees on decision")
    require({m: gate["families"][m]["positive"] for m in METHODS} == audit["counts"],
            "Audit disagrees on flags")
    for method in METHODS:
        r = gate["families"][method]
        reference = audit["medians"][method]
        for key, value in r["realism"]["medians"].items():
            require(abs(reference[key] - value) < 1e-10, "Diagnostic mismatch " + key)
        for key in ("zl", "it", "S"):
            require(abs(reference[key] - r["score"][key]["median"]) < 1e-10, "Median mismatch")
        require(all(abs(a-b) < 1e-10 for a, b in zip(r["wilson95"], audit["wilson95"][method])),
                "Interval mismatch")
        require(audit["support"][method] == round(200*r["realism"]["support_rate"]),
                "Support mismatch")


def review():
    groups, receipt, lock = sealed()
    gate = decide.decide(groups)
    independent = subprocess.check_output([sys.executable, "-I", "-B", str(HERE / "audit_blind.py"),
                                           str(ORIGINAL), str(HERE)])
    audit = json.loads(independent)
    compare_checks(gate, audit)
    stats = summary(groups)
    require(stats["new"]["alerts"] == audit["counts"], "Summary mismatch")
    outputs = {"controls.json": dump(gate), "audit.json": dump(audit),
               "comparison.json": dump(stats), "scores.csv": scores(groups)}
    return gate, receipt, lock, outputs


def transfer(data, out):
    gate, receipt, lock, outputs = review()
    require(develop.shape_from_sources(data) == lock["shape"], "Historical input shape mismatch")
    require(not out.exists(), "Output directory must be new")
    out.mkdir()
    for name, value in outputs.items():
        put_new(out, name, value)
    # The original function returns before measuring any historical similarity
    # when its original calibration requirements are not met.
    result = decide.real_if_passed(gate, lock, data)
    put_new(out, "verdict.json", dump(result))
    print("Flags", {m: gate["families"][m]["positive"] for m in METHODS}, "stop causes", gate["reasons"])
    print("Manuscript scored", result["scored"], "decision", result["decision"])


def main():
    if not __debug__:
        raise ValueError("Use normal assertions")
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["freeze", "check", "apply"])
    p.add_argument("--profile", type=Path)
    p.add_argument("--data", type=Path, default=DATA)
    args = p.parse_args()
    if args.action == "freeze":
        freeze(args.profile)
    elif args.action == "check":
        gate, _, _, _ = review()
        print("Eligible", gate["passed"], "reasons", gate["reasons"])
        print({m: gate["families"][m]["positive"] for m in METHODS})
    else:
        transfer(args.data, HERE / "results")


if __name__ == "__main__":
    main()

"""Audit arithmétique interne, sans relecture humaine ni accès aux livres.

Après ouverture seulement, lancer python3 -I -B audit_blind.py R8 R8_BIS
Les deux arguments sont les dossiers des expériences. Un verdict négatif est
un résultat valide. Une incohérence produit un statut non nul et aucun verdict.
Les taux et intervalles sont exprimés en proportions.
"""
import json
import re
import sys
from decimal import Decimal as D, ROUND_HALF_EVEN
from hashlib import sha256
from itertools import product
from math import sqrt
from pathlib import Path
from statistics import median, NormalDist


ARMS = ("first", "independent", "formula", "last")
UNIT = D("1e-12")
BOUNDS = dict(pairs=(28, 60), types=(21, 47), sheets=(11, 20), agreement=(".67", ".87"))
for side in ("a_", "b_"):
    for key, pair in dict(repeat=(158, 276), length=("4.5", "5.8"), pre=(".65", ".83"),
                          nl=(".25", ".55"), qo=(".12", ".24"), handgap=(".05", ".60")).items():
        BOUNDS[side + key] = pair


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def parse(data):
    def invalid(value):
        raise ValueError("Non-finite JSON value " + value)
    return json.loads(data, parse_float=D, parse_constant=invalid, object_pairs_hook=unique)


def digest(data):
    return sha256(data).hexdigest()


def token(value):
    require(isinstance(value, str) and re.fullmatch("[a-f0-9]{32}", value), "Invalid ID or seed")
    return value


def load(root, original):
    blind = root / "blind"
    plan_bytes = (blind / "plan-ouvert.json").read_bytes()
    raw = (blind / "predictions.jsonl").read_bytes()
    receipt = parse((blind / "manifeste.json").read_bytes())
    lock_bytes = (root / ("development/threshold.json" if original else "threshold.json")).read_bytes()
    lock = parse(lock_bytes)
    require(digest(plan_bytes) == receipt["commitment"] == (root / "plan.sha256").read_text().split()[0],
            "Plan commitment mismatch")
    require(digest(raw) == receipt["predictions_sha256"], "Predictions digest mismatch")
    require(receipt["count"] == 800 and re.fullmatch("[0-9a-f]{64}", receipt["inputs_sha256"]),
            "Invalid stream receipt")
    sources = receipt["sources"]
    bundle = json.dumps(sources, separators=(",", ":"), sort_keys=True) + "\n"
    require(digest(bundle.encode()) == receipt["bundle"], "Invalid bundle digest")
    files = sources["files"]
    require(digest(lock_bytes) == files["threshold.json"], "Threshold digest mismatch")
    require(len(lock["shape"]) == 2 and len(set(lock["shape"])) == 2 and
            all(re.fullmatch("[0-9a-f]{64}", x) for x in lock["shape"]), "Invalid shape")
    plan = parse(plan_bytes)
    seeds = set(map(token, plan["seeds"]))
    require(len(seeds) == len(plan["seeds"]) == 200, "Seed count or duplication")
    slots = {}
    for row in plan["rows"]:
        require(type(row["rep"]) is int, "Invalid rep")
        slots[token(row["id"])] = row["mechanism"], row["rep"]
    require(len(slots) == len(plan["rows"]) == 800 and
            set(slots.values()) == set(product(ARMS, range(200))), "Unbalanced or duplicate plan")
    records = {}
    for line in raw.splitlines():
        r = parse(line)
        slot = slots[token(r["id"])]
        require(slot not in records, "Duplicate prediction")
        for key in ("S", "zl", "it"):
            x = r[key]
            require(type(x) in (int, D) and -1 <= x <= 1 and D(x).quantize(UNIT) == x,
                    "Invalid score")
        require(r["S"] == min(r["zl"], r["it"]), "Incorrect S")
        for k in ("pairs", "types", "sheets", "lines", "a_tokens", "b_tokens", "a_multi", "b_multi",
                  "a_repeat", "b_repeat", "adequate"):
            require(type(r[k]) is int and r[k] >= 0, "Invalid count " + k)
        require(0 < r["types"] <= r["pairs"] and 2 <= r["sheets"] <= r["lines"] <= 2*r["pairs"],
                "Impossible support counts")
        require(r["adequate"] == (r["pairs"] >= 20 and r["types"] >= 15 and r["sheets"] >= 8),
                "Incorrect support flag")
        for k in BOUNDS:
            require(type(r[k]) in (int, D), "Missing or invalid diagnostic " + k)
        records[slot] = r
    require(len(records) == 800, "Missing predictions")
    return records, seeds, set(slots), lock, files


def wilson(n, total=200):
    z = NormalDist().inv_cdf(.975)
    half = z * sqrt(n*(total-n)/total + z*z/4)
    return [(n + z*z/2 + sign*half) / (total + z*z) for sign in (-1, 1)]


def audit(old, new):
    ref, used, prior_ids, previous, original_files = load(old, True)
    top = max(r["S"] for (f, _), r in ref.items() if f != "first")
    bottom = min(r["S"] for (f, _), r in ref.items() if f == "first")
    cutoff = ((D(top)+D(bottom))/2).quantize(UNIT, rounding=ROUND_HALF_EVEN)
    require(top < cutoff < bottom, "R8 scores do not separate at the midpoint")
    for phase, count in (("pilot", 32), ("development", 100)):
        used.update(digest(f"round8/{phase}/{i}".encode())[:32] for i in range(count))
    require(len(used) == 332, "Reused seed in reference lots")
    data, seeds, ids, lock, files = load(new, False)
    require(not (used & seeds or prior_ids & ids), "Seed or ID reused")
    require(lock["shape"] == previous["shape"] and lock["threshold"] == cutoff,
            "Changed shape or incorrect threshold")
    for name in ("score.py", "verifier.py", "generate.py", "profile.json"):
        require(files[name] == original_files[name], "Changed source digest " + name)
    require(len({(r["a_tokens"], r["b_tokens"]) for r in [*ref.values(), *data.values()]}) == 1,
            "Changed readable token counts")
    faults, counts, support, medians = [], {}, {}, {}
    for family in ARMS:
        books = [data[family, i] for i in range(200)]
        decisions = [bool(r["adequate"] and r["S"] > cutoff) for r in books]
        require(all(r["prediction"] is hit for r, hit in zip(books, decisions)),
                "Incorrect decision in " + family)
        counts[family] = sum(decisions)
        support[family] = sum(r["adequate"] for r in books)
        med = {k: median(D(r[k]) for r in books)
               for k in (*BOUNDS, "lines", "a_multi", "b_multi", "zl", "it", "S")}
        medians[family] = med
        for key, (lo, hi) in BOUNDS.items():
            if not D(lo) <= med[key] <= D(hi):
                faults.append(f"{family}.{key}")
        if support[family] < 180:
            faults.append(f"{family}.support")
        if ((family == "first" and min(med["zl"], med["it"]) <= 0) or
                (family == "last" and max(med["zl"], med["it"]) >= 0)):
            faults.append(f"{family}.direction")
        if (counts[family] < 160 if family == "first" else counts[family] > 10):
            faults.append(f"{family}.detections")
    return dict(passed=not faults, failures=faults, counts=counts, n=200, support=support,
                threshold=cutoff, reference_max_negative=top, reference_min_positive=bottom,
                rates={f: n/200 for f, n in counts.items()},
                wilson95={f: wilson(n) for f, n in counts.items()}, medians=medians)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: audit_blind.py R8 R8_BIS")
    try:
        print(json.dumps(audit(Path(sys.argv[1]), Path(sys.argv[2])), default=float,
                         sort_keys=True, allow_nan=False))
    except (OSError, ValueError, ArithmeticError, KeyError, TypeError, IndexError) as exc:
        raise SystemExit("Audit rejected: " + str(exc))

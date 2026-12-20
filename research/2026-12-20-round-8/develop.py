"""R8. Run diagnostics without consulting the outcome, then a single development set."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys

import generate
import score
from prepare import read_raw

HERE = Path(__file__).resolve().parent
LIMITS = dict(pairs=(28, 60), types=(21, 47), sheets=(11, 20),
              agreement=(.67, .87))
for edition in ("a", "b"):
    for key, interval in dict(repeat=(158, 276), length=(4.5, 5.8),
                              pre=(.65, .83), nl=(.25, .55), qo=(.12, .24),
                              handgap=(.05, .60)).items():
        LIMITS[edition + "_" + key] = interval


def shape_from_sources(directory):
    return [score.shape([(sheet, hand, loc, row)
                         for loc, (sheet, hand, row, _) in source.items()])
            for source in read_raw(directory)]


def comparable(rows):
    medians = {k: median(r[k] for r in rows) for k in LIMITS}
    problems = [k for k, (low, high) in LIMITS.items()
                if not low <= medians[k] <= high]
    rate = sum(r["adequate"] for r in rows) / len(rows)
    if rate < .90:
        problems.append("adequate")
    return dict(medians=medians, support_rate=rate, problems=problems)


def seed_for(phase, number):
    return int.from_bytes(sha256(f"round8/{phase}/{number}".encode()).digest()[:16], "big")


@lru_cache(maxsize=1)
def trained(file):
    return generate.fit(file)


def task(args):
    phase, number, mechanism, params, file, shapes = args
    rng = seed_for(phase, number)
    readings = generate.make(rng, mechanism, params, trained(file))
    if [score.shape(r) for r in readings] != shapes:
        raise ValueError("Layout mismatch")
    return dict(family=mechanism, rep=number,
                **score.assess(readings, evaluate=phase == "development"))


def threshold(groups):
    order = {m: sorted(r["S"] for r in groups[m])[96] for m in generate.FAMILIES[1:]}
    return order, max(0., *order.values())


def save(path, value):
    with Path(path).open("x", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, allow_nan=False,
                  indent=2, sort_keys=True)
        f.write("\n")


def run(phase, n, params, file, shape, workers):
    if phase == "development" and (params != generate.DEFAULTS or n != 100):
        raise ValueError("Fixed setting and n required for development")
    args = [(phase, i, family, params, file, shape)
            for i in range(n) for family in generate.FAMILIES]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(task, args))
    return results


def summaries(results):
    return {m: comparable([r for r in results if r["family"] == m])
            for m in generate.FAMILIES}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=["pilot", "development"])
    p.add_argument("output", type=Path, help="new output folder")
    p.add_argument("--settings", type=json.loads, default={})
    p.add_argument("--data", type=Path, default=HERE.parents[1] / "voynich_20261028/data")
    p.add_argument("--profile", type=Path, required=True)
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--n", type=int, default=12, help="pilot only")
    a = p.parse_args()
    if set(a.settings) - set(generate.DEFAULTS):
        raise ValueError("Unrecognized parameter")
    params = dict(generate.DEFAULTS, **a.settings)
    shapes = shape_from_sources(a.data)
    a.output.mkdir()
    n = 100 if a.stage == "development" else a.n
    save(a.output / "settings.json", dict(settings=params, n=n, shape=shapes,
                                           phase=a.stage))
    results = run(a.stage, n, params, a.profile, shapes, a.workers)
    with (a.output / "books.jsonl").open("x", encoding="ascii") as out:
        for row in results:
            out.write(json.dumps(row, sort_keys=True, allow_nan=False,
                                 separators=(",", ":")) + "\n")
    checks = summaries(results)
    save(a.output / "realism.json", checks)
    for mechanism, check in checks.items():
        print(mechanism, "support", check["support_rate"], check["problems"])
        print(" ".join(f"{k}={v:.4f}" for k, v in check["medians"].items()))
    if a.stage == "development":
        if any(c["problems"] for c in checks.values()):
            raise SystemExit("STOP. Calibration profiles are outside the locked support.")
        groups = {m: [r for r in results if r["family"] == m]
                  for m in generate.FAMILIES}
        order, boundary = threshold(groups)
        save(a.output / "threshold.json", dict(shape=shapes, order=order, threshold=boundary))
        print("threshold", boundary)


if __name__ == "__main__":
    main()

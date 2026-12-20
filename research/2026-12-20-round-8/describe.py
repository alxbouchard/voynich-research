"""Post-opening descriptions of the locked result. No fitting, no manuscript."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

DIR = Path(__file__).resolve().parent
GROUPS = ("first", "independent", "formula", "last")


def get(name):
    return json.loads((DIR / name).read_bytes())


def build(out):
    data = (DIR / "blind/predictions.jsonl").read_bytes()
    meta = get("blind/manifeste.json")
    plan = get("blind/plan-ouvert.json")
    assert sha256(data).hexdigest() == meta["predictions_sha256"]
    assert sha256((DIR / "blind/plan-ouvert.json").read_bytes()).hexdigest() == meta["commitment"]
    threshold = get("development/threshold.json")["threshold"]
    sealed = {r["id"]: r for r in map(json.loads, data.splitlines())}
    pairs = {(r["rep"], r["mechanism"]): sealed[r["id"]] for r in plan["rows"]}
    assert len(pairs) == 800 and all(r["prediction"] == (r["S"] > threshold and bool(r["adequate"]))
                                    for r in pairs.values())
    with (out / "scores.csv").open("x", encoding="utf-8", newline="") as f:
        columns = ["rep", "method", "id", "zl", "it", "S", "adequate",
                   "prediction", "pairs", "types", "lines", "sheets"]
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for rep in range(200):
            for method in GROUPS:
                w.writerow(dict(pairs[rep, method], rep=rep, method=method))
    def stats(m):
        v = [pairs[i, m] for i in range(200)]
        return {"minimum": min(r["S"] for r in v),
                "maximum": max(r["S"] for r in v),
                "equal_to_threshold": sum(r["S"] == threshold for r in v),
                "alerts": sum(r["prediction"] for r in v)}
    extremes = {m: stats(m) for m in GROUPS}
    paired = Counter()
    for i in range(200):
        ind, form = (pairs[i,m] for m in GROUPS[1:3])
        flag = (2 if ind["prediction"] else 0) + (1 if form["prediction"] else 0)
        paired[flag] += 1
    maximum = max(extremes[m]["maximum"] for m in GROUPS[1:])
    info = dict(status="post_opening_description_only", original_threshold=threshold,
                extrema=extremes, least_positive=extremes["first"]["minimum"],
                greatest_comparator=maximum,
                all_first_above_all_comparators=extremes["first"]["minimum"] > maximum,
                paired_independent_and_formula=dict(both=paired[3], only_independent=paired[2],
                                                   only_formula=paired[1], neither=paired[0],
                                                   equal_scores=sum(pairs[i,"independent"]["S"] ==
                                                                    pairs[i,"formula"]["S"] for i in range(200))))
    with (out / "descriptive.json").open("x", encoding="utf-8") as f:
        json.dump(info, f, sort_keys=True, indent=2)
        f.write("\n")


if __name__ == "__main__":
    build(Path(sys.argv[1]))

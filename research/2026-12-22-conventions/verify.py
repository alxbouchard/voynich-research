"""Independent arithmetic on the published rows, without loading the measurement code."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import json
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "tables"


def read(name):
    with (DATA / (name + ".csv")).open(encoding="utf8", newline="") as file:
        return list(csv.DictReader(file))


def check(condition, what):
    if not condition:
        raise ValueError(what)


def win(a, b):
    """Midrank probability that an x value from a is smaller than one from b."""
    ordered = sorted(a)
    return Fraction(sum(bisect_left(ordered, v) + bisect_right(ordered, v) for v in b),
                    2 * len(a) * len(b))


def review(data, summary, name):
    per_page = defaultdict(lambda: defaultdict(list))
    for row in data:
        if row["status"] != "ok":
            check(not row["end_x"], "Unexpected coordinate")
            continue
        if name == "nearest" and row["star"] == "1" and row["nearest"] != "1":
            continue
        per_page[row["page"]][row["group"]].append(int(row["end_x"]))
    views = read(name)
    check(len(views) == len(per_page) == 23, name)
    for p in views:
        check(all(len(per_page[p["page"]][i]) == int(p[i]) for i in "ABCD"), p["page"])
    for ab in ("AB", "AC", "CB"):
        scores = {}
        for p in views:
            bucket = per_page[p["page"]]
            if not all(bucket[k] for k in ("AB" if ab == "AB" else "ABC")):
                check(p[ab] == "", "Comparison outside support")
                continue
            score = win(bucket[ab[0]], bucket[ab[1]])
            check(round(float(score), 6) == float(p[ab]), f"{p['page']} {ab}")
            scores[p["page"]] = (p["sheet"], score, int(p["C"]))
        for scope, expected in summary[ab].items():
            allowed = {"all": "123456", "T6": "6", "rest": "12345"}[scope]
            actual, count = defaultdict(list), 0
            for sheet, score, cases in scores.values():
                if sheet in allowed:
                    actual[sheet].append(score)
                    count += cases
            values = {s: statistics.mean(xs) for s, xs in actual.items()}
            grand = statistics.mean(values.values())
            check(expected["C"] == count and expected["pages"] == sum(map(len, actual.values())), scope)
            check({s: round(float(x), 6) for s, x in values.items()} == expected["by_sheet"], scope)
            check(round(float(grand), 6) == expected["score"], ab + " " + scope)
            if scope == "all":
                loo = [float(statistics.mean(v for k, v in values.items() if k != s)) for s in values]
                print(f"{name} {ab}: {float(grand):.6f}, leave-out {min(loo):.6f}–{max(loo):.6f}")
    check(summary["control"] and summary["eligible"], "Controls and support")
    check(summary["description"] == "running", "Unexpected description")
    for k in ("all", "rest", "T6"):
        check(summary["AC"][k]["score"] >= .75 and .35 <= summary["CB"][k]["score"] <= .65, k)
        check(summary["AC"][k]["pages"] >= 2, k)


def main():
    inventory = read("inventory")
    check(len(inventory) == 23, "Page count")
    for r in inventory:
        check(sum(int(r[k]) for k in ("both", "neither", "zl_only", "it_only")) == int(r["primary"]),
              r["page"])
    keys = list(inventory[0])[2:]
    check([sum(int(r[k]) for r in inventory) for k in keys] ==
          [323, 262, 50, 7, 4, 16, 237, 195, 36], "Inventory")
    check(sum(int(r["neither"]) for r in inventory if r["sheet"] == "6") == 31, "T6")
    decisions = read("lines")
    check(len({r["locus"] for r in decisions}) == len(decisions) == 1084, "Unique lines")
    check(Counter(r["group"] for r in decisions if r["status"] == "ok") ==
          Counter(A=194, B=567, C=40, D=13), "Lengths")
    check(Counter(r["status"] for r in decisions) == Counter(
        ok=814, first=23, missing_or_not_P0=8, disagreement=14, missing_or_numbering=70,
        uncertain_end=154, position=1), "Eligibility accounting")
    check(Counter(r["status"] for r in decisions if r["group"] == "C") ==
          Counter(ok=40, uncertain_end=4, missing_or_numbering=6), "Interior exclusions")
    example = {r["locus"]: r for r in decisions}
    check((example["f111r.51"]["group"], example["f111r.51"]["end_x"]) == ("A", "2292"),
          "f111r exception")
    check(example["f116r.31"]["group"] == "D", "f116r unstarred start")
    block = [r for r in decisions if r["page"] == "f111r" and 6 <= int(r["locus"].split(".")[1]) <= 35
             and r["star"] == "1"]
    check([int(r["locus"].split(".")[1]) for r in block] ==
          [6, 8, 10, 13, 17, 20, 23, 26, 29, 32, 34], "f111r block")
    check([r["group"] for r in block] == ["A"] + ["C"] * 10, "f111r openings")
    check(all(r["nearest"] == "1" for r in block), "f111r geometry")
    check([r["end_x"] for r in block] ==
          ["1403", "", "2218", "2173", "2203", "2228", "2222", "2228", "2206", "2196", ""],
          "f111r end coordinates")
    summary = json.loads((DATA / "summary.json").read_text(encoding="utf8"))
    for name in ("main", "nearest"):
        review(decisions, summary[name], name)
    print("OK · 23 faces / 323 primary stars / 1,084 decisions · no external data required")


if __name__ == "__main__":
    main()

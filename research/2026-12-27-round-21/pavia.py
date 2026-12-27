"""Paired, within-tradition contrast specified in PAVIE-AVANT.md, not a new validation."""
import argparse
from collections import Counter
from itertools import combinations, groupby
import json

from readings import HERE, read, simple, florence
from score import diff, pair_counts, as_csv

SEEN = set(range(100, 104)) | set(range(108, 112)) | {120, 121}


def pavia_views():
    unique = []
    for side in ("a", "b"):
        rows = read("pavia_" + side)
        assert {int(r["view"]) for r in rows} == set(range(92, 126))
        available = [r for r in rows if r["kind"] == "text" and int(r["rank"]) > 0
                     and r["number"].isdecimal()]
        counts = Counter(r["number"] for r in available)
        unique.append({r["number"]: r["view"] for r in available if counts[r["number"]] == 1})
    return {num: v for num, v in unique[0].items() if unique[1].get(num) == v}


def categories(p, f, v):
    if f == v:
        return "same_layout"
    if p is None:
        return "abstain"
    return "Florence" if p == f else "Pavia"


def describe(rows):
    c = Counter(r["favours"] for r in rows)
    return {"total": len(rows), "Florence": c["Florence"], "Pavia": c["Pavia"],
            "abstain": c["abstain"], "mixed": c["mixed"],
            "change_only_Florence": sum(r["only_f"] for r in rows),
            "change_only_Pavia": sum(r["only_p"] for r in rows)}


def contiguous(records):
    """Only neighboring mismatches with no intervening concordance, gap or missing case."""
    groups = []
    for _, sub in groupby(enumerate(records), key=lambda pair: pair[1]["index"] - pair[0]):
        block = [r for _, r in sub]
        pred = {r["favours"] for r in block}
        fav = "abstain" if "abstain" in pred else "mixed" if len(pred) > 1 else pred.pop()
        groups.append({"start": block[0]["a"], "end": block[-1]["b"], "size": len(block),
                       "known": any(r["known"] for r in block), "favours": fav,
                       "only_f": any(r["only_f"] for r in block),
                       "only_p": any(r["only_p"] for r in block)})
    return groups


def split(rows):
    return {k: describe([r for r in rows if r["known"] == exposed])
            for k, exposed in (("previously_exposed", True), ("unexposed_Pavia", False))}


def decision(summary):
    if summary["total"] < 6 or not (summary["change_only_Florence"] and summary["change_only_Pavia"]):
        return "insufficient"
    for side in ("Florence", "Pavia"):
        if 5 * summary[side] >= 4 * summary["total"]:
            return side
    return "inconclusive"


def comparison(items, lookup):
    marks = [simple(x.raw) for x in items]
    flor = [x.target for x in items]
    pav = [lookup.get(x.key) for x in items]
    positions = [i for i in range(len(items)) if flor[i] and pav[i]]
    joined = [[x[i] for i in positions] for x in (marks, flor, pav)]
    discordant = []
    for i, j in combinations(positions, 2):
        f = diff(flor[i], flor[j])
        v = diff(pav[i], pav[j])
        if f == v:
            continue
        pred = diff(marks[i], marks[j])
        exposed = bool({int(pav[i]), int(pav[j])} & SEEN)
        discordant.append(dict(index=i, a=items[i].ref, b=items[j].ref, adjacent=(j == i+1),
                               known=exposed, only_f=bool(f), only_p=bool(v),
                               favours=categories(pred, f, v), mark_a=items[i].raw, mark_b=items[j].raw,
                               key_a=items[i].key, key_b=items[j].key, f_a=flor[i], f_b=flor[j],
                               p_a=pav[i], p_b=pav[j]))
    adj = [d for d in discordant if d["adjacent"]]
    runs = contiguous(adj)
    out = {"items": len(items), "common": len(positions),
           "unexposed_common": sum(int(pav[i]) not in SEEN for i in positions),
           "common_pairs": len(positions)*(len(positions)-1)//2,
           "adjacent_common": sum(b == a+1 for a, b in zip(positions, positions[1:])),
           "Florence": pair_counts(joined[0], joined[1])[0],
           "Pavia": pair_counts(joined[0], joined[2])[0],
           "disagree_pairs": split(discordant), "disagree_adjacent": split(adj),
           "disagree_runs": split(runs), "runs": runs}
    out["specificity"] = decision(out["disagree_runs"]["unexposed_Pavia"])
    return out, discordant


def evaluate():
    lookup = pavia_views()
    items = florence()
    out, errors = comparison(items, lookup)
    columns = ["a", "b", "adjacent", "known", "only_f", "only_p", "favours", "mark_a", "mark_b",
               "key_a", "key_b", "f_a", "f_b", "p_a", "p_b"]
    rows = [columns] + [[r[k] for k in columns] for r in errors]
    concordance = [["entry", "mark", "key", "Florence", "Pavia", "exposed"]]
    for x in items:
        v = lookup.get(x.key)
        concordance.append([x.ref, x.raw, x.key, x.target, v, int(v) in SEEN if v else ""])
    return out, {"pavia.json": json.dumps(out, indent=2)+"\n", "discordant.csv": as_csv(rows),
                 "common.csv": as_csv(concordance)}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = p.parse_args()
    result, outputs = evaluate()
    print("common", result["common"], "discordant groups", result["disagree_runs"])
    print("specificity", result["specificity"])
    for file, s in outputs.items():
        if args.write:
            (HERE/file).write_bytes(s.encode("utf-8"))
        if args.check and (HERE/file).read_bytes() != s.encode("utf-8"):
            raise SystemExit("Mismatch: " + file)
    if args.check:
        print("All three comparison outputs match.")

"""Offline replay, plus an alternative pair-by-pair computation of the primary outcomes."""
import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path

import compare
import controls
import rank
from common import IN, OUT, groups, read_brush, require, rows


def injection_audit():
    """Implement the localization control in millionths, without importing the score."""
    seq = defaultdict(list)
    with (OUT/"calibrage.tsv").open(encoding="utf8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["keep"] == "1":
                seq[r["part"]].append(round(float(r["depth"])*1_000_000))
    require(list(map(len, seq.values())) == [1158, 715], "profile lengths")
    summaries = []
    for amplitude in (0, 1, 2, 3):
        errors = Counter()
        for rr in seq.values():
            for pos in range(0, len(rr)-31, 4):
                block = rr[pos:pos+32]
                for origin in range(8, 25):
                    changed = list(block)
                    for back in range(8):
                        p = origin-back-1
                        # Match the specified binary64 rounding of the injected profile.
                        changed[p] = round(round(block[p]/1e6*(32-amplitude*(8-back))/32, 6)*1e6)
                    mid = [sorted(changed[t:t+3])[1] for t in range(30)]
                    scores = [c-b-max(0, 40000-a+b) for a, b, c in zip(mid, mid[3:], mid[6:])]
                    guess = scores.index(max(scores))+6
                    errors[abs(guess-origin)] += 1
        summaries.append((sum(errors.values()), sum(errors[e] for e in range(3))))
    require(summaries == [(7701, 1585), (7701, 3670), (7701, 4674), (7701, 5835)],
            f"independent localization counts {summaries}")
    return summaries


def grid_audit():
    # Post hoc. The inspected blank strip is only one instance, not all possible contamination.
    profile = rows(OUT/"calibrage.tsv", ("row", "part", "left", "right", "keep", "n"), ("depth",))
    strip = [r for r in profile if r["row"] == 27 and 603 <= r["left"] < r["right"] <= 799]
    require(len(strip) == sum(r["keep"] for r in strip) == 25, "grid-only strip")
    windows = [r for r in profile if r["part"] == 2 and r["keep"]]
    used = {r["n"] for r in strip}
    touched = sum(bool(used.intersection(r["n"] for r in windows[i:i+32]))
                  for i in range(0, len(windows)-31, 4))
    short = (7701*4 + 4)//5 - 5835
    require(touched*17 == 102 < short == 326, "post hoc upper bound")
    return touched*17, short


def brush_audit():
    # Independently link target heights with the half-open box intervals.
    raw = read_brush(OUT)
    boxes = groups(raw, "source", "column")
    marks = defaultdict(set)
    for ref in rows(IN/"brushkey.tsv", ("column", "y")):
        key = ref["source"], ref["column"]
        ix = [i for i, box in enumerate(boxes[key]) if box["top"] <= ref["y"] < box["bottom"]]
        require(len(ix) == 1, "not a unique vertical match")
        if ref["status"] == "reload":
            require(ix[0] != 0, "initial character included")
            marks[key].add(ix[0])
        else:
            require(ref["status"] == "start" and ix == [0], "unexpected mark")

    require(len(boxes) == 8 and sum(map(len, marks.values())) == 9, "target count")
    require(sum(b["unsure"] for b in raw) == 26, "segmentation cautions")
    tests = rows(OUT/"comparaisons.tsv", ("candidates", "targets", "pairs", "wins2",
                                         "extreme", "total", "common_extreme", "common_total"))
    findings = {}
    for method in ("forward", "interior", "reverse", "width", "certain"):
        all_wins, counts = defaultdict(list), Counter()
        for key, rr in boxes.items():
            src, col = key
            allowed = [i for i in range(1, len(rr))
                       if not (method in ("reverse", "interior") and i == len(rr)-1)
                       and not (method == "certain" and (rr[i-1]["unsure"] or rr[i]["unsure"]))]
            if not allowed:
                continue
            masked = [i in marks[key] for i in allowed]
            depths = [round(r["thickness" if method == "width" else "depth"]*1e6) for r in rr]
            diff = [depths[i]-depths[i+(1 if method == "reverse" else -1)] for i in allowed]
            tally = []
            for k in range(len(diff)):
                shifted = masked[-k:]+masked[:-k]
                yes = [x for x, y in zip(diff, shifted) if y]
                no = [x for x, y in zip(diff, shifted) if not y]
                tally.append(sum(2*int(a > b)+int(a == b) for a in yes for b in no))
            all_wins[src].append(tally)
            counts["candidates"] += len(diff)
            counts["targets"] += sum(masked)
            counts["pairs"] += len(yes)*len(no)
            counts["wins2"] += tally[0]
        # Enumerate all shifts for each work; count total losses rather than gain ranks.
        expected = next(r for r in tests if r["sample"] == "all" and r["method"] == method)
        require(all(expected[k] == v for k, v in counts.items()), method)
        for sync in (False, True):
            totals = []
            for src, columns in all_wins.items():
                if sync:
                    values = [sum(t[int(Fraction(q*len(t), 100))] for t in columns)
                              for q in range(100)]
                else:
                    values = [sum(cc) for cc in product(*columns)]
                totals.append(Counter(values))
                observed = next(r for r in tests if r["sample"] == src and r["method"] == method)
                prefix = "common_" if sync else ""
                require(observed["wins2"] == values[0] and observed[prefix+"total"] == len(values)
                        and observed[prefix+"extreme"] == sum(a >= values[0] for a in values),
                        f"per-work discrepancy in {src} {method}")
            extreme = total = 0
            for (a, i), (b, j), (c, k) in product(*(t.items() for t in totals)):
                total += i*j*k
                if a+b+c >= counts["wins2"]:
                    extreme += i*j*k
            require(expected[prefix+"total"] == total and expected[prefix+"extreme"] == extreme,
                    f"permutation {method}")
        findings[method] = (counts["wins2"]/2, counts["pairs"])
    return findings


def verify(materials=None):
    require(controls.run(check=True) == {"pen": False, "brush": True}, "gate changed")
    require(not any((OUT/name).exists() for name in ("profils.tsv", "rouge.tsv", "frontieres.tsv")),
            "a stopped test must not be reported")
    rank.predict(check=True, mode="brush")
    require(all(compare.run(check=True).values()), "brush result")
    print("Pen injection replay, (trials, hits)", injection_audit())
    print("Blank grid, (overlapping placements, minimum additional hits needed)", grid_audit())
    print("Brush pair replay, (wins, pairs)", brush_audit())
    if materials:
        import measure
        for mode in ("control", "brush"):
            measure.extract(materials, mode, check=True)
        print("Four unmarked source images match their hashes and numerical profiles.")
    print("Checks passed. Pen branch stopped at calibration. No Voynich data scored.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--materials", type=Path, help="Optional folder with the four source photos")
    verify(cli.parse_args().materials)

"""Second implementation, with no imports from the scoring modules.

An independent AI pass first rebuilt the counts from the tables and body
readings without seeing the scoring code or results. This portable version
checks them against the published numbers. It does not reread the images.
Run with python3 -B crosscheck.py, without -O.
"""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from itertools import chain, combinations, groupby
import json
from pathlib import Path
from random import Random
import re


ROOT = Path(__file__).resolve().parent


def load(name):
    with (ROOT / "data" / (name + ".csv")).open(encoding="utf8", newline="") as fp:
        return list(csv.DictReader(fp))


def book_of_horses(name):
    table, body = load(name + "_table"), load(name + "_body")
    places = {r["view"]: r["leaf"][:-1] if name == "w702" else r["view"]
              for r in body if r["leaf"] != "-"}
    moved = {}
    if name == "w702":
        moved = {r["next"]: r["first"] for r in load("w702_turns") if r["status"] == "yes"}
    loc = defaultdict(list)
    for row in body:
        v = row["view"]
        if v in places:
            for i, k in enumerate(row["chapters"].split()):
                if k.isdecimal():
                    loc[k].append(places[v if i else moved.get(v, v)])
    chapters = [r["chapter"] for r in table]
    truth = [loc[x][0] if chapters.count(x) == len(loc[x]) == 1 else None for x in chapters]
    return truth, [r["mark"] if r["mark"].isdecimal() else None for r in table], chapters


def recipes(name, openings=False, first=False):
    body, table, m1, m2 = [load(name + "_" + k) for k in ("body", "table", "match", "match2")]
    places = {}
    for r in body:
        if r["titles"]:
            assert r["first"] == "B%03d" % (len(places) + 1)
            for title in r["titles"].split("|"):
                assert title
                places["B%03d" % (len(places) + 1)] = (r["view"], r["side"])
    assert len(table) == len(m1) == len(m2)
    marks, truth = [], []
    for i, (entry, a, b) in enumerate(zip(table, m1, m2), 1):
        assert a["id"] == b["id"] == "T%03d" % i
        if name == "w213":
            if not openings and entry["view"] == "168" and entry["column"][0] == "L":
                continue
            if openings and entry["view"] == "170":
                continue
        key = a["body"] if first or a["body"] == b["body"] else None
        truth.append(places.get(key))
        marks.append(entry["mark"] if entry["mark"].isdecimal() else None)
    return truth, marks


def herbal(crops=False):
    d = defaultdict(lambda: defaultdict(list))
    for row in load("florence_join"):
        if row["number"].isdecimal():
            d[row["list"]][row["number"]].append(row["index"])
    mapping = {}
    for x in d["fi-a"]:
        if (all(len(d[k][x]) == 1 for k in ("fi-a", "fi-b", "text-a", "text-b"))
                and all(d[k+"-a"][x] == d[k+"-b"][x] for k in ("fi", "text"))):
            mapping[d["fi-a"][x][0]] = d["text-a"][x][0]
    other = {r["id"]: r["mark"] for r in load("florence_blind")}
    truth, marks = [], []
    for r in load("florence_table"):
        x = other.get(r["label"], "") if crops else r["mark"]
        marks.append(x if re.fullmatch(r"\d+[rv]", x) else None)
        truth.append(mapping.get(r["index"]))
    return truth, marks


def gaps(seq):
    return [a != b if None not in (a, b) else None for a, b in zip(seq, seq[1:])]


def check(name, truth, marks, ref):
    n = len(truth)
    k = len(set(truth) - {None})
    assert n == len(marks) == ref["entries"]
    assert (k, n - truth.count(None), n - marks.count(None)) == (
        ref["destinations"], ref["known"], ref["simple"])
    # Independent set intersections for positive pairs.
    valid = [i for i, x in enumerate(truth) if x is not None]
    equal = {(i, j) for i, j in combinations(valid, 2) if truth[i] == truth[j]}
    proposed = {(i, j) for i, j in combinations(valid, 2)
                if marks[i] is not None and marks[i] == marks[j]}
    p = ref["pairs"]
    assert (len(equal), len(proposed), len(equal & proposed)) == (
        p["same"], p["predicted_same"], p["matched"])
    assert len(proposed - equal) == p["false_merge"]
    assert sum(None in (marks[i], marks[j]) for i, j in equal - proposed) == p["miss_abstain"]
    assert len(equal - proposed) == p["false_split"] + p["miss_abstain"]
    if name == "W702":
        print(name, "OK (unordered)")
        return
    # A run is a half-open slice of the interval vector, including singletons.
    tv = gaps(truth)
    edges = [0] + [i for i in range(1, n-1) if tv[i] != tv[i-1]] + [n-1]
    runs = [(a, b, tv[a]) for a, b in zip(edges, edges[1:]) if tv[a] is not None]
    base = Counter(c for _, _, c in runs)
    denom = 2 * base[True] * base[False]
    assert denom
    def hits(z):
        flags = gaps(z)
        good = Counter(c for a, b, c in runs if flags[a:b] == tv[a:b])
        return good[False], good[True]

    def points(z):
        nc, nb = hits(z)
        return nc * base[True] + nb * base[False]

    score = points(marks)
    nc, nb = hits(marks)
    assert ref["adjacent"]["change_runs"] == [nb, base[True]]
    assert ref["adjacent"]["same_runs"] == [nc, base[False]]
    for key, value in (("score", score), ("regular", points([i*k//n for i in range(n)])),
                       ("all_change", points(range(n)))):
        assert float(Fraction(value, denom)) == ref[key], (name, key)
    # Expand unique identifiers (rather than computing transitions on lengths).
    blocks = []
    for key, g in groupby(marks):
        if key is None:
            blocks.extend([None] for _ in g)
        else:
            blocks.append([len(blocks)] * len(list(g)))

    def ties(seq):
        return points(list(chain.from_iterable(seq))) >= score

    shifts = sum(ties(blocks[i:] + blocks[:i]) for i in range(1, len(blocks)))
    rng = Random(21077)
    good = 0
    for _ in range(9999):
        z = blocks.copy()
        rng.shuffle(z)
        good += ties(z)
    assert (len(blocks), shifts, good) == tuple(ref["null"][key]
                                               for key in ("blocks", "rotation_ge", "shuffle_ge"))
    print(name, "OK", Fraction(score, denom))


def main():
    if not __debug__:
        raise SystemExit("Checks require assertions, please omit -O.")
    ref = json.loads((ROOT / "results.json").read_text(encoding="utf8"))
    truth, marks, chapters = book_of_horses("w7022")
    check("W7022", truth, marks, ref["W7022"])
    check("W7022_chapter", truth, chapters, ref["W7022_chapter"])
    check("W702", *book_of_horses("w702")[:2], ref["W702"])
    for name in ("w213", "w1825"):
        check(name.upper(), *recipes(name), ref[name.upper()])
        label = name.upper() + "_first"
        check(label, *recipes(name, first=True), ref[label])
    check("W213_openings", *recipes("w213", openings=True), ref["W213_openings"])
    for crops in (False, True):
        label = "Florence_crop" if crops else "Florence"
        check(label, *herbal(crops), ref[label])


if __name__ == "__main__":
    main()

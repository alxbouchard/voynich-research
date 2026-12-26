"""R16. Portable, read-only cross-check of the printed findings (Python 3.10+).
Use python3 -B verify.py. This script imports only the standard library.
The measurements and blind scores are inputs, not an independent re-reading.
"""
import csv
import hashlib
import json
import math
import re
import statistics
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit("Checks require Python without -O")

def rows(filename):
    with (ROOT / filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def result(name):
    return json.loads((ROOT/"results"/(name+".json")).read_text(encoding="utf-8"))

def hashes():
    lines = (ROOT/"SHA256SUMS").read_text(encoding="ascii").splitlines()
    seen = set()
    for line in lines:
        digest, name = line.split("  ", 1)
        assert re.fullmatch(r"[a-f0-9]{64}", digest)
        assert name not in seen and re.fullmatch(r"[\w.-]+(?:/[\w.-]+)*", name)
        path = (ROOT/name).resolve()
        assert path.is_relative_to(ROOT) and path.is_file(), name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
        seen.add(name)
    assert {"verify.py", "heads.csv", "results/space_measures.csv",
            "results/space_readings.csv", "results/space_exact.json"} <= seen
    print(f"{len(seen)} files verified against SHA256SUMS")

def canonical(raw):
    return re.sub(r"<[^<>]*>", "", raw)

def letters(raw):
    selected = re.sub(r"\[([a-z?]*):[^\]]*\]", r"\1", canonical(raw))
    if re.search(r"[0-9?]", selected):
        return None
    assert re.fullmatch(r"[a-z.{}', ]+", selected), raw
    return "".join(x for x in selected if x.isalpha()) or None

def score_vector(values):
    """Rank above the lower endpoint of each tied interval and centre."""
    present = [v for v in values if v is not None]
    assert present
    ranks = {}
    used = 0
    for value, mult in sorted(Counter(present).items()):
        ranks[value] = used + (1+mult)/2
        used += mult
    avg = (1+used)/2
    deviation = statistics.pstdev(ranks[v] for v in present) or 1
    return [(ranks.get(x, avg) - avg)/deviation for x in values]

def dot(a,b):
    return math.fsum(k*v for k,v in zip(a,b,strict=True))

def cosine(a,b):
    return dot(a,b)/(math.sqrt(dot(a,a)*dot(b,b)) or 1)

def angles(rows_in_ring):
    """Use a uniform grid of elementary arcs. All rounding boundaries are exact."""
    steps = 2 * math.lcm(*(len(s) for s in rows_in_ring))
    counts = Counter()
    for i in range(steps):
        # Sample in the middle of each cell. Shift = nearest integer number of slots.
        counts[tuple(((2*i+1)*len(s)+steps)//(2*steps)%len(s)
                     for s in rows_in_ring)] += 1
    return [(math.fsum(s[j] for s,j in zip(rows_in_ring, key, strict=True)),
             Fraction(freq, steps), not any(key)) for key, freq in counts.items()]

def sheet_reference(circles):
    baseline = math.fsum(s[0] for rotations in circles.values() for s in rotations)
    mass = Fraction(0)
    identity = Fraction(0)
    for (a,p,first),(b,q,second) in product(angles(circles["K1"]), angles(circles["L1"])):
        if a + b >= baseline - 1e-10:
            mass += p*q
        if first and second:
            identity += p*q
    return mass,identity

def evidence():
    raw = rows("results/space_readings.csv")
    table = rows("results/space_measures.csv")
    assert len(table) == len(raw) == len({s["locus"] for s in raw}) == 157
    rings = defaultdict(list)
    comparable = []
    for s, r in zip(table, raw, strict=True):
        assert s["locus"] == r["locus"]
        zl, it = letters(r["ZL"]), letters(r["IT"])
        ok = bool(zl and it)
        assert int(s["complete"]) == int(ok)
        if ok:
            comparable.append(r)
            assert [int(s[k]) for k in ("ZL","IT")] == [len(zl),len(it)]
        else:
            assert not s["ZL"] and not s["IT"]
        rings[s["ring"]].append(s)
    assert len(rings) == 15 and len(comparable) == 153
    same = tuple(sum(f(r["ZL"]) == f(r["IT"]) for r in comparable)
                 for f in (lambda x:x, canonical, letters, lambda x:len(letters(x))))
    assert same == (90,92,105,148)
    print("Identical fields, notes removed, letters only, equal lengths:", same)
    frozen = {r["ring"]:r for r in rows("heads.csv")}
    assert set(frozen) - set(rings) == {"f72v3-1"}
    assert "?" in frozen["f72v3-1"]["points_2000_turn"].split()
    total_turns = 1
    for ring, records in rings.items():
        n = len(records)
        total_turns *= n
        x = [int(r["head_2000"]) for r in records]
        assert sorted(x) == list(map(int, frozen[ring]["points_2000_turn"].split()))
        assert [int(r["rank"]) for r in records] == list(range(1,n+1))
        widths = [(v-u)%2000 for u,v in zip(x,x[1:]+x[:1])]
        assert sum(widths) == 2000 and min(widths)>0
        assert [Fraction(r["width_deg"]) for r in records] == [Fraction(9*d,50) for d in widths]
        clocks = [sum(int(t)*m for t,m in zip(r["clock"].split(":"),(60,1))) for r in records]
        costs = []
        for d in range(n):
            delta = [(x[(j+d)%n]*9-t*25)%18000 for j,t in enumerate(clocks)]
            costs.append(sum(min(v,18000-v) for v in delta))
        first,second = sorted(costs)[:2]
        assert costs[0] == first and first <= 6300 and second-first >= 3600
    misses = Counter(int(r["delta"]) for r in rows("results/space_checks.csv"))
    assert (sum(misses.values()),misses[0],misses[1],misses[-1]) == (72,69,0,1)
    exact = result("space_exact")
    ref = {r["ring"]:r for r in rows("results/space_by_ring.csv")}
    print("15 rings, 8 panels, 2 bifolia, 157 positions, 153 paired lengths")
    assert len({r["panel"] for r in table}) == 8
    assert Counter(r["bifolium"] for r in table if r["ZL"]) == {"K1":103,"L1":50}
    for j, name in enumerate(("ZL", "IT")):
        all_x, all_y, narrow, wide = [], [], [], []
        positive = 0
        per_sheet = defaultdict(list)
        for ring, entries in rings.items():
            widths = [Fraction(r["width_deg"]) for r in entries]
            lengths = [int(r[name]) if r[name] else None for r in entries]
            a, b = score_vector(widths), score_vector(lengths)
            corr = cosine(a,b)
            assert abs(corr - float(ref[ring][name])) < 1e-8
            positive += int(corr>0)
            all_x.extend(a)
            all_y.extend(b)
            per_sheet[entries[0]["bifolium"]].append(
                [dot(a[i:]+a[:i], b) for i in range(len(a))])
            paired = sorted((x,y) for x,y in zip(widths,lengths) if y)
            m = len(paired)//2
            assert paired[m-1][0] < paired[m][0] and paired[-m-1][0] < paired[-m][0]
            narrow.extend(y for x,y in paired[:m])
            wide.extend(y for x,y in paired[-m:])
        assert positive == 14 and len(narrow) == len(wide) == 73
        assert (sum(narrow),sum(wide)) == ((440,526),(437,526))[j]
        if name == "ZL":
            assert [sum(k<=6 for k in group) for group in (narrow,wide)] == [43,30]
        observed = cosine(all_x, all_y)
        assert abs(result("space")["score"][j]-observed)<1e-8
        shared,identity = sheet_reference(per_sheet)
        assert shared == identity == Fraction(1,288)
        assert result("space_audit")[name]["joint_rotation"]["tail"] == str(shared)
        v = exact[name]
        assert total_turns == v["total"] == v["above"]+v["equal"]+v["below"]
        assert v["unresolved"] == 0 and v["above"]+v["equal"] == [1766802,1107317][j]
        print(f"{name} {observed:.8f}, {positive}/15 positive, "
              f"means {statistics.mean(narrow):.3f} vs {statistics.mean(wide):.3f}, "
              f"shared angular mass {shared}, just the zero shifts")
    print("The large exact tails are checked for accounting only. "
          "Run exact_space.py to recompute the counts.")

def remaining():
    a = result("test")["tests"]["primary"]
    assert (a["n"],a["positive"],a["negative"],a["ties"]) == (69,35,28,6)
    assert not result("drawings")["adequate"]
    assert result("series_controls")["passed"] and result("series")["n_disagree"] == 5
    assert not result("reg_check")["gate"] and result("reg_check")["correct_15"] == 2
    assert result("pitch_gate")["gate"] and not result("pitch")["pass_all"]
    assert result("pitch")["core"]["n"] == 84
    assert len(rows("R16-releve-51.csv")) == 51
    g = result("cards_agreement")["our_A_B"]
    assert [(g[key]["n"],g[key]["within10"]) for key in ["mark","hand","shoulder"]] == [(32,32),(32,14),(32,14)]
    print("A–D, F and G outcome records checked. No images or other files needed.")

if __name__ == "__main__":
    hashes()
    evidence()
    remaining()

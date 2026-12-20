"""Audit arithmétique interne sur données publiables, sans exécution du générateur."""
import json
import sys
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from itertools import product
from math import sqrt
from pathlib import Path
from statistics import median, NormalDist


def parse(raw):
    return json.loads(raw, parse_float=Decimal)


def interval(hits, n):
    z = NormalDist().inv_cdf(.975)
    mid = hits + z**2/2
    half = z * sqrt(hits*(n-hits)/n + z**2/4)
    return tuple(round(100 * x / (n+z**2), 6) for x in (mid-half, mid+half))


def verify(root):
    assert __debug__, "Run without -O"
    dev, blind = root / "development", root / "blind"
    plan = (blind / "plan-ouvert.json").read_bytes()
    pred = (blind / "predictions.jsonl").read_bytes()
    m = parse((blind / "manifeste.json").read_bytes())
    assert sha256(plan).hexdigest() == m["commitment"] == (root / "plan.sha256").read_text().strip()
    assert sha256(pred).hexdigest() == m["predictions_sha256"]
    bundle = parse((dev / "bundle.json").read_bytes())
    canonical = json.dumps(m["sources"], sort_keys=True, separators=(",", ":")) + "\n"
    assert sha256(canonical.encode()).hexdigest() == m["bundle"] == bundle["bundle"]
    assert bundle["sources"] == m["sources"]
    raw_lock = (dev / "threshold.json").read_bytes()
    assert sha256(raw_lock).hexdigest() == bundle["sources"]["files"]["threshold.json"]
    lock = parse(raw_lock)
    settings = parse((dev / "settings.json").read_bytes())
    assert settings["n"] == 100 and settings["phase"] == "development"
    assert lock["shape"] == settings["shape"] and len(set(lock["shape"])) == 2
    for name, v in [("rate", ".009"), ("same_sheet", ".18"), ("pool_reuse", ".14"), ("use_zl", ".72")]:
        assert settings["settings"][name] == Decimal(v)
    plan = parse(plan)
    families = ["first", "independent", "formula", "last"]
    seeds = {int(s, 16) for s in plan["seeds"]}
    assert len(seeds) == len(plan["seeds"]) == 200
    exclusions = {int(sha256(f"round8/{phase}/{i}".encode()).hexdigest()[:32], 16)
                  for phase, n in [("development", 100), ("pilot", 32)] for i in range(n)}
    assert len(exclusions) == 132 and seeds.isdisjoint(exclusions)
    group = {r["id"]: (r["mechanism"], r["rep"]) for r in plan["rows"]}
    assert len(group) == len(plan["rows"]) == m["count"] == 800
    assert set(group.values()) == set(product(families, range(200)))
    rows = list(map(parse, pred.splitlines()))
    assert len(rows) == 800 and {r["id"] for r in rows} == set(group)
    ev = {group[r["id"]]: r for r in rows}
    cal = list(map(parse, (dev / "books.jsonl").read_bytes().splitlines()))
    d = {(r["family"], r["rep"]):r for r in cal}
    assert len(cal) == 400 and set(d) == set(product(families, range(100)))
    realism = parse((dev / "realism.json").read_bytes())
    bands = dict(pairs=(28,60), types=(21,47), sheets=(11,20), agreement=(".67",".87"))
    for side in "ab":
        for k, b in dict(repeat=(158,276), length=("4.5","5.8"), pre=(".65",".83"),
                         nl=(".25",".55"), qo=(".12",".24"), handgap=(".05",".60")).items():
            bands[side+"_"+k] = b
    for r in [*d.values(), *ev.values()]:
        assert all(-1 <= r[k] <= 1 and round(r[k], 12) == r[k] for k in ("zl","it","S"))
        assert r["S"] == min(r["zl"], r["it"])
        assert r["adequate"] == int(r["pairs"] >= 20 and r["types"] >= 15 and r["sheets"] >= 8)
    order = {f: sorted(d[f,i]["S"] for i in range(100))[96] for f in families[1:]}
    threshold = max([Decimal(0), *order.values()])
    assert order == lock["order"] and threshold == lock["threshold"]
    print("Seuil et statistiques d'ordre", threshold, order)
    print("Emplacements lisibles", Counter((r["a_tokens"],r["b_tokens"]) for r in [*d.values(),*ev.values()]))
    passed = True
    for n, data in [(100,d), (200,ev)]:
        hits = {}
        for f in families:
            books = [data[f,i] for i in range(n)]
            med = {k:median(Decimal(r[k]) for r in books)
                   for k in [*bands,"lines","a_multi","b_multi","zl","it","S"]}
            outside = [k for k, (a,b) in bands.items() if not Decimal(a) <= med[k] <= Decimal(b)]
            support = sum(r["adequate"] for r in books)
            if 10*support < 9*n:
                outside.append("adequate")
            if n == 100:
                assert set(bands) == set(realism[f]["medians"])
                assert all(abs(med[k]-realism[f]["medians"][k]) < Decimal("1e-11") for k in bands)
                assert Decimal(support)/n == realism[f]["support_rate"]
                assert outside == realism[f]["problems"]
            hits[f] = {i for i,r in enumerate(books) if r["adequate"] and r["S"] > threshold}
            count = len(hits[f])
            if n == 200:
                assert all(r["prediction"] is (i in hits[f]) for i,r in enumerate(books))
                if f == "first":
                    passed &= count >= 160 and min(med["zl"],med["it"]) > 0
                else:
                    passed &= count <= 10
                if f == "last":
                    passed &= max(med["zl"],med["it"]) < 0
            passed &= not outside
            print(n,f,"soutien",support,"hors plage",outside,"détections",count,"Wilson",
                  interval(count,n) if n == 200 else "-", "égalité", sum(r["S"] == threshold for r in books))
            print({k:str(v) for k,v in med.items()})
        a,b = hits["independent"], hits["formula"]
        print("Croisement deux / independent seul / formula seule / aucune", len(a&b),len(a-b),len(b-a),n-len(a|b))
        print("Nombre de scores S strictement égaux dans les deux familles",
              sum(data["independent",i]["S"] == data["formula",i]["S"] for i in range(n)))
    print("Décision", "passe" if passed else "arrêt")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))

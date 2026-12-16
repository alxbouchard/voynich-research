"""Independent reverse reachability and profile checks. Python standard library."""
from csv import DictReader
from decimal import Decimal as Z, getcontext
from functools import lru_cache
from math import exp, isclose, log
from pathlib import Path
from hashlib import sha256

ROOT = Path(__file__).resolve().parent
getcontext().prec = 50
ONE = Z(1)
D = Z(60)
A = Z("0.16") * Z("0.2") * Z("0.063") * Z("0.000005") * Z(1000000) / Z("0.0038")
B = Z("5.55") * Z("0.05")
W = A / 5 + B
SLOW, FAST = (A+B)/W, (A/10+B)/W
EPS = Z("1e-41")
HISTORIES = {"none": (), "early": (0,), "late": (1,), "both": (0, 1)}


def rows(file):
    with (ROOT / file).open(encoding="utf8", newline="") as fp:
        yield from DictReader(fp)


@lru_cache(None)
def observation(length, step):
    segments = []
    for initial_distance, size in [(0, 20), (0, 20), (20, length)]:
        h = Z(size) if step == "stroke" else Z(step)
        x = Z(initial_distance)
        a, b = (h*FAST/D).exp(), (h*SLOW/D).exp()
        parts = []
        for _ in range(int(size/h)):
            y = (-x/D).exp() - (-(x+h)/D).exp()
            parts.append((y, a, b))
            x += h
        segments.append(parts)
    return segments


def reverse(data, history, err):
    """Invert one cell, then intersect with the preceding path's endpoint.
    R is residual charge AFTER the cell. Initial X ranges between
    max(aR,R+lo) and min(bR,R+hi), with a,b positive exponential factors.
    A reset removes the cross-stroke link but forces X = 1 at that start.
    """
    l, u = Z(0), ONE
    for j in [2, 1, 0]:
        for y, a, b in reversed(data[j]):
            lo, hi = y*(1-err), y*(1+err)
            l, u = max(l, lo/(b-1)), min(u, hi/(a-1))
            if l > u+EPS:
                return False
            l, u = max(a*l, l+lo), min(b*u, u+hi, ONE)
            if l > u+EPS:
                return False
        if j == 0 or j-1 in HISTORIES[history]:
            if not l-EPS <= ONE <= u+EPS:
                return False
            l, u = Z(0), ONE
    return True


def verify():
    assert sha256((ROOT / "PLAN.md").read_bytes()).hexdigest() == (
        "6743d1ecb5e4f237b9a657375535267460e9a47b5179e1571c35b83068719413")
    seen = set()
    for row in rows("grid.csv"):
        L, step, pct = int(row["third_mm"]), row["bin_mm"], int(row["error_pct"])
        key = L, step, pct
        assert key not in seen
        seen.add(key)
        data, e = observation(L, step), Z(pct)/100
        got = {name for name in HISTORIES if reverse(data, name, e)}
        want = {name for name in HISTORIES if row[name] == "1"}
        assert got == want and "early" in got, (key, got, want)
        assert int(row["only_early_full"]) == (got == {"early"})
        total = sum(y for path in data for y, _, _ in path)
        assert int(row["deposit_requires_addition_by_mass"]) == (total*(1-e) > 1)
    assert seen == {(L, h, e) for L in (30, 40, 60) for h in ("stroke","1","0.1")
                    for e in (0, 1, 5, 10)}

    # Continuous profiles checked independently against all saved per-bin values.
    r, d = exp(-1/3), 1-exp(-1/3)
    charge = float(W)*0.01*60
    saved, counts = {}, {}
    for row in rows("exact.csv"):
        L, name = int(row["third_mm"]), row["history"]
        assert (L, name) not in saved
        saved[L, name] = bool(int(row["exact_fit"]))
        offset = {"none": -d, "early": 0, "late": d, "both": d, "partial_late": 0}[name]
        end = exp(-(20+L)/60)
        ok = end/float(SLOW) <= end+offset <= end/float(FAST)
        assert ok == saved[L, name]
        if not ok:
            continue
        counts[L, name]=0
        assert float(row["max_error_q0"]) <= 1e-9
        added = float(row["added_at_first_uL"]) + float(row["added_at_second_uL"])
        assert abs(float(row["final_uL"])/charge-end-offset)<1e-9
        assert abs(added/charge-d-offset)<1e-9
        for j, label in [(1, "second_seconds"),(2,"third_seconds")]:
            if j==1:
                pre, length = (1 if name in ("early","both") else r), 20
                post=pre-d
            else:
                pre, post, length = r+offset, end+offset, L
            reconstructed = (60*float(W)*log(pre/post)-float(B)*length)/float(A)
            assert abs(reconstructed-float(row[label]))<1e-9
    assert len(saved)==15
    max_error = 0
    for row in rows("profiles.csv"):
        L, name = int(row["third_mm"]), row["history"]
        idx=counts[L,name]
        j=0 if idx<200 else 1 if idx<400 else 2
        base=0 if j==0 else 200 if j==1 else 400
        assert int(row["stroke"])==j+1
        left,right=float(row["from_mm"]),float(row["to_mm"])
        assert left==(idx-base)/10 and right==(idx-base+1)/10
        x=left+(20 if j==2 else 0)
        expected=600*(exp(-x/60)-exp(-(x+0.1)/60))
        max_error=max(max_error,abs(float(row["deposited_in_q0"])-expected))
        v=float(row["speed_at_mid_mm_s"])
        rem=exp(-(x+0.05)/60)
        delta= -d if (j==1 and name in ("partial_late","none")) or (j==2 and name=="none") else 0
        assert 1<=v<=10
        assert abs((float(A)/v+float(B))/float(W)*(rem+delta)-rem)<1e-9
        counts[L,name]+=1
    assert max_error<1e-9
    assert all(n==10*(40+L) for (L,_),n in counts.items())
    for row in rows("mass.csv"):
        L=int(row["third_mm"])
        amount=1+d-exp(-(L+20)/60)
        assert isclose(float(row["total_as_fraction_C"]),amount,abs_tol=1e-9)
        assert isclose(float(row["min_added_fraction_C_by_conservation"]),max(0,amount-1),abs_tol=1e-9)
        assert isclose(float(row["drop_to_one_C_fraction"]),max(0,1-1/amount),abs_tol=1e-9)
    print(f"PASS: {len(seen)*4} reverse feasibility decisions, {len(saved)} continuous cases,"
          f" {sum(counts.values())} archived bins, max rounded error {max_error:.3g} q0.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O, assertions required")
    verify()

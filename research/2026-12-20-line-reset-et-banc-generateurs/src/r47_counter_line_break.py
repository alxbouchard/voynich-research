import sys, os, re, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ivtff
import numpy as np
from collections import defaultdict

T0 = time.time()
CORPUS = os.environ["VOYNICH_CORPUS"]
pages, loci = ivtff.load(CORPUS)
rng = np.random.default_rng(4747)
SHR = 20.0
TYPES = ["MID", "EDGE_L", "EDGE_R", "GAP", "BREAK", "PARA"]
MID, EDL, EDR, GAP, BRK, PARA = range(6)
CMT = re.compile(r"<![^>]*>")
ALT = re.compile(r"\[[^\]]*\]")
TAG = re.compile(r"<[^>]*>")
WORD = re.compile(r"[a-z]+")
RANK = {".": 0, ",": 1, "|": 2}

def parse(t):
    t = CMT.sub("", t)                      # editorial comments (may contain '?')
    ps, pe = "<%>" in t, "<$>" in t
    t = t.replace("<->", "|")               # drawing intrusion = physical gap, NOT uncertainty
    t = ALT.sub("#", t)                     # [a:b] alternatives -> uncertain word
    t = TAG.sub("", t)
    t = re.sub(r"[{}\s]", "", t)
    parts = re.split(r"([.,|])", t)
    W, S, sep = [], [], None
    for i, tok in enumerate(parts):
        if i % 2:
            if sep is None or RANK[tok] > RANK[sep]:
                sep = tok
        elif tok:
            if W:
                S.append(sep or ".")
            W.append(tok)
            sep = None
    C = [bool(WORD.fullmatch(w)) for w in W]  # '?', '#', '@nnn;', "'" -> unclean word
    return W, S, C, ps, pe

recs = []
for k, r in enumerate(loci):
    c = str(r.get("code", ""))
    if not re.match(r"^[@+*=]P", c):
        continue
    L = str(r.get("L", "?"))
    if L not in ("A", "B"):
        continue
    m = re.match(r"^f(\d+)", str(r.get("folio", "")))
    if not m:
        continue
    W, S, C, ps, pe = parse(str(r.get("text", "")))
    if not W:
        continue
    recs.append(dict(k=k, folio=r["folio"], leaf=int(m.group(1)), L=L,
                     H=str(r.get("H", "?")), I=str(r.get("I", "?")), code=c,
                     W=W, S=S, C=C, ps=ps, pe=pe, strict=all(C) and "," not in S))
LL = np.array([R["L"] for R in recs]); HH = np.array([R["H"] for R in recs])
II = np.array([R["I"] for R in recs]); LEAF = np.array([R["leaf"] for R in recs])
PAGE = np.array([R["folio"] for R in recs])

def near(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(p != q for p, q in zip(a, b)) <= 1
    if len(a) < len(b):
        a, b = b, a
    return any(a[:i] + a[i + 1:] == b for i in range(len(a)))

def extract(key):
    T, RI, X, Y, ST, NR = [], [], [], [], [], []
    def add(t, ri, a, b, st):
        T.append(t); RI.append(ri); X.append(ord(a[-1]) - 97); Y.append(ord(b[0]) - 97)
        ST.append(st); NR.append(near(a, b))
    for ri, R in enumerate(recs):
        W, S, C = R[key], R["S"], R["C"]
        n = len(W)
        for i in range(n - 1):
            if not (C[i] and C[i + 1]) or S[i] == ",":
                continue                    # uncertain space: drop this join only
            if S[i] == "|":
                t = GAP
            elif n < 3:
                continue
            else:
                t = EDL if i == 0 else (EDR if i == n - 2 else MID)
            add(t, ri, W[i], W[i + 1], R["strict"])
        if ri > 0:
            P = recs[ri - 1]
            if P["k"] == R["k"] - 1 and P["folio"] == R["folio"] and P["C"][-1] and C[0]:
                start = R["ps"] or R["code"][0] in "@*"
                t = BRK if (not start and not P["pe"]) else (PARA if (start and P["pe"]) else None)
                if t is not None:
                    add(t, ri, P[key][-1], W[0], R["strict"] and P["strict"])
    return dict(t=np.array(T), ri=np.array(RI), x=np.array(X), y=np.array(Y),
                st=np.array(ST, bool), nr=np.array(NR, bool))

def pmi(n):
    q = (n.sum(0) + 1.0) / (n.sum() + 26.0)
    p = (n + SHR * q) / (n.sum(1, keepdims=True) + SHR)
    return np.log(p / q)

def evaluate(Ms, li, pg, x, y, nperm):
    _, pgi = np.unique(pg, return_inverse=True)
    CY = np.zeros((pgi.max() + 1, 26)); np.add.at(CY, (pgi, y), 1.0)
    npp = CY.sum(1)[pgi]
    keep = npp >= 2
    if keep.sum() < 4:
        return None
    li, pgi, x, y, npp = li[keep], pgi[keep], x[keep], y[keep], npp[keep]
    E = (Ms[li, x, :] * CY[pgi]).sum(1) / npp      # exact within-page permutation mean
    ex = Ms[li, x, y] - E
    N = len(ex); T = float(ex.mean())
    order = np.argsort(pgi, kind="stable")
    Tp = np.empty(nperm)
    for b in range(nperm):
        po = np.argsort(pgi + rng.random(N))
        yp = np.empty_like(y); yp[order] = y[po]
        Tp[b] = (Ms[li, x, yp] - E).mean()
    sd = Tp.std()
    return dict(N=N, T=T, z=(T - Tp.mean()) / sd if sd > 0 else float("nan"),
                p=(1 + int((Tp >= T - 1e-12).sum())) / (1 + nperm), ex=ex, li=li)

def analyze(J, mask, nperm, nboot=400, train_type=MID, train_sel=None, types=tuple(range(6))):
    t, ri, x, y = J["t"][mask], J["ri"][mask], J["x"][mask], J["y"][mask]
    ul, li = np.unique(LEAF[ri], return_inverse=True); nL = len(ul)
    pg = PAGE[ri]
    tm = (t == train_type) if train_sel is None else train_sel[mask]
    C = np.zeros((nL, 26, 26)); np.add.at(C, (li[tm], x[tm], y[tm]), 1.0)
    tot = C.sum(0)
    Ms = np.stack([pmi(tot - C[j]) for j in range(nL)])   # whole leaf held out
    res, EXL, NL = {}, {}, {}
    for typ in types:
        m = t == typ
        if m.sum() < 4:
            continue
        r = evaluate(Ms, li[m], pg[m], x[m], y[m], nperm)
        if r is None:
            continue
        res[typ] = r
        EXL[typ] = np.bincount(r["li"], weights=r["ex"], minlength=nL)
        NL[typ] = np.bincount(r["li"], minlength=nL).astype(float)
    Bi = rng.integers(0, nL, size=(nboot, nL))             # leaf-cluster bootstrap
    Tb = {}
    for typ in res:
        s, n = EXL[typ][Bi].sum(1), NL[typ][Bi].sum(1)
        Tb[typ] = np.where(n > 0, s / np.maximum(n, 1), np.nan)
    return dict(res=res, Tb=Tb, ntrain=int(tm.sum()), nL=nL)

def pge(d):
    d = d[np.isfinite(d)]
    return (1 + np.sum(d >= 0)) / (1 + len(d))

def betas(R, typ):
    res, Tb = R["res"], R["Tb"]
    if typ not in res or MID not in res or res[MID]["T"] <= 0:
        return float("nan"), np.array([])
    ok = Tb[MID] > 0
    bb = Tb[typ][ok] / Tb[MID][ok]
    return res[typ]["T"] / res[MID]["T"], bb[np.isfinite(bb)]

def ci(a):
    if len(a) < 20:
        return "[  n/a  ]"
    lo, hi = np.percentile(a, [2.5, 97.5]); return "[%5.2f,%5.2f]" % (lo, hi)

def table(R, label):
    print(f"[{label}] MID-trained PMI, test leaf held out; train_joins={R['ntrain']} leaves={R['nL']}")
    print("   type        N  T_mnats/join     z   p_perm   beta=T/T_MID  95%CI")
    for typ in range(6):
        if typ not in R["res"]:
            print(f"   {TYPES[typ]:7s}  (too few joins)"); continue
        r = R["res"][typ]; b, bb = betas(R, typ)
        print(f"   {TYPES[typ]:7s} {r['N']:5d} {1000*r['T']:10.2f} {r['z']:7.2f} {r['p']:8.4f} {b:8.2f}  {ci(bb)}")
    if BRK in R["res"]:
        for X in (MID, EDL, EDR, GAP):
            if X in R["res"]:
                d = R["Tb"][BRK] - R["Tb"][X]; d = d[np.isfinite(d)]
                lo, hi = np.percentile(1000 * d, [2.5, 97.5])
                print(f"   BREAK-{TYPES[X]:7s} {1000*(R['res'][BRK]['T']-R['res'][X]['T']):8.2f} mnats "
                      f"[{lo:7.2f},{hi:7.2f}]  P_boot(diff>=0)={pge(d):.4f}")

def verdict(R, alpha=0.025):
    res, Tb = R["res"], R["Tb"]
    if any(k not in res for k in (MID, EDL, EDR, BRK)):
        return "INCONCLUSIVE: missing join types"
    if res[MID]["p"] > 0.01:
        return "INCONCLUSIVE: interior association not established"
    b, bb = betas(R, BRK)
    if len(bb) < 20:
        return "INCONCLUSIVE: unstable bootstrap"
    lo, hi = np.percentile(bb, [2.5, 97.5])
    pL, pR = pge(Tb[BRK] - Tb[EDL]), pge(Tb[BRK] - Tb[EDR])
    g = ""
    if GAP in res:
        bg, bgg = betas(R, GAP)
        g = f"; GAP beta={bg:.2f} CI{ci(bgg)} P(BREAK>=GAP)={pge(Tb[BRK]-Tb[GAP]):.4f}"
    if hi < 0.5 and pL < alpha and pR < alpha:
        v = "RESET-LIKE at line breaks, beyond edge effects (proposal direction)"
    elif hi < 0.5:
        v = "BREAK attenuated but not below line-edge joins (edge effect, not break-specific)"
    elif lo > 0.5 and res[BRK]["p"] < 0.05:
        v = "CONTINUITY across line breaks (contradicts proposal)"
    elif hi < 1 and res[BRK]["p"] < 0.05:
        v = "PARTIAL attenuation"
    else:
        v = "INCONCLUSIVE"
    return f"{v}: beta_BREAK={b:.2f} CI[{lo:.2f},{hi:.2f}] P(B>=EDGE_L)={pL:.4f} P(B>=EDGE_R)={pR:.4f}{g}"

J = extract("W")
print("R47 COUNTER-TEST: final->initial association across line breaks vs within-line joins")
print("Statistic T = mean held-out PMI(final char, next initial char) minus its EXACT within-page")
print("permutation expectation (cancels line-start/line-end letter marginals). beta = T_type / T_MID.")
print("Uncertainty: join-level exclusion ([a:b], ?, @-codes, comma spaces); <-> treated as physical GAP.")
print("Decision: RESET-LIKE needs beta_BREAK upper CI<0.5 AND BREAK<EDGE_L,EDGE_R; CONTINUITY needs lower CI>0.5.")
print("No claim of decipherment; patterns only.\n")
print("=== MAIN (lenient, by Currier language; permutation within page) ===")
MAIN = {}
for Lg in ("A", "B"):
    mL = LL[J["ri"]] == Lg
    MAIN[Lg] = analyze(J, mL, 200, 500)
    table(MAIN[Lg], f"Currier {Lg}")
    print("   VERDICT", Lg, ":", verdict(MAIN[Lg]))
sys.stdout.flush()

print("\n=== MESSAGE-FREE CONTROLS (generator calibration: continuous should give beta~1, reset beta~0) ===")
for R in recs:
    R["W_cont"], R["W_reset"], R["W_shuf"] = list(R["W"]), list(R["W"]), list(R["W"])
for Lg in ("A", "B"):
    idx = [i for i, R in enumerate(recs) if R["L"] == Lg]
    m = (J["t"] == MID) & (LL[J["ri"]] == Lg)
    Cn = np.zeros((26, 26)); np.add.at(Cn, (J["x"][m], J["y"][m]), 1.0)
    words = [w for i in idx for w, c in zip(recs[i]["W"], recs[i]["C"]) if c]
    pools = defaultdict(list)
    for w in words:
        pools[ord(w[0]) - 97].append(w)
    has = np.array([len(pools[c]) > 0 for c in range(26)])
    lastok = int(np.flatnonzero(has).max())
    Pm = (Cn + 0.5) * has[None, :]; Pm /= Pm.sum(1, keepdims=True); cum = np.cumsum(Pm, 1)
    init = [recs[i]["W"][0] for i in idx if recs[i]["C"][0]]
    for mode in ("cont", "reset"):
        prev, pf = None, None
        for i in idx:
            R = recs[i]; out = []
            for j in range(len(R["W"])):
                if pf != R["folio"]:
                    w = words[rng.integers(len(words))]
                elif j == 0 and mode == "reset":
                    w = init[rng.integers(len(init))]
                else:
                    c = int(np.searchsorted(cum[ord(prev[-1]) - 97], rng.random(), side="right"))
                    if c > 25 or not has[c]:
                        c = lastok
                    pl = pools[c]; w = pl[rng.integers(len(pl))]
                out.append(w); prev, pf = w, R["folio"]
            R["W_" + mode] = out
byf = defaultdict(list)
for i, R in enumerate(recs):
    for j, c in enumerate(R["C"]):
        if c:
            byf[R["folio"]].append((i, j))
for f, sl in byf.items():
    ws = [recs[i]["W"][j] for i, j in sl]
    pm = rng.permutation(len(ws))
    for (i, j), kk in zip(sl, pm):
        recs[i]["W_shuf"][j] = ws[kk]
for mode, lab in (("W_cont", "Markov continuous"), ("W_reset", "Markov line-reset"), ("W_shuf", "word-shuffled in page")):
    Js = extract(mode)
    for Lg in ("A", "B"):
        Rm = analyze(Js, LL[Js["ri"]] == Lg, 50, 300)
        parts = []
        for typ in (MID, BRK, GAP, EDL):
            if typ in Rm["res"]:
                r = Rm["res"][typ]; b, bb = betas(Rm, typ)
                parts.append(f"{TYPES[typ]} T={1000*r['T']:.1f} p={r['p']:.3f} b={b:.2f}{ci(bb)}")
        print(f"  {lab:22s} {Lg}: " + " | ".join(parts))
sys.stdout.flush()

print("\n=== SENSITIVITY: strict whole-line exclusion; near-copy joins (edit<=1) removed ===")
for Lg in ("A", "B"):
    mL = LL[J["ri"]] == Lg
    print("  STRICT", Lg, ":", verdict(analyze(J, mL & J["st"], 100, 300)))
    print("  NOCOPY", Lg, ":", verdict(analyze(J, mL & ~J["nr"], 100, 300)))

print("\n=== DO BREAKS HAVE THEIR OWN (DIFFERENT) ASSOCIATION? equal training size ===")
for Lg in ("A", "B"):
    mL = LL[J["ri"]] == Lg
    nb = int(((J["t"] == BRK) & mL).sum())
    mids = np.flatnonzero((J["t"] == MID) & mL)
    sel = np.zeros(len(J["t"]), bool)
    sel[rng.choice(mids, size=min(nb, len(mids)), replace=False)] = True
    Rs = analyze(J, mL, 100, 300, train_sel=sel, types=(MID, BRK))
    Rb = analyze(J, mL, 100, 300, train_type=BRK, types=(MID, BRK, GAP))
    f = lambda R, t: (f"T={1000*R['res'][t]['T']:.1f} p={R['res'][t]['p']:.3f}" if t in R["res"] else "n/a")
    print(f"  {Lg}: train MID(n={nb}) -> MID {f(Rs, MID)}, BREAK {f(Rs, BRK)} | "
          f"train BREAK(n={nb}) -> BREAK {f(Rb, BRK)}, MID {f(Rb, MID)}, GAP {f(Rb, GAP)}")

print("\n=== JOINT STRATA L/H/I (own training per stratum; Bonferroni over eligible strata) ===")
elig = []
for g in sorted(set(zip(LL, HH, II))):
    m = (LL[J["ri"]] == g[0]) & (HH[J["ri"]] == g[1]) & (II[J["ri"]] == g[2])
    nmid, nbrk = int(((J["t"] == MID) & m).sum()), int(((J["t"] == BRK) & m).sum())
    if g[1].isdigit() and nmid >= 300 and nbrk >= 40:
        elig.append((g, m))
    else:
        print(f"  skip {'/'.join(g)} MID={nmid} BREAK={nbrk}")
K = max(1, len(elig))
print(f"  eligible strata K={len(elig)}; alpha per stratum={0.05/K:.4f} (one-sided 0.025/K for contrasts)")
for g, m in elig:
    Rg = analyze(J, m, 100, 300)
    rM, rB = Rg["res"].get(MID), Rg["res"].get(BRK)
    if rM is None or rB is None:
        print("  ", "/".join(g), "insufficient"); continue
    print(f"  {'/'.join(g)} MID N={rM['N']} T={1000*rM['T']:.1f} p={min(1,K*rM['p']):.3f} | "
          f"BREAK N={rB['N']} T={1000*rB['T']:.1f} p_adj={min(1,K*rB['p']):.3f}")
    print("     ", verdict(Rg, alpha=0.025 / K))

print("\n=== SCREENING ===")
for Lg in ("A", "B"):
    rs = [R for R in recs if R["L"] == Lg]
    mL = LL[J["ri"]] == Lg
    print(f"  {Lg}: P-lines={len(rs)} strict-clean={sum(R['strict'] for R in rs)} "
          f"lines_with_<->={sum('|' in R['S'] for R in rs)} comma_spaces={sum(R['S'].count(',') for R in rs)} "
          f"unclean_words={sum(len(R['C'])-sum(R['C']) for R in rs)}")
    print("     joins:", {TYPES[t]: int(((J['t'] == t) & mL).sum()) for t in range(6)},
          "strict:", {TYPES[t]: int(((J['t'] == t) & mL & J['st']).sum()) for t in range(6)})
print(f"\nruntime {time.time()-T0:.1f}s")

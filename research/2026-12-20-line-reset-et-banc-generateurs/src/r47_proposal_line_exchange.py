import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ivtff
import os
import re
from collections import Counter, defaultdict
import numpy as np

CORPUS = os.environ["VOYNICH_CORPUS"]
pages, loci = ivtff.load(CORPUS)  # ported: honour VOYNICH_CORPUS (original used ivtff default path)

ALPHA = 0.05
SHRINK = 20.0
SCALE = 10
FRAME = ("LEFT", "BREAK", "RIGHT")
DIRECTION = (1, -1, 1)

bad = re.compile(r"[\[\]?*,]|<->")
word_ok = re.compile(r"[a-z]+")
Ptag = re.compile(r"P[A-Za-z0-9]*$")

def code(r):
    return str(r.get("code", "")).strip()

def body(r):
    return str(r.get("text", ""))

def group(r):
    return tuple(str(r.get(k, "?")) for k in ("L", "H", "I"))

def leafname(f):
    m = re.match(r"^f(\d+)", str(f))
    return int(m.group(1)) if m else None

def zeros():
    return np.zeros((26, 26), dtype=np.int64)

def ix(c):
    return ord(c) - ord("a")

# Use continuation codes where exposed by the parser.
# Otherwise require explicit paragraph markup in the corpus.
has_plus = any("+P" in code(r) for r in loci)
has_marks = (
    any("<%>" in body(r) for r in loci)
    and any("<$>" in body(r) for r in loci)
)

hist = defaultdict(zeros)
leaf_hist = defaultdict(zeros)
blocks = defaultdict(list)
screen = defaultdict(Counter)
codes = Counter()
run = []
prev = None

for r in loci:
    c = code(r)
    tag = Ptag.search(c)
    g = group(r)
    L, H, I = g
    f = str(r.get("folio", ""))
    leaf = leafname(f)
    t = body(r)
    w = tuple(r.get("words", []))

    eligible = (
        tag is not None
        and L in ("A", "B")
        and H.isdigit()
        and I not in ("", "?", "@", "None")
        and leaf is not None
    )

    if not eligible:
        prev = None
        run = []
        continue

    codes[c] += 1
    screen[g]["P"] += 1

    if bad.search(t):
        screen[g]["uncertain"] += 1
        prev = None
        run = []
        continue

    if len(w) < 4 or not all(word_ok.fullmatch(x) for x in w):
        screen[g]["other_drop"] += 1
        prev = None
        run = []
        continue

    screen[g]["clean"] += 1

    # Only fully interior joins enter training.
    # These counts are invariant under each proposed exchange.
    for a, b in zip(w[1:-2], w[2:-1]):
        x, y = ix(a[-1]), ix(b[0])
        hist[g][x, y] += 1
        leaf_hist[g, leaf][x, y] += 1

    key = (g, f, tag.group(0))
    continuation = (
        prev is not None
        and prev[0] == key
        and "<$>" not in prev[1]
        and "<%>" not in t
        and (("+P" in c) if has_plus else has_marks)
    )

    if not continuation:
        run = []

    run.append(w)
    prev = (key, t)

    if len(run) == 4:
        blocks[g].append((leaf, tuple(run)))
        # Share only the anchor, never an affected join.
        run = run[-1:]

def near(a, b):
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    if len(a) < len(b):
        a, b = b, a
    return any(a[:i] + a[i+1:] == b for i in range(len(a)))

def frames(rows):
    a, b, c, d = rows
    return (
        [(r[-2], r[-1]) for r in (a, b, c)],
        [(a[-1], b[0]), (b[-1], c[0]), (c[-1], d[0])],
        [(r[0], r[1]) for r in (b, c, d)]
    )

def score_matrix(g, leaf):
    n = (hist[g] - leaf_hist[g, leaf]).astype(float)
    q = (n.sum(axis=0) + 1.0) / (n.sum() + 26.0)
    p = (n + SHRINK*q) / (n.sum(axis=1, keepdims=True) + SHRINK)
    return np.log(p / q)

tests = defaultdict(list)
cache = {}

for g in sorted(blocks):
    for leaf, rows in blocks[g]:
        if (g, leaf) not in cache:
            cache[g, leaf] = score_matrix(g, leaf)
        M = cache[g, leaf]
        ds = []
        copyfree = True

        for pairs in frames(rows):
            left = [a for a, b in pairs]
            right = [b for a, b in pairs]

            # Original assignment is 0->0, 1->1, 2->2.
            # Exchanging the two intervening passages gives
            # 0->1, 1->2, 2->0, preserving all endpoint counts.
            original = sum(
                M[ix(left[i][-1]), ix(right[i][0])]
                for i in range(3)
            )
            exchanged = sum(
                M[ix(left[i][-1]), ix(right[(i+1) % 3][0])]
                for i in range(3)
            )
            ds.append(float(original - exchanged))

            # Check the whole endpoint cross-product, so the
            # sensitivity filter does not depend on orientation.
            if any(near(a, b) for a in left for b in right):
                copyfree = False

        tests[g].append((leaf, ds, copyfree))

def logistic(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -60, 60)))

def distribution(weights, probs):
    # Exact distribution of a weighted sum of independent
    # Bernoulli choices under the specified conditional generator.
    p = np.array([1.0])
    for w, q in zip(weights, probs):
        w = int(w)
        if w == 0:
            continue
        z = np.zeros(len(p) + w)
        z[:len(p)] += p * (1.0 - q)
        z[w:] += p * q
        p = z
    return p / p.sum()

def tails(p, direction):
    if direction > 0:
        return np.cumsum(p[::-1])[::-1]
    return np.cumsum(p)

K = max(1, len(tests))
cut = ALPHA / K
reverse_cut = ALPHA / (3*K)

def evaluate(records, j):
    sign = DIRECTION[j]
    d = np.array([r[1][j] for r in records], dtype=float)
    copies = np.array([r[2] for r in records], dtype=bool)
    weights = np.rint(SCALE * np.abs(d)).astype(int)
    wins = (d > 0).astype(float)
    total = int(weights.sum())
    observed = int(weights @ wins)

    probs = [
        np.full(len(d), 0.5),
        logistic(0.5*np.abs(d)),
        logistic(np.abs(d))
    ]
    laws = [distribution(weights, p) for p in probs]
    desired = tails(laws[1], sign)
    opposite = tails(laws[1], -sign)

    alternative = laws[2] if sign > 0 else laws[0]
    contrary = laws[0] if sign > 0 else laws[2]

    power = alternative[desired <= cut].sum()
    reverse_power = contrary[opposite <= reverse_cut].sum()

    delta = sign * weights * (wins - probs[1])
    byleaf = defaultdict(float)
    for rec, x in zip(records, delta):
        byleaf[rec[0]] += float(x)

    stable = (
        len(byleaf) >= 2
        and delta.sum() - max(byleaf.values()) > 1e-10
    )

    denom = total if total else np.nan
    copyden = weights[copies].sum()
    copy_margin = (
        float(delta[copies].sum() / copyden)
        if copyden else np.nan
    )

    return dict(
        n=int((weights > 0).sum()),
        observed=observed / denom,
        half=float(weights @ probs[1] / denom),
        full=float(weights @ probs[2] / denom),
        p=float(desired[observed]),
        reverse=float(opposite[observed]),
        p_reset=float(tails(laws[0], 1)[observed]),
        p_full=float(tails(laws[2], -1)[observed]),
        power=float(power),
        reverse_power=float(reverse_power),
        stable=stable,
        copy_n=int(((weights > 0) & copies).sum()),
        copy_margin=copy_margin
    )

results = {}
for g, records in sorted(tests.items()):
    s = [evaluate(records, j) for j in range(3)]
    joint = min(1.0, K * max(x["p"] for x in s))
    reverse = min(1.0, 3*K * min(x["reverse"] for x in s))
    stable = all(x["stable"] for x in s)
    copy_ok = all(x["copy_margin"] > 0 for x in s)
    results[g] = (s, joint, reverse, stable, copy_ok)

print("R47: INTACT-LINE EXCHANGE AND DISPLACED CUTS")
print("Corpus", os.path.basename(CORPUS))
print("Null models: reset beta=0, half=0.5, full Markov=1")
print("Prediction: LEFT > half, BREAK < half, RIGHT > half")
print("Conditional weighted tests; joint strata correction K =", len(tests))
print("Training excludes entire physical test leaf.")
print("Rates are weighted preferred-order wins, not raw accuracy.")
print("MAIN RESULTS: L/H/I blocks leaves LEFT BREAK RIGHT "
      "joint_adj reverse_adj leaf_stable copy_direction")

for g, (s, joint, reverse, stable, copy_ok) in results.items():
    records = tests[g]
    rates = " ".join("%.3f" % x["observed"] for x in s)
    print("/".join(g), len(records), len({r[0] for r in records}),
          rates, "%.5g" % joint, "%.5g" % reverse,
          stable, copy_ok)

if not results:
    print("NO ELIGIBLE BLOCKS - inspect paragraph codes and screening.")

print("SUPPORT strata:",
      ["/".join(g) for g, x in results.items() if x[1] <= ALPHA])
print("SUPPORT with leaf and copy-direction checks:",
      ["/".join(g) for g, x in results.items()
       if x[1] <= ALPHA and x[3] and x[4]])
print("OPPOSITE-EVIDENCE strata:",
      ["/".join(g) for g, x in results.items() if x[2] <= ALPHA])
sys.stdout.flush()

print("\nFRAME DETAILS")
print("N=informative blocks; O=observed; H=half; F=full")
print("pH=predicted tail vs half; pOpp=opposite tail vs half")
print("p0=upper tail vs reset; p1=lower tail vs full")
print("Pow=endpoint power; RevPow=opposite endpoint power")
print("CF=copy-free N; CFmargin=directional excess over half")
for g, (s, joint, reverse, stable, copy_ok) in results.items():
    for name, x in zip(FRAME, s):
        print(
            "/".join(g), name,
            ("N={n} O={observed:.3f} H={half:.3f} F={full:.3f} "
             "pH={p:.4g} pOpp={reverse:.4g} "
             "p0={p_reset:.4g} p1={p_full:.4g} "
             "Pow={power:.2f} RevPow={reverse_power:.2f} "
             "LOO={stable} CF={copy_n} CFmargin={copy_margin:.3f}"
             ).format(**x)
        )

print("\nSCREENING")
print("Continuation codes available:", has_plus,
      "explicit paragraph markers available:", has_marks)
print("Observed P codes:", dict(codes))
print("L/H/I P_loci uncertain other_drop clean train_joins blocks")
for g, z in sorted(screen.items()):
    print("/".join(g), z["P"], z["uncertain"], z["other_drop"],
          z["clean"], int(hist[g].sum()), len(blocks[g]))

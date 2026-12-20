"""Transparent R8 reader and support diagnostics. No use of insertion markers."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
import sys

import verifier

HERE = Path(__file__).resolve().parent
DROP = ("otedy", "qokedy", "qokedy")
# Do not share the unit splitter with either generator or second reader.
GROUPS = ("cth", "ckh", "cph", "cfh", "ch", "sh", "iii", "ii", "eee", "ee")


def strip(w):
    for start in ("qo", "o"):
        if w.startswith(start) and len(w) > len(start) + 1 and w[len(start)] in "ktl":
            return w[len(start):]
    return w


def units(raw):
    w = strip(raw)
    result = []
    while w:
        candidate = next((g for g in GROUPS if w.startswith(g)), w[0])
        result.append(candidate)
        w = w[len(candidate):]
    return tuple(result)


def similarity(first, second):
    x, y = units(first), units(second)
    if x == y:
        return 0.0
    lcp = 0
    for a, b in zip(x, y):
        if a != b:
            break
        lcp += 1
    return lcp / min(len(x), len(y))


def common(a, b):
    def find(reading):
        data = defaultdict(list)
        for sheet, hand, loc, tokens in reading:
            for j in range(1, len(tokens) - 3):
                if all(tokens[j - 1:j + 4]):
                    t = tuple(tokens[j:j + 3])
                    if t != DROP:
                        data[(sheet, hand, loc, t)].append((tokens[j-1], tokens[j+3]))
        return {key: value[0] for key, value in data.items() if len(value) == 1}
    x, y = find(a), find(b)
    groups = defaultdict(list)
    for key, flank in x.items():
        if key in y:
            sheet, hand, loc, t = key
            groups[t].append((sheet, loc, hand, flank, y[key]))
    return groups


def measure(readings, *, evaluate=True, detail=None):
    count = same = 0
    types = 0
    sheets, lines = set(), set()
    book = [[], []]
    for triple, entries in common(*readings).items():
        deltas = [[], []]
        n = 0
        for u, v in combinations(entries, 2):
            if u[0] == v[0]:
                continue
            count += 1
            n += 1
            lines.update([u[1], v[1]])
            sheets.update([u[0], v[0]])
            same += int(u[2] == v[2])
            if evaluate:
                for e in range(2):
                    l1, r1 = u[3 + e]
                    l2, r2 = v[3 + e]
                    left, right = similarity(l1, l2), similarity(r1, r2)
                    deltas[e].append(left - right)
                    if detail is not None:
                        detail.append([" ".join(triple), u[1], v[1], ("ZL", "IT")[e],
                                       l1, l2, r1, r2, left, right, left - right])
        if n:
            types += 1
            if evaluate:
                for e in range(2):
                    book[e].append(math.fsum(deltas[e]) / n)
    out = dict(pairs=count, types=types, lines=len(lines), sheets=len(sheets),
               same_hand=same)
    if evaluate:
        check = verifier.measure(readings)
        for k in ("pairs", "types", "lines", "sheets"):
            if check[k] != out[k]:
                raise ArithmeticError("Reader mismatch: " + k)
        if not types:
            raise ArithmeticError("No score. Stop.")
        for e, name in enumerate(("zl", "it")):
            val = math.fsum(book[e]) / types
            if abs(check["scores"][e] - val) > 1e-10:
                raise ArithmeticError("Reader disagreement")
            out[name] = round(val, 12)
        out["S"] = min(out["zl"], out["it"])
    return out


def shape(rows):
    h = sha256()
    for s, k, i, row in rows:
        mask = "".join("1" if w else "0" for w in row)
        h.update(f"{s}/{k}/{i}/{mask}\n".encode("ascii"))
    return h.hexdigest()


def audit_view(rows):
    windows = Counter()
    line_windows = Counter()
    letters = Counter()
    words = Counter()
    freq = defaultdict(Counter)
    n = q = length = eligible = pre = 0
    preceding = defaultdict(Counter)
    for sheet, hand, address, row in rows:
        for j, word in enumerate(row):
            if not word:
                continue
            n += 1
            length += len(word)
            q += word.startswith("qo")
            letters[hand] += len(word)
            words[hand] += 1
            freq[hand][word] += 1
            stem = strip(word)
            if len(stem) >= 2 and stem[0] in "ktl":
                eligible += 1
                pre += int(stem != word)
                if j and row[j-1] and row[j-1][-1] in ("n", "l"):
                    preceding[row[j-1][-1]][stem != word] += 1
        for a, b, c in zip(row, row[1:], row[2:]):
            if a and b and c:
                windows[a, b, c] += 1
                line_windows[address, a, b, c] += 1
    def ratio(k):
        return preceding[k][True] / sum(preceding[k].values())
    out = dict(tokens=n, repeat=sum(v for v in windows.values() if v >= 2),
               multi=sum(v > 2 for v in windows.values()), length=length/n,
               pre=pre/eligible, nl=ratio("n") - ratio("l"), qo=q/n,
               handgap=letters["3"]/words["3"] - letters["2"]/words["2"])
    for hand in ("2", "3"):
        out["conc" + hand] = sum(m*m for m in freq[hand].values()) / words[hand]**2
    return out, line_windows


def assess(readings, *, evaluate, detail=None):
    out = measure(readings, evaluate=evaluate, detail=detail)
    windows = []
    for name, rows in zip(("a", "b"), readings):
        data, counts = audit_view(rows)
        windows.append(counts)
        out.update({name + "_" + key: (round(x, 12) if isinstance(x, float) else x)
                    for key, x in data.items()})
    agree = sum((windows[0] & windows[1]).values()) / sum(windows[0].values())
    out["agreement"] = round(agree, 12)
    out["adequate"] = int(out["pairs"] >= 20 and out["types"] >= 15 and out["sheets"] >= 8)
    return out


def score(payload, lock):
    if set(payload) != {"id", "a", "b"}:
        raise ValueError("Invalid request")
    readings = payload["a"], payload["b"]
    if [shape(r) for r in readings] != lock["shape"]:
        raise ValueError("Layout differs")
    out = assess(readings, evaluate=True)
    out["id"] = payload["id"]
    out["prediction"] = bool(out["adequate"] and out["S"] > lock["threshold"])
    return out


if __name__ == "__main__":
    lock = json.loads((HERE / "threshold.json").read_bytes())
    for raw in sys.stdin:
        response = score(json.loads(raw), lock)
        print(json.dumps(response, sort_keys=True, allow_nan=False), flush=True)

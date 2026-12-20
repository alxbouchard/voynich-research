"""Separate ASCII parser and arithmetic for the two primary registers.

No import from the measuring, parsing, or scoring modules. This cross-check
was written here after seeing the results. It is not an external replication.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import re
import csv
import json

RESULT = Path(__file__).resolve().parent / "results"
PINS = {
    "ZL": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "IT": ("IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
}


def require(test, msg):
    if not test:
        raise ValueError(msg)


def csvdata(subpath):
    with (RESULT / subpath).open("r", encoding="ascii", newline="") as source:
        return list(csv.DictReader(source))


def clean(w):
    return w.isalpha() and w.islower() and w.isascii()


def blanks(words, before):
    """A literal decision list, with base factors scaled by 20, 20 and 20."""
    require(all(c in ".," for c in before[1:]), "A gap was left visible")
    options = {}
    width = len(words)-1
    for i in range(1, len(words)):
        if "," in before[i:i+2]:
            continue
        left, right = words[i-1:i+1]
        if not clean(left) or not clean(right) or right.startswith(tuple("ktpf")):
            continue
        band = sum(5*(i-1) >= t*width for t in (1, 2, 3, 4))
        size = sum(len(right) >= t for t in (3, 4, 6, 8))
        prev = 23 if left.endswith(("n", "y")) else 16 if left.endswith(("l", "r")) else 20
        base = (6, 17, 33, 29, 21)[band]*(13, 16, 20, 28, 26)[size]*prev*125
        for starts, line, kind in (
                (("q",), 140, "q"), (("d",), 120, "d"),
                (("yk", "yt"), 200, "yG"), (("y",), 600, "y"),
                (("ok", "ot"), 100, "oG"), (("o",), 200, "o"),
                (("ch", "sh"), 50, "bench"), (("s",), 200, "s"),
                (("ckh", "cth", "cph", "cfh"), 20, "BG"), (("",), 25, "other")):
            if right.startswith(starts):
                break
        favor = 300 if right[0] == "y" or (right[0] == "s" and right[:2] != "sh") else 100
        avoid = 35 if right[0] == "q" else 100
        gap = avoid*favor//100
        options[i] = (kind, base*100, base*line, (base*line+base*100)//2,
                      base*gap, 1, base*favor, base*avoid)
    return options


def read(data, ed):
    name, pin = PINS[ed]
    raw = (data/name).read_bytes()
    require(sha256(raw).hexdigest() == pin, "Wrong edition " + name)
    gaps, candidates, counted, lines = [], [], Counter(), []
    cells = {t: defaultdict(lambda: defaultdict(list)) for t in ("Y", "Q", "3", "short")}
    positions = {}
    snapshots = {}
    for n, line in enumerate(raw.decode("ascii").splitlines(), 1):
        if not line.startswith("<"):
            continue
        address, tag, text = line[1:].partition(">")
        if "," not in address:
            page = address
            meta = {m[1]: m[3] for m in re.findall(r"\$[A-Z]=[^\s>]", text)}
            continue
        locus, marker = address.split(",", 1)
        if marker[1:] != "P0":
            continue
        require(locus.split(".")[0] == page and locus not in snapshots, address)
        if "<@H=" in text:
            meta["H"] = text.split("<@H=")[1][0]
        quire, sheet = meta["Q"], meta["Q"]+meta["B"]
        group, hand, section = meta.get("L", "?"), meta["H"], meta["I"]
        status = "opening" if "<%>" in text else "same_line" if marker[0] == "=" else "continued"
        counted[status+"_lines"] += 1
        body = re.sub(r"<(?!-|~).*?>", "", text).strip()
        words, before = [], ["L"]
        start = 0
        for m in re.finditer(r"[.,]|<[-~]>", body):
            words.append(body[start:m.start()])
            before.append({"<->": "D", "<~>": "U"}.get(m[0], m[0]))
            start = m.end()
        words.append(body[start:])
        require(all(words) and all("<" not in w and ">" not in w for w in words), address)
        snapshots[locus] = (n, words, before)
        keep = status == "continued" and quire not in ("A", "C", "H")
        for i, (w, edge) in enumerate(zip(words, before)):
            role = "M" if edge == "." else edge
            final = i == len(words)-1
            ok = (clean(w) and (final or before[i+1] not in (",", "U"))
                  and (i == 0 or (edge in (".", "D") and clean(words[i-1]))))
            if edge in ("D", "U"):
                first = w[0] if clean(w[0]) else "?"
                next_c = words[i+1][0] if (not final and before[i+1] in ".,"
                                          and clean(words[i+1])) else "-"
                gaps.append((locus, n, sheet, status, edge, i+1, first, int(clean(w)),
                             int(first in "ktpf"), int(ok), next_c))
                counted[status+"_"+edge] += 1
            if not (keep and ok and group in ("A", "B") and hand in set("12345")
                    and section in set("ABCHPSTZ")):
                continue
            if i > 0 and not any(g in w for g in "ktpf"):
                # A literal prefix followed by ch/sh and at least one more letter.
                # Bare sh... starts with s. It must keep both characters here.
                if w.startswith(("ch", "sh")):
                    start, rest = "", w
                else:
                    start, rest = w[0], w[1:]
                if start in ("", "s", "d", "y") and len(rest)>2 and rest.startswith(("ch", "sh")):
                    prev = "Y" if words[i-1].endswith("y") else "N"
                    ident = f"{locus}.w{i+1}"
                    key = (sheet, rest, group, hand, section, str(int(final)), prev)
                    val = (ident, n, sheet, role, start, rest)
                    cells["short"][key][role].append(val)
                    positions["short", ident] = (len(words), key, sheet, role, start)
            prefix = "qo" if w[:2] == "qo" else w[0]
            tail = w[len(prefix):]
            if prefix not in ("qo", "o", "y") or len(tail)<2 or tail[0] not in "kt":
                continue
            ident = f"{locus}.w{i+1}"
            for t in ("Y", "Q", "3"):
                if t == "Y" and (role == "L" or prefix == "qo"):
                    continue
                if t == "Q" and role == "M":
                    continue
                prev = ("Y" if words[i-1][-1] == "y" else "N") if t == "Y" else "*"
                key = (quire, tail, group, hand, section, str(int(final)), prev)
                val = (ident, n, sheet, role, prefix, tail)
                cells[t][key][role].append(val)
                positions[t, ident] = (len(words), key, sheet, role, prefix)
        if keep and before.count("D") == 1 and "U" not in before:
            blind = ["." if b == "D" else b for b in before]
            answers = blanks(words, blind)
            true = before.index("D")
            if true in answers and len(answers)>1:
                for i, (category, *values) in answers.items():
                    candidates.append((locus, i, category, int(i == true), *values))
                lines.append((locus, n, sheet, group, hand, section, int("," in blind),
                              len(words), len(answers), true, answers[true][0]))
    return gaps, candidates, counted, lines, cells, positions, snapshots


def equivalent(want, saved, name):
    require(len(want) == len(saved), (name, "length", len(want), len(saved)))
    for i, (a, b) in enumerate(zip(want, saved), 2):
        require(tuple(map(str, a)) == tuple(b)[:len(a)], (name, i, a, tuple(b)[:len(a)]))


def run(data):
    sources = {ed: read(data, ed) for ed in PINS}
    totals = Counter()
    for ed, (gaps, candidates, counted, lines, cells, positions, snapshots) in sources.items():
        other = sources["IT" if ed == "ZL" else "ZL"][5]
        root = "observed/" + ed + "_"
        for prefix, vector in (("interruptions", gaps), ("candidates", candidates), ("lines", lines)):
            equivalent(vector, [r.values() for r in csvdata(root+prefix+".csv")], prefix)
            totals[prefix] += len(vector)
        totals["P0"] += len(snapshots)
        inv = json.loads((RESULT / "observed/inventory.json").read_text("ascii"))[ed]
        require(all(inv[k] == v for k, v in counted.items()), "Line inventory")
        for status in ("continued", "opening", "same_line"):
            for g in "DU":
                part = [x for x in gaps if x[3:5] == (status, g)]
                stem = status+"_"+g
                require(len(part) == inv.get(stem, 0) and
                        sum(x[6] == "?" for x in part) == inv[stem+"_unknown_initial"] and
                        sum(x[8] for x in part) == inv[stem+"_bare"], stem)
        for test, roles in (("Y", "DM"), ("Q", "LD"), ("3", "DML"), ("short", "DM")):
            keys = sorted(k for k, v in cells[test].items() if set(v) == set(roles))
            members = []
            file = "short/"+ed if test == "short" else root+test
            loc_lines = {r[0] for r in lines}
            if test == "short":
                table = csvdata(file+"_cells.csv")
                equivalent([(i, k[0][0], *k) for i, k in enumerate(keys, 1)],
                           [r.values() for r in table], test)
            elif test == "3":
                table = csvdata("three/"+ed+"_cells.csv")
                require(len(table) == len(keys), "Triplet count")
            else:
                table = csvdata(root+test+"_cells.csv")
                equivalent([(i, *k) for i, k in enumerate(keys, 1)], [r.values() for r in table], test)
            for i, key in enumerate(keys, 1):
                for role in roles:
                    selected = cells[test][key][role]
                    if test == "3":
                        row = table[i-1]
                        require(tuple(row.values())[:6] == key[:-1], "Triplet key")
                        require([x[0] for x in selected] == row[role+"_loci"].split(), "Triplet sites")
                        for f in ("o", "y", "qo"):
                            require(int(row[role+"_"+f]) == sum(x[4] == f for x in selected), key)
                    else:
                        for v in selected:
                            index = test, v[0]
                            member = (i, *v, int(positions[index] == other.get(index)))
                            if test == "short":
                                require(all((t, v[0]) not in positions for t in ("Y", "Q")), index)
                                member += (int(v[0].rsplit(".", 1)[0] in loc_lines),)
                            members.append(member)
            if test != "3":
                equivalent(members, [r.values() for r in csvdata(file+"_members.csv")], test)
                totals["members"] += len(members)
            else:
                totals["triplets"] += len(keys)
        print(ed, len(snapshots), "P0", len(gaps), "D/U rows", len(lines),
              "trials", len(candidates), "candidates")
    print("Reparsed from ASCII", dict(totals))
    return totals


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    run(parser.parse_args().data)

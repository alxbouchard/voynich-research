"""Exploratory falsification check outside all four literal EVA characters."""
from argparse import ArgumentParser
from collections import defaultdict, Counter
from dataclasses import replace
from pathlib import Path
import json
import random
import re

from corpus import FILES, INI, Site, check, dump, records, shape, sites, strata, table
from matched import decide, detail, result
from locate import examples

ARMS = ("ordinary", "panel", "copies", "reverse", "shield", "moderate", "strong")
TAG = re.compile("([dys]?)((?:ch|sh)[a-z]+)").fullmatch


def parse(word):
    if not set(word).isdisjoint(INI):
        return None
    match = TAG(word)
    if match:
        return match.groups()
    return None


def markers(lines, masked=False, pilot=False):
    for a in lines:
        if (not a.regular or a.pilot != pilot or a.currier not in "AB"
                or a.section not in "ABCHPSTZ" or a.hand not in "12345"):
            continue
        for j, word in enumerate(a.words):
            role = a.role(j)
            if role not in ("D", "M") or not a.readable(j):
                continue
            parsed = parse(word)
            if parsed:
                first, tail = parsed
                yield Site(a, j, role, tail, "?" if masked else first,
                           "Y" if a.words[j-1].endswith("y") else "N", int(j == len(a.edges)))


def measured(group, exact=False):
    # Reuse the original binary estimator after replacing the three markers by 1.
    return result({k: tuple([replace(s, prefix="y" if s.prefix else "o") for s in arm]
                            for arm in arms) for k, arms in group.items()}, "Y", exact)


def test_syntax():
    for tail in ("cho", "cheey", "shol", "shdy"):
        for prefix in ("", "s", "y", "d"):
            check(parse(prefix+tail) == (prefix, tail), "Simple prefix")
            for g in INI:
                for w in (g+tail, tail+g, tail[:2]+g+tail[2:]):
                    check(not parse(prefix+w), "Literal exclusion")
    for w in ("sh", "dch", "yshedy?", "odchee", "yychar", "yshodaiin,", "[cho]", "s", "ochol"):
        check(parse(w) is None, w)


def fake(rng, cells, mode):
    ps, copies = {}, {}
    rows = []
    for key, pair in cells.items():
        base = rng.uniform(.01, .09)
        a, b = pair
        hits = []
        for arm, side in enumerate(pair):
            n = 0
            for s in side:
                panel = s.line.page
                p = base
                if mode == "panel":
                    if panel not in ps:
                        ps[panel] = rng.random() < .2
                    p += .18*ps[panel]
                if arm == 1 and mode == "reverse":
                    p += .30
                if arm == 0:
                    p += {"strong": .40, "moderate": .15}.get(mode, 0)
                event = rng.random() < p
                if mode == "copies":
                    label = (key, panel)
                    if label not in copies:
                        copies[label] = (rng.random() < .40, rng.random() < p)
                    if copies[label][0]:
                        event = copies[label][1]
                first = rng.choice("dys") if event else ""
                batch = [first+s.base]
                if mode == "shield":
                    other = rng.choice(INI) + s.base
                    batch.append((rng.choice("dyso") if arm == 0 else "") + other)
                accepted = [p for word in batch if (p := parse(word)) is not None]
                check(accepted == [(first, s.base)], "Contamination")
                n += bool(accepted[0][0])
            hits.append(n)
        rows.append((len(a), len(b), *hits))
    return rows


def controls(ed, lines, out):
    cells = strata(markers(lines, masked=True), "Y", "sheet")
    info = shape(cells, "Y")
    check((info["restarts"], info["comparison"]) == {"ZL": (43, 115), "IT": (50, 164)}[ed],
          "Support changed")
    keys = [(k[0][0], *k[1:]) for k in cells]
    raw, counts = [], {}
    for i, arm in enumerate(ARMS):
        rng = random.Random(1120263001 + i + (100 if ed == "IT" else 0))
        n = 0
        for j in range(1, 1001):
            record = detail(keys, fake(rng, cells, arm))
            yes = int(decide(info, record))
            raw.append(dict(scenario=arm, repetition=j, diff=record["diff"], p=record["p"],
                            positive=record["positive"], negative=record["negative"],
                            lo_quire=record["min_without_quire"],
                            lo_tail=record["min_without_tail"], decision=yes))
            n += yes
        counts[arm] = n
    table(out, ed+"_controls.csv", raw)
    return dict(counts=counts, design=info, gate=counts["strong"] >= 800
                and max(counts[k] for k in ARMS[:5]) <= 50)


def primary(cells):
    # Match by sheet, aggregate/removal by quire. Retain sheet identity at the
    # end of the key so that same-tail strata on separate sheets never merge.
    return measured({(k[0][0], *k[1:], k[0]): pair for k, pair in cells.items()}, True)


def ident(s):
    return s.ident, s.key("Y", "sheet"), s.role, s.prefix, len(s.line.words)


def observe(ed, data, other_ids, control, out):
    all_sites = list(markers(data))
    lookup = {s.ident for t in ("Y", "Q") for s in sites(data, t)}
    check(all(s.ident not in lookup for s in all_sites), "Primary membership overlap")
    pilot = list(markers(data, pilot=True))
    counts = {r: {"total": sum(s.role == r for s in pilot),
                  "marked": sum(s.role == r and bool(s.prefix) for s in pilot)}
              for r in "DM"}
    trial = {t.loc for t in examples(data)}
    cells = strata(all_sites, "Y", "sheet")
    check(shape(cells, "Y") == control["design"], "Calibration scope")
    p = primary(cells)
    members, summaries = [], []
    for i, (key, pair) in enumerate(cells.items(), 1):
        sh, tail, currier, hand, section, final, previous = key
        a, b = pair
        summaries.append(dict(stratum=i, quire=sh[0], sheet=sh, tail=tail, currier=currier,
                              hand=hand, section=section, final=final, previous_y=previous,
                              first=len(a), second=len(b), target_first=sum(bool(s.prefix) for s in a),
                              target_second=sum(bool(s.prefix) for s in b)))
        for arm in pair:
            for s in arm:
                members.append(dict(stratum=i, id=s.ident, row=s.line.row, sheet=sh, position=s.role,
                                    prefix=s.prefix, tail=tail, common=int(ident(s) in other_ids),
                                    localization_line=int(s.line.loc in trial)))
    table(out, ed+"_members.csv", members)
    table(out, ed+"_cells.csv", summaries)
    diagnostics = {}
    for letter in "dys":
        diagnostics[letter] = measured({k: tuple([replace(s, prefix=s.prefix if s.prefix == letter else "")
                                                for s in side] for side in pair)
                                        for k, pair in cells.items()})
    for start in ("ch", "sh"):
        diagnostics[start] = measured({k: pair for k, pair in cells.items() if k[1].startswith(start)})
    for var in ("panel", "last_character", "no_comma", "distant", "clear_previous",
                "common", "unbroken_comparators"):
        group = defaultdict(lambda: ([], []))
        for s in all_sites:
            k = s.key("Y", "page" if var == "panel" else "sheet")
            a, i = s.line, s.j
            if var == "last_character":
                k = k+(a.words[i-1][-1],)
            if var == "no_comma" and "," in a.edges:
                continue
            if var == "distant" and s.role == "M" and (i<2 or any(e != "." for e in a.edges[i-2:i+1])):
                continue
            if var == "clear_previous" and i >= 2 and a.edges[i-2] in (",", "U"):
                continue
            if var == "common" and ident(s) not in other_ids:
                continue
            if var == "unbroken_comparators" and s.role == "M" and set(a.edges) & {"D", "U"}:
                continue
            group[k][int(s.role == "M")].append(s)
        diagnostics[var] = measured({k: pair for k, pair in group.items() if all(pair)})
    d = [m for m in members if m["position"] == "D"]
    flow = dict(available=Counter(s.role for s in all_sites), matched=Counter(m["position"] for m in members),
                matched_D_lines=len({m["row"] for m in d}),
                matched_D_rows_also_localized=len({m["row"] for m in d if m["localization_line"]}))
    return dict(primary=p, pilot=counts, diagnostics=diagnostics, flow=flow)


def run(data, out, apply=False):
    test_syntax()
    source = {e: records(data, e) for e in FILES}
    if not apply:
        out.mkdir(parents=True, exist_ok=False)
        c = {ed: controls(ed, lines, out) for ed, lines in source.items()}
        dump(out, "controls.json", c)
        print(c)
        return
    c = json.loads((out/"controls.json").read_text("ascii"))
    check(all(c[e]["gate"] for e in FILES), "Stop at controls")
    for x in ("observed.json", "IT_cells.csv", "ZL_cells.csv", "IT_members.csv", "ZL_members.csv"):
        check(not (out / x).exists(), "Choose clean directory")
    ids = {ed: set(map(ident, markers(lines))) for ed, lines in source.items()}
    d = {ed: observe(ed, lines, ids["IT" if ed == "ZL" else "ZL"], c[ed], out)
         for ed, lines in source.items()}
    d["both"] = all(d[e]["primary"]["pass"] for e in FILES)
    dump(out, "observed.json", d)
    print("Both", d["both"])


if __name__ == "__main__":
    arg = ArgumentParser(description=__doc__)
    arg.add_argument("data", type=Path)
    arg.add_argument("out", type=Path)
    arg.add_argument("--apply", action="store_true")
    opt = arg.parse_args()
    run(opt.data, opt.out, opt.apply)

"""Apply the pre-specified bound to the exact sixteen-form samples of study 132."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction

from bound135 import (HERE, OUT, Table, edge, lower_tail, minimum_restorations,
                      passes, statistic, union_edge, worst, write_csv, write_json)

sys.path.insert(0, str(HERE.parent / "2026-12-12-initiales-masquees" / "src"))
import corpus as iv

INPUT = HERE.parents[1] / "voynich_phase14" / "data"
ORIGINAL = HERE.parent / "2026-12-15-racines-et-table" / "resultats" / "middle_strata.csv"
STRATA_SHA = "1651bf639e36ca805aaab1e3a9e480188cef6e1d66a6107a62349b65cc81a8a9"
PATTERN = re.compile(r"(o|qo)(k|t)(ee?)(d?y)")
EDITIONS = ('IT', 'ZL', 'same')
KEYS = ('edition', 'page', 'lang', 'sheet', 'start', 'tall')
CELLS = ('e_y', 'e_dy', 'ee_y', 'ee_dy')
OPTIONS = ('observed', 'last', 'last_two')


@dataclass(frozen=True, slots=True)
class Entry:
    key: tuple
    word: str
    nfields: int
    label: str
    site: tuple


def smoke_tests():
    # Strict transcription rules, including an unresolved group and a weak gap.
    seq, cut = iv.split_fields('<%>qokedy<->okey<~>qotey.a,b.oteedy<$>', 'IT-char')
    assert seq == ('qokedy', 'okey', 'qotey', None, 'oteedy') and cut == (1, 2)
    assert [edge(seq, cut, i) for i in (0, 1, 2, 4)] == [
        (1, 'drawing'), (1, 'drawing'), (1, 'unknown'), (1, 'line')]
    assert not any(PATTERN.fullmatch(w) for w in ('qeey', 'qokeeedy', 'ok?y', 'oty'))
    assert PATTERN.fullmatch('qokeedy').groups() == ('qo', 'k', 'ee', 'dy')


def source(tr):
    return iv.read_pin(INPUT / iv.FNS[tr]).decode('latin-1').splitlines()


def extract(tr, metadata):
    out, counts = {}, Counter()
    seen = set()
    for line in source(tr):
        m = iv.LINE.match(line)
        if not m or m[4] != 'P0':
            continue
        page = m[1]
        v = metadata[page]
        if v.get('L') not in ('A', 'B'):
            continue
        loc = (page, m[2])
        assert loc not in seen
        seen.add(loc)
        words, cuts = iv.split_fields(m[5], tr + '-char')
        counts['p0_lines'] += 1
        counts['fields'] += len(words)
        for i, word in enumerate(words):
            if not word:
                counts['unresolved'] += 1
                continue
            match = PATTERN.fullmatch(word)
            if not match:
                counts['other_clear'] += 1
                continue
            start, tall, run, end = match.groups()
            key = (page, v['L'], v['Q'] + v['B'], start, tall)
            out[loc + (i,)] = Entry(key, word, len(words), run + '_' + end,
                                     edge(words, cuts, i))
    counts['targets'] = len(out)
    assert counts['fields'] == counts['unresolved'] + counts['other_clear'] + len(out)
    return out, counts


def datasets():
    metadata = {p[1]: dict(iv.META.findall(p[2]))
                for line in source('ZL') if (p := iv.PAGE.match(line))}
    data, coverage = {}, {}
    for tr in EDITIONS[:2]:
        data[tr], coverage[tr] = extract(tr, metadata)
    same = {}
    for loc, entry in data['IT'].items():
        match = data['ZL'].get(loc)
        if match and match.word == entry.word and match.nfields == entry.nfields:
            assert entry.key == match.key and entry.label == match.label
            same[loc] = Entry(entry.key, entry.word, entry.nfields, entry.label,
                              union_edge(entry.site, match.site))
    for tr in EDITIONS[:2]:
        coverage[tr]['targets_not_in_same'] = len(data[tr]) - len(same)
    data['same'] = same
    coverage['same'] = dict(targets=len(same), boundary_disagreements=sum(
        data['IT'][loc].site != data['ZL'][loc].site for loc in same))
    return data, coverage


def inventory(data):
    grouped = defaultdict(Counter)
    by_site = defaultdict(Counter)
    for edition, ds in data.items():
        for entry in ds.values():
            rank, kind = entry.site
            row = grouped[(edition,) + entry.key]
            row[entry.label] += 1
            row[f'rank{rank}_{entry.label}'] += 1
            by_site[edition, rank, kind][entry.label] += 1
    rows = {}
    for key, row in sorted(grouped.items()):
        record = dict(zip(KEYS, key, strict=True))
        record.update({name: row[name] for name in CELLS})
        for rank in (1, 2):
            for name in CELLS:
                record[f'rank{rank}_{name}'] = row[f'rank{rank}_{name}']
        rows[key] = record

    # Keep every nonempty stratum and compare even zero cells with study 132.
    assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() == STRATA_SHA
    with ORIGINAL.open(encoding='utf-8') as f:
        reference = list(csv.DictReader(f))
    assert len(reference) == len(rows)
    observed = set()
    for ref in reference:
        key = tuple(ref[k] for k in KEYS)
        assert key not in observed
        observed.add(key)
        assert all(rows[key][k] == int(ref[k]) for k in CELLS), key
    assert set(rows) == observed
    sites = []
    for (tr, rank, kind), counts in sorted(by_site.items()):
        sites.append(dict(edition=tr, rank=rank, boundary=kind, n=sum(counts.values()),
                          **{key: counts[key] for key in CELLS}))
    return list(rows.values()), sites


def as_table(r):
    a, b, c, d = (r[k] for k in CELLS)
    return Table(a + b + c + d, b + d, c + d, d)


def decimal(q):
    return format(float(q), '.12g')


def evaluate(edition, rows, rank):
    tables = [as_table(row) for row in rows]
    slots = [sum(row[f'rank{j}_e_dy'] for j in range(1, rank + 1)) for row in rows]
    corrected = worst(tables, slots)
    initial = statistic(tables)
    bound = statistic(corrected)
    gain = bound - initial
    assert gain == sum(k * t.one_gain() for t, k in zip(tables, slots, strict=True))
    weight = sum(t.weight() for t in tables)
    p = lower_tail(corrected)
    pct = min(Fraction(1), gain / -initial) if initial < 0 else None
    by = defaultdict(Fraction)
    for row, table in zip(rows, corrected, strict=True):
        by[row['sheet']] += table.score()
    omitted = {k: bound - value for k, value in by.items()}
    assert len(omitted) > 1 and sum(by.values()) == bound
    checks = bound < 0 and passes(p) and max(omitted.values()) < 0
    label = OPTIONS[rank]
    sheet_details = [
        dict(edition=edition, model=label, sheet=k, score=decimal(by[k]),
             omit_score=decimal(omitted[k])) for k in sorted(by)]
    summary = dict(edition=edition, model=label, groups=sum(t.n for t in tables),
                   strata=len(tables), sheets=len(by), eligible_short_dy=sum(slots),
                   with_nonzero_gain=sum(k for t, k in zip(tables, slots, strict=True) if t.d < t.n),
                   minimum_unrestricted=minimum_restorations(tables),
                   original_score=decimal(initial), possible_gain=decimal(gain),
                   max_score=decimal(bound), effect_points=decimal(100 * bound / weight),
                   closure_percent=decimal(100 * pct) if pct is not None else '',
                   p_max_left=decimal(p), omit_min=decimal(min(omitted.values())),
                   omit_max=decimal(max(omitted.values())), passed=checks)
    exact = dict(score=str(bound), initial=str(initial), gain=str(gain),
                 denominator=str(weight), closure=str(pct), p_left=str(p),
                 omit_max=str(max(omitted.values())))
    return summary, sheet_details, exact


def main():
    if not __debug__:
        raise RuntimeError('Use Python without -O. Checks are part of the analysis.')
    controls = json.loads((OUT / 'controls.json').read_text(encoding='utf-8'))
    if not controls['passed'] or not all(c['passed'] for c in controls['simulations']):
        raise RuntimeError('Calibration failed. No manuscript test.')
    smoke_tests()
    data, coverage = datasets()
    strata, positions = inventory(data)
    summary, sheets, fractions = [], [], {}
    for tr in EDITIONS:
        rows = [r for r in strata if r['edition'] == tr]
        assert sum(as_table(r).n for r in rows) == coverage[tr]['targets']
        fractions[tr] = {}
        for rank in range(3):
            line, folds, exact = evaluate(tr, rows, rank)
            summary.append(line)
            sheets.extend(folds)
            fractions[tr][OPTIONS[rank]] = exact
        tails = [Fraction(fractions[tr][k]['p_left']) for k in OPTIONS]
        assert tails == sorted(tails)
    ok = {label: all(s['passed'] for s in summary if s['model'] == label)
          for label in OPTIONS[1:]}
    decisions = dict(last=ok['last'], last_two=ok['last_two'] if ok['last'] else None)
    write_json('coverage.json', coverage)
    write_csv('strata.csv', strata)
    write_csv('positions.csv', positions)
    write_csv('sheets.csv', sheets)
    write_csv('summary.csv', summary)
    write_json('exact.json', fractions)
    write_json('decisions.json', decisions)
    print('All four cells of every stratum match study 132.')
    print(decisions)


if __name__ == '__main__':
    main()

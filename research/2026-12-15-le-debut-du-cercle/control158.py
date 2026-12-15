"""Gate for transferring the large-initial rule, using prose only."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import argparse
from corpus import (EDITIONS, RESULT, DRAW, corpus, initial_bounds, save_csv,
                    save_json, check_inputs)


def control(edition, rows):
    groups = Counter()
    details = []
    origin = {}
    for line in rows.values():
        if line.kind not in {'P0', 'P1', 'Pb'}:
            continue
        fields = [w for w in line.fields() if w != DRAW]
        observed = initial_bounds(fields[0])
        role = 'floating' if line.kind == 'Pb' else 'start' if line.initial else 'ordinary'
        if role == 'floating' and not line.initial:
            continue
        for name in ['all', 'hand_' + line.hand]:
            groups[role, name, 'total'] += 1
            groups[role, name, 'certain'] += observed[0]
            groups[role, name, 'possible'] += observed[1]
            if role == 'start' and len(fields) > 1:
                other = [initial_bounds(w) for w in fields[1:]]
                if name not in origin:
                    origin[name] = []
                origin[name].append(tuple(Fraction(sum(v[k] for v in other), len(other))
                                          for k in range(2)))
        if line.initial or line.hand == '4':
            details.append(dict(edition=edition, locus=line.name, line=line.line_num,
                                hand=line.hand, kind=line.kind, role=role,
                                group=fields[0], certain=observed[0], possible=observed[1]))
    summary = {}
    for role, name in sorted({(r, n) for r, n, _ in groups}):
        summary.setdefault(name, {})[role] = {
            k: groups[role, name, k] for k in ('total', 'certain', 'possible')}
    for name, a in origin.items():
        summary[name]['other_origin'] = {
            'lines': len(a),
            'mean_certain': round(float(sum(x for x, _ in a) / len(a)), 9),
            'mean_possible': round(float(sum(y for _, y in a) / len(a)), 9)}
    ok = True
    for name in ('all', 'hand_4'):
        start = summary[name]['start']
        regular = summary[name]['ordinary']
        meets = (3 * start['certain'] >= 2 * start['total']
                 and 3 * regular['possible'] < regular['total'])
        summary[name]['pass'] = meets
        ok = ok and meets
    assert summary['hand_4']['start']['total'] == 8
    return ok, summary, details


def gate158(output=None):
    check_inputs()
    report = {}
    details = []
    for e in EDITIONS:
        ok, summary, extra = control(e, corpus(e, 'prose'))
        report[e] = dict(pass_control=ok, strata=summary)
        details.extend(extra)
    report['proceed'] = all(report[e]['pass_control'] for e in EDITIONS)
    if output:
        save_json(output / 'control158.json', report)
        save_csv(output / 'prose158.csv', details)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=RESULT)
    info = gate158(parser.parse_args().out)
    for edition in EDITIONS:
        for layer in ('all', 'hand_4'):
            print(edition, layer, info[edition]['strata'][layer])
    print('158 proceed:', info['proceed'])

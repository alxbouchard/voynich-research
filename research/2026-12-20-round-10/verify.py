"""Offline audit of the published records, with the Python standard library only.
Does not re-measure pixels, check current websites, or supply a second visual reader.
"""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / 'results'


def need(flag, text):
    if not flag:
        raise ValueError(text)


def rows(name):
    with (ROOT / (name + '.csv')).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def data(name):
    return json.loads((ROOT / (name + '.json')).read_text(encoding='utf-8'))


def indexed(items, field):
    out = {v[field]: v for v in items}
    need(len(out) == len(items), 'duplicate ' + field)
    return out


def visual(letter):
    labels = indexed(rows(letter + '_read'), 'code')
    key = indexed(rows(letter + '_key'), 'code')
    need(set(labels) == set(key), letter + ' key coverage')
    allowed = 'DO?' if letter == 'B' else 'TN?'
    calls = {}
    counts = defaultdict(Counter)
    for code, info in key.items():
        call = labels[code]['call']
        need(call in set(allowed), 'invalid label ' + code)
        truth = info['role' if letter == 'B' else 'truth']
        counts[truth][call] += 1
        calls[info['wid']] = call
    need(len(calls) == len(key), letter + ' repeated ID')
    return calls, {k: dict(v) for k, v in counts.items()}


def visual_gate():
    _, confusion = visual('C')
    hits = {k: [confusion[k].get(k, 0), sum(confusion[k].values())] for k in ('T', 'N')}
    return hits, all(n >= 10 and correct * 4 >= 3 * n for correct, n in hits.values())


def gate():
    positive = rows('check_real')
    anchors = [r for r in positive if r['donors']]
    arcs = rows('check_arcs')
    clean = [r for r in arcs if r['clean'] == 'free']
    need(len({a['id'] for a in arcs}) == len(arcs), 'duplicate arc challenge')
    for a in arcs:
        need(int(a['cross_truth']) > 0 and int(a['near_truth_max']) == 0,
             'arc not placed as intended')
    def frac(rr, col, val):
        return [sum(r[col] == val for r in rr), len(rr)]
    m = {
        'sheets': len({r['sheet'] for r in anchors}),
        'panels': len({r['id'].split('.')[0] for r in anchors}),
        'anchors': len(positive),
        'baseline6': sum(abs(int(r['base_error'])) <= 6 for r in positive),
        'self0': frac(positive, 'self_nominal', '0'),
        'self_max': frac(positive, 'self_max', '0'),
        'positive': frac(anchors, 'any_free', '1'),
        'all_free': frac(anchors, 'all_free', '1'),
        'nominal': frac(anchors, 'any_nominal', '1'),
        'contacts': frac(anchors, 'result', 'contact'),
        'known_clear': len(clean),
        'challenge_sheets': len({r['sheet'] for r in clean}),
        'challenge_tall': frac(clean, 'source', 'tall'),
        'challenge_cross_free': frac(clean, 'cross', 'free'),
        'challenge_contact': frac(clean, 'cross', 'contact'),
        'challenge_near_free': frac(clean, 'near', 'free'),
        'all_cross_free': frac(arcs, 'cross', 'free'),
        'all_cross_contact': frac(arcs, 'cross', 'contact'),
        'all_near_equal': [sum(r['near'] == r['clean'] for r in arcs), len(arcs)]
    }
    need(m == data('check_gate')['measurements'], 'inconsistent control report')
    need(len(anchors) >= 12 and m['sheets'] >= 4 and 3*m['baseline6'] >= 2*len(positive),
         'insufficient anchors or baseline accuracy')
    for metric, limit in [('self0', 85), ('positive', 60), ('challenge_contact', 50),
                          ('challenge_near_free', 90)]:
        n, d = m[metric]
        need(100*n >= d*limit, metric)
    for metric, limit in [('contacts', 10), ('challenge_cross_free', 5), ('all_cross_free', 5)]:
        n, d = m[metric]
        need(100*n <= d*limit, metric)
    need(len(clean) >= 30 and m['challenge_sheets'] >= 4, 'too few challenges')
    hits, passed = visual_gate()
    need(passed and data('open') == {'C': hits, 'visual': True, 'pass': True}
         and data('check_gate')['pass'] is True, 'closed gate')
    return hits


def splits():
    with (HERE / 'reperes.csv').open(encoding='utf-8', newline='') as stream:
        inv = indexed(list(csv.DictReader(stream)), 'repere')
    sheets = sorted({v['bifeuillet'] for v in inv.values()},
                    key=lambda s: hashlib.sha256(('ms408/r10/split/' + s).encode()).hexdigest())
    need(len(inv) == 137 and len(sheets) == 29, 'inventory')
    dev = set(sheets[:6])
    check = set(sheets[6:12])
    test = set(sheets[12:])
    for letter, part in [('dev', dev), ('check', check)]:
        for typ in ('real', 'arcs'):
            need(all(r['sheet'] in part for r in rows(letter+'_'+typ)), letter + ' split')
    for part, name, n in [(dev, 'dev', 16), (test, 'test', 82)]:
        expected = {k for k, v in inv.items() if v['bifeuillet'] in part}
        r = rows(name + '_positions')
        actual = indexed([x for x in r if x['role'] == 'resume'], 'key')
        need(len(expected) == n and set(actual) == expected, name + ' coverage')
        for pos in r:
            ref = inv[pos['key']]
            need(pos['sheet'] == ref['bifeuillet'] and pos['panel'] == ref['panneau']
                 and pos['oid'] == ref['yale'].split('/')[5], 'position reference')


def measurements():
    p = indexed(rows('test_positions'), 'wid')
    trials = defaultdict(list)
    for d in rows('test_placements'):
        trials[d['wid']].append(d)
        n, best, worst = map(int, (d['n'], d['best'], d['worst']))
        need(n > 0 and 0 <= best <= int(d['nominal']) <= worst <= n, 'pixel limits')
        need(worst <= int(d['sweep']) <= int(d['wide']), 'extent')
        need((worst == 0) == (int(d['sweep']) == 0), 'central grid')
        need((int(d['strict']) == 0) == (int(d['sweep_strict']) == 0), 'strict grid')
        status = 'free' if worst == 0 else (
            'contact' if best >= 12 and 40*best >= n else 'uncertain')
        need(status == d['status'], 'placement class')
    need(set(trials) == {w for w, r in p.items() if not r['reason']}, 'position coverage')
    details = rows('D_key')
    indexed(details, 'code')
    need(Counter((r['wid'], r['donor'], r['role'], r['rank']) for r in details)
         == Counter((w, d['donor'], d['role'], d['order']) for w in trials for d in trials[w]),
         'detail cards')
    for w, r in p.items():
        if r['reason']:
            need(r['status'] == 'excluded' and r['role'] == 'resume', 'exclusion')
            continue
        ds = trials[w]
        need(1 <= len(ds) <= 3 and len(ds) == len(indexed(ds, 'donor')) == int(r['donors']),
             'donors')
        for j, d in enumerate(ds, 1):
            need(d['donor'].split('.')[0] == r['panel'] and d['donor'] != w and
                 int(d['order']) == j and d['role'] == r['role'], 'donor mismatch')
        labels = [d['status'] for d in ds]
        state = labels[0] if len(set(labels)) == 1 else 'uncertain'
        need(r['status'] == state and int(r['free_count']) == labels.count('free'), 'position')
        for key, field in [('wide', 'wide'), ('strict', 'sweep_strict'), ('nominal', 'nominal')]:
            need(int(r[key]) == int(all(d[field] == '0' for d in ds)), 'flag ' + key)
        need(int(r['raw_head']) == int(all(int(d['raw_n']) >= 100 and
             d['raw_head'] == '0' for d in ds)), 'head')
    return p, trials


def matched(p):
    pairs = defaultdict(dict)
    for r in p.values():
        need(r['role'] not in pairs[r['key']], 'duplicate pairing')
        pairs[r['key']][r['role']] = r
    grouped = defaultdict(list)
    paired_counts = Counter()
    for pair in pairs.values():
        if 'interior' not in pair:
            continue
        x, y = pair['resume'], pair['interior']
        need(x['panel'] == y['panel'] and not x['reason']
             and abs(int(x['y']) - int(y['y'])) <= 750
             and .76 <= float(y['body']) / float(x['body']) <= 1.32, 'pair')
        paired_counts[x['status']] += 1
        grouped[x['sheet']].append(int(x['status'] == 'contact') - int(y['status'] == 'contact'))
    d = {s: Fraction(sum(a), len(a)) for s, a in grouped.items()}
    plus = sum(z > 0 for z in d.values())
    minus = sum(z < 0 for z in d.values())
    n = plus + minus
    prob = Fraction(sum(math.comb(n, i) for i in range(plus, n+1)), 2**n)
    avg = sum(d.values()) / len(d)
    loo = [(sum(d.values()) - u) / (len(d)-1) for u in d.values()]
    screen = n >= 7 and prob <= Fraction(1, 100) and avg >= Fraction(1, 5)
    out = {'mean': round(float(avg), 7), 'p': round(float(prob), 9),
           'pairs': sum(paired_counts.values()), 'positive': plus, 'negative': minus,
           'zero': len(d)-n, 'sheets': len(d), 'direction_screen': screen,
           'delta': {s: round(float(v), 7) for s, v in d.items()}}
    need(out == data('test_summary')['contact_pairs'], 'matched comparison')
    out.update(leave_one_mean_min=round(float(min(loo)), 7),
               leave_one_mean_max=round(float(max(loo)), 7),
               paired_restarts=dict(paired_counts))
    return out


def context(p, keep):
    # Descriptive breakdown of the already disclosed two-edition sample.
    sample = indexed(rows('initials'), 'locus')
    gap = indexed([v for v in sample.values() if v['mapped_gap']], 'mapped_gap')
    test = [v['key'] for v in p.values() if v['role'] == 'resume']
    eligible = [v['key'] for v in p.values() if v['role'] == 'resume' and not v['reason']]
    need(len(sample) == 263 and len(gap) == 137 and len(test) == 82, 'sample sizes')
    need(len({v.split('.')[0] for v in sample}) == 77, 'sample panels')
    out = {}
    for label, seq in [('concordant', list(sample.values())), ('mapped', list(gap.values())),
                       ('reserved', [gap[k] for k in test]), ('measured', [gap[k] for k in eligible]),
                       ('review_kept', [gap[p[w]['key']] for w in keep])]:
        counts = {'count': len(seq)}
        for arm in ('w1', 'w2'):
            counts[arm+'_initial'] = sum(v[arm+'_start'] in set('ktpf') for v in seq)
            counts[arm+'_contains'] = sum(int(v[arm+'_contains']) for v in seq)
        out[label] = counts
    cases = indexed(rows('cases'), 'wid')
    need(set(cases) == {v['wid'] for v in rows('visual_review')}, 'case links')
    for r in rows('visual_review'):
        w = r['wid']
        a = cases[w]
        need(a['decision'] == r['decision'] and a['key'] == p[w]['key'], 'case decision')
        need(a['sheet'] == p[w]['sheet'] and a['oid'] == p[w]['oid'], 'case provenance')
    out['distinct_donors_kept'] = len({d for w in keep for d in cases[w]['donors'].split()})
    out['forms_kept'] = sorted({d for w in keep for d in cases[w]['forms'].split()})
    return out


def decision():
    visual_checks = gate()
    splits()
    p, trials = measurements()
    near, bc = visual('B')
    initial, ic = visual('I')
    need(set(near) == set(trials), 'environment cards')
    need(set(initial) == set(trials) | {d['donor'] for ds in trials.values() for d in ds},
         'initial cards')
    need(all(p[r['wid']]['role'] == r['role'] for r in rows('B_key')), 'environment key')
    need(all((r['wid'] in trials) == (r['truth'] == 'N') for r in rows('I_key')), 'initial key')
    targets = [w for w in trials if p[w]['role'] == 'resume']
    sheets = {p[w]['sheet'] for w in targets}
    contacts = [w for w in targets if p[w]['status'] == 'contact']
    flags = {}
    for w in targets:
        flags[w] = [
            p[w]['status'] == 'free', p[w]['wide'] == '1', len(trials[w]) >= 2,
            near[w] == 'D', initial[w] == 'N',
            all(initial[d['donor']] == 'T' for d in trials[w])
        ]
    pre = [w for w in targets if all(flags[w])]
    checks = indexed(rows('visual_review'), 'wid')
    need(set(checks) == set(pre + contacts), 'missing or extra visual reviews')
    for w in pre:
        need(checks[w]['review'] == 'clear' and checks[w]['decision'] in ('keep', 'veto'),
             'review type')
    for w in contacts:
        need(checks[w]['review'] == 'contact' and checks[w]['decision'] in ('visible', 'unclear'),
             'contact review')
    visible = sum(checks[w]['decision'] == 'visible' for w in contacts)
    keep = [w for w in pre if checks[w]['decision'] == 'keep']
    represented = {p[w]['sheet'] for w in keep}
    tight = {p[w]['sheet'] for w in keep if p[w]['strict'] == '1'}
    loo = min(len(represented - {s}) for s in sheets)
    reject = len(sheets) >= 10 and len(represented) >= 4 and len(tight) >= 2 and loo >= 3
    pairs = matched(p)
    favor = (2 * visible >= len(targets) and pairs['direction_screen']
             and pairs['leave_one_mean_min'] > 0)
    flow = {k: sum(all(v[:j]) for v in flags.values()) for j, k in enumerate(
        ['retained','free','wide','multiple','drawing','recipient','donors'], 0)}
    return {
        'descriptive': context(p, keep),
        'control_hits': visual_checks, 'masked_environments': bc, 'masked_initials': ic,
        'flow': flow, 'prefilter': sorted(pre),
        'prefilter_sheets': sorted({p[w]['sheet'] for w in pre}),
        'kept': sorted(keep), 'kept_sheets': sorted(represented),
        'kept_strict_sheets': sorted(tight), 'min_sheets_after_removal': loo,
        'measured_sheets': len(sheets), 'visible_contacts': visible,
        'paired_contact': pairs, 'reject_universal_obstruction': reject,
        'favor_large_obstruction_effect': favor,
        'decision': ('both' if reject and favor else 'counterexamples' if reject
                     else 'obstruction' if favor else 'abstain')
    }


def manifest():
    hashes = (HERE / 'MANIFEST.sha256').read_text(encoding='utf-8').splitlines()
    paths = set()
    for line in hashes:
        val, name = line.split('  ', 1)
        path = (HERE / name).resolve()
        need(path.is_relative_to(HERE) and name not in paths, 'manifest path')
        paths.add(name)
        need(hashlib.sha256(path.read_bytes()).hexdigest() == val, name)
    return len(paths)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--show', action='store_true', help='compute JSON without checking the manifest')
    a = cli.parse_args()
    if a.show:
        print(json.dumps(decision(), indent=2, sort_keys=True))
    else:
        count = manifest()
        outcome = decision()
        need(outcome == data('verdict'), 'verdict')
        print(f"OK. {count} digests, controls, splits, blind records, placements and decisions.")
        print("Decision:", outcome['decision'], "| Kept:", ', '.join(outcome['kept']))
        print("Record audit only. No image measurement or independent visual validation.")

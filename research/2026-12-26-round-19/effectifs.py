"""Feasibility bounds only. No predictions or image input."""
from collections import Counter, defaultdict
from math import hypot

TARGETS = 'HRBA'
RAIN = {'W118-1', 'W183-1'}


def eligible(length, width):
    return length >= max(40, .04 * width)


def spans(row, image):
    """Endpoint chord, never an estimate of ink path length on curved traces."""
    x, y, u, v = (int(row[t]) for t in ('x1', 'y1', 'x2', 'y2'))
    w, h = int(image['largeur']), int(image['hauteur'])
    length = hypot(x-u, y-v)
    if not (0 <= x < w and 0 <= y < h and 0 <= u < w and 0 <= v < h):
        raise ValueError(f"outside image {row['unite']}")
    if not (u > x if abs(v-y) < length / 10 else v > y):
        raise ValueError(f"direction {row['unite']}")
    if eligible(length, w) != (row['etat'] != 'court'):
        raise ValueError(f"length screen {row['unite']}")
    return dict(distance_px=round(length, 2), minimum_px=round(max(40, .04*w), 2))


def options(rows, classes):
    """Map scene to candidate labels, keeping the best status per choice."""
    proposals = defaultdict(dict)
    for row in rows:
        state = row['etat']
        if state not in ('net', 'court', 'doute'):
            continue
        cost = (int(state == 'doute'), int(state == 'court'))
        group = proposals[row['family']]
        for target in row['cibles']:
            if target not in TARGETS:
                continue
            if classes == 'RA' and target != 'R':
                target = 'A'
            group[target] = min(cost, group.get(target, cost))
    return {k: v for k, v in proposals.items() if v}


def coverage(choices, classes):
    """Solve the 2-per-class requirement jointly, never using a family twice.

    For a count vector, retain its least lexicographic cost and, separately,
    the intersection of families used by ALL assignments reaching that vector.
    """
    table = {(0,) * len(classes): ((0, 0), frozenset())}
    for family in sorted(choices):
        old = table.copy()  # the unchanged records also allow skipping the scene
        for state, ((d, s), required) in old.items():
            for target, (dd, ss) in choices[family].items():
                k = classes.index(target)
                if state[k] == 2:
                    continue
                new = state[:k] + (state[k]+1,) + state[k+1:]
                now = (d+dd, s+ss)
                used = required | {family}
                if new in table:
                    prev, common = table[new]
                    now, used = min(prev, now), used & common
                table[new] = now, used
    final = (2,) * len(classes)
    if final not in table:
        return None
    (unsure, short), forced = table[final]
    return dict(doutes_min=unsure, courts_a_ce_minimum=short,
                familles_necessaires=sorted(forced))


def bound(rows, classes):
    # Ignore spatial restrictions, independence and even episode duplication.
    # Each of these can only further reduce the number of discordant pairs.
    books = defaultdict(Counter)
    for r in rows:
        if r['etat'] == 'net':
            key = r['cibles']
            if classes == 'RA' and key != 'R':
                key = 'A'
            books[r['image'][0]][key] += 1
    pairs = {}
    for book, counts in books.items():
        n = sum(counts.values())
        pairs[book] = min(n // 2, n - max(counts.values()))
    return dict(nets_par_volume=dict(books),
                maximum_paires_par_volume=pairs,
                maximum_paires=sum(pairs.values()))


def lot(rows, classes):
    out = dict(etats=dict(Counter(r['etat'] for r in rows)), **bound(rows, classes))
    for name, levels in [('strict', ('net',)), ('avec_courts', ('net', 'court')),
                         ('large', ('net', 'court', 'doute'))]:
        choices = options([r for r in rows if r['etat'] in levels], classes)
        targets = {k: sorted(f for f, c in choices.items() if k in c) for k in classes}
        out[name] = dict(familles=targets,
                         marges={k: len(ids) for k, ids in targets.items()},
                         couverture=coverage(choices, classes))
    if any(r['unite'] in RAIN for r in rows):
        out['large_sans_pluie'] = coverage(
            options([r for r in rows if r['unite'] not in RAIN], classes), classes)
    return out


def decision(a, b):
    n = a['maximum_paires'] + b['maximum_paires']
    reasons = []
    if not a['strict']['couverture']:
        reasons.append("apprentissage_insuffisant")
    if not b['strict']['couverture']:
        reasons.append("validation_insuffisante")
    if n < 5:
        reasons.append("moins_de_32_attributions")
    return dict(maximum_paires=n, maximum_attributions=2**n,
                motifs_arret=reasons, arret=bool(reasons))

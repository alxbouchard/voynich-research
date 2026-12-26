"""Checks for the combinatorics, scorer and synthetic controls."""
from dataclasses import replace
from itertools import combinations, product
from math import isclose

import croiser
import temoin
from effectifs import TARGETS, RAIN, eligible


def check(ok, why):
    if not ok:
        raise ValueError(why)


def exhaustive(rows, classes, remove_rain=False):
    """Enumerate two scenes per label directly, independently of the DP."""
    lists = []
    for label in classes:
        best = {}
        for r in rows:
            if remove_rain and r['unite'] in RAIN:
                continue
            if r['etat'] not in ('net', 'court', 'doute'):
                continue
            tags = 'HBA' if classes == 'RA' and label == 'A' else label
            if not set(tags).intersection(r['cibles']):
                continue
            fam = r['family']
            best[fam] = min(best.get(fam, 10), {'net': 0, 'court': 1, 'doute': 10}[r['etat']])
        lists.append(list(combinations(best.items(), 2)))
    possible, least, required = 0, 100, set(r['family'] for r in rows)
    for assignment in product(*lists):
        families = {key for pair in assignment for key, value in pair}
        if len(families) == 2 * len(classes):
            possible += 1
            required.intersection_update(families)
            # At most eight cases. The number of short cases cannot carry.
            least = min(least, sum(v for pair in assignment for k, v in pair))
    if not possible:
        return None
    return dict(doutes_min=least // 10, courts_a_ce_minimum=least % 10,
                familles_necessaires=sorted(required))


def check_lot(rows, classes, result):
    check(set(classes) <= set(TARGETS), "labels")
    for name, states in [('strict', {'net'}), ('avec_courts', {'net', 'court'}),
                         ('large', {'net', 'court', 'doute'})]:
        sub = [r for r in rows if r['etat'] in states]
        check(exhaustive(sub, classes) == result[name]['couverture'], 'coverage ' + name)
    if 'large_sans_pluie' in result:
        check(exhaustive(rows, classes, True) == result['large_sans_pluie'], 'rain')
    # Maximal unlike pairs via removal of the two most frequent labels.
    for book, totals in result['nets_par_volume'].items():
        freq = sorted(totals.values(), reverse=True)
        npairs = 0
        while len(freq) >= 2 and freq[1] > 0:
            freq[0] -= 1
            freq[1] -= 1
            freq.sort(reverse=True)
            npairs += 1
        check(npairs == result['maximum_paires_par_volume'][book], 'book bound')


def rejects(func, *args):
    try:
        func(*args)
    except ValueError:
        return
    raise ValueError("expected rejection")


def synthetic():
    check(not eligible(39.99, 520) and eligible(40, 520) and not eligible(40, 1001),
          'pixels and field width')
    check(eligible(80, 2000), 'equality')
    train = list(temoin.toy('HRBA', True, False))
    test = list(temoin.toy('HRBA', True, True))
    s, t = train[:2]
    check(isclose(temoin.distance(replace(s, angle=359), replace(s, angle=1)),
                  2/720), 'angle wrap')
    check(not temoin.pair([s, replace(t, angle=90)]), 'wrong quadrant')
    check(not temoin.pair([s, replace(t, y=.5)]), 'wrong page half')
    check(not temoin.discordant([s, replace(t, target=s.target)]), 'identical labels')
    check(temoin.predict([(0, 1, 2)], 'BHA') == ('B',), 'tie')
    check(temoin.predict([(0, 1, 2)], 'BHH') == ('H',), 'majority')
    rejects(temoin.evaluate, train[:7], test, 'HRBA')
    rejects(temoin.evaluate, train, test[:7], 'HRBA')
    rejects(temoin.evaluate, train[:4], test[:4], 'HRBA')
    rejects(temoin.evaluate, list(temoin.toy('RA', True, False))[:4],
            list(temoin.toy('RA', True, True))[:4], 'RA')
    rejects(temoin.score, 'HRR', 'HRR', 'HRBA')
    checks = temoin.controls()
    for scenario in checks:
        independent_code = croiser.second(scenario['classes'], scenario['signal'])
        for name, val in independent_code.items():
            x = scenario[name]
            check((sorted(x) if name == 'helped' else x) == val, name)
    check([r['detected'] for r in checks] == [True, False, False, False],
          'changed synthetic outcome')
    return checks

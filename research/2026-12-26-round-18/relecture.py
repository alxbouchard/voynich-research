"""Bounds on the count of colored rays, centers and containers, without word readings."""
from collections import Counter
from hashlib import sha256
from comparaison import compare, end_bounds, summary
from controle import SIGNS, check, gate, read_csv, render, tables


def inspect():
    by_panel = {int(r['position']): r for r in read_csv('scans.csv')}
    cards = read_csv('releve.csv')
    tubs = read_csv('recipients.csv')
    check(len(by_panel) == 12 and len({x['item'] for x in by_panel.values()}) == 8,
          'scan register')
    for records, key in ((cards, 'ref'), (tubs, 'spot')):
        check(len({r[key] for r in records}) == len(records), key)
        for r in records:
            q = by_panel[int(r[key][:2])]
            check((r['folio'], r['sign'], r['scan']) ==
                  (q['folio'], q['sign'], q['item']), r[key])
            l, t, x, y = (int(r[j]) for j in ('left', 'top', 'right', 'bottom'))
            check(0 <= l < x <= int(q['width']) and 0 <= t < y <= int(q['height']),
                  r[key])
            if key == 'ref':
                check((2*int(r['x']), 2*int(r['y']), x-l, y-t) == (l+x, t+y, 164, 164),
                      r[key])
                check(r['grade'] in list('WPCNU') and r['zone'] in
                      ('row', 'outer', 'inner', 'middle', 'central'), r[key])
            else:
                check(r['assessment'] in ('in', 'open'), r[key])
    order = sorted(cards, key=lambda r: sha256(('R18/'+r['ref']).encode()).digest())
    check([int(x['number']) for x in order] == list(range(1, 298)), 'card number')
    return cards, tubs


def totals(cards, tubs):
    lines = []
    for sign in SIGNS:
        row = [x for x in cards if x['sign'] == sign]
        c = Counter(x['grade'] for x in row if x['zone'] != 'central')
        v = [x['assessment'] for x in tubs if x['sign'] == sign]
        missing = 30 - sum(c.values())
        check(0 <= missing <= 30 and len(v) <= 30, sign)
        lines.append(dict(sign=sign, **{g:c[g] for g in 'WPCNU'},
                          unlocated=missing, centers=len(row)-sum(c.values()),
                          tubs_in=v.count('in'), tubs_open=30-v.count('in')))
    return lines


def intervals(cards, tubs):
    results = end_bounds()
    base = totals(cards, tubs)
    revised = totals([dict(r, grade='U') if r['ref'] == '12o11' else r for r in cards],
                     tubs)
    for mode, rows in [('cards',base), ('review',revised)]:
        for r in rows:
            s = r['sign']
            for h, lo, hi in (('rays', r['W'], 30-r['P']-r['N']),
                              ('any', r['W']+r['P']+r['C'], 30-r['N']),
                              ('vessel', r['tubs_in'], 30)):
                results.setdefault((mode,h), {})[s] = lo,hi
                a, b = results['END_low_free',h][s]
                k = r['centers'] if h != 'vessel' else 0
                key = ('hull' if mode == 'cards' else 'hull_review', h)
                results.setdefault(key, {})[s] = max(0,min(a,lo)-k),min(30,max(b,hi)+k)
    return results


def findings(t):
    gate(t)
    cards, tubs = inspect()
    obs = intervals(cards, tubs)
    detail, tests = compare(t, obs)
    return {'totaux.csv':totals(cards,tubs), 'ecarts.csv':detail, 'souplesse.csv':tests}


if __name__ == '__main__':
    results = findings(tables())
    print(render(results['totaux.csv']))
    summary(results['souplesse.csv'])

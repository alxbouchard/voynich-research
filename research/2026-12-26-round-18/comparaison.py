"""Necessary count constraints only. No assumption about a starting angle."""
from itertools import combinations
from controle import BOOKS, CLASSES, SIGNS, check, counts, gate, passes, read_csv, tables


def end_bounds():
    d = read_csv('end_summary.csv')
    result = {}
    for x in d:
        mode, s = x['mode'], x['sign']
        check(mode in ('all', 'low_free') and s in SIGNS, x)
        w, p, bare, u, v, uv = (int(x[k]) for k in ('wash','point','bare',
                                 'indeterminate','vessel','vessel_free'))
        check(int(x['observed']) == 30 - int(s == 'Pi'), x)
        check(min(w, p, bare, u, v, uv) >= 0 and v + uv <= 30 and w+p+bare+u == 30, x)
        for h, yes, free in [('rays', w, u), ('any', w+p, u), ('vessel', v, uv)]:
            check(s not in result.setdefault(('END_' + mode, h), {}), 'duplicate')
            result['END_' + mode, h][s] = (yes, yes + free)
    check(len(d) == 20, 'missing data')
    return result


def interval(t, sign, feature, source):
    books = BOOKS if source == 'envelope' else source
    ax = [counts(t, (book, sign), feature) for book in books]
    return min(ax), max(ax)


def compare(t, data):
    detail, allfits = [], []
    sets = [''.join(u) for k in range(1, 4) for u in combinations(CLASSES, k)]
    for (method, channel), obs in data.items():
        check(set(obs) == set(SIGNS), method)
        for feature in (['P'] if channel == 'vessel' else sets):
            for source in (*BOOKS, 'envelope'):
                widths = []
                for sign in SIGNS:
                    lo, hi = obs[sign]
                    a, b = interval(t, sign, feature, source)
                    check(0 <= lo <= hi <= 30 and 0 <= a <= b <= 30, sign)
                    n = max(0, lo-b, a-hi)
                    widths.append(n)
                    if feature in ('L', 'P') and source in ('A', 'envelope'):
                        detail.append(dict(method=method, channel=channel,
                            model=feature, source=source, sign=sign, obs_min=lo,
                            obs_max=hi, want_min=a, want_max=b, at_least=n))
                allfits.append(dict(method=method, channel=channel, model=feature,
                                    source=source, at_least=sum(widths),
                                    worst=max(widths), compatible=int(passes(widths))))
    return detail, allfits


def summary(fits):
    for method, h in dict.fromkeys((x['method'], x['channel']) for x in fits):
        print(method, h)
        for src in ['A', 'envelope']:
            pick = [x for x in fits if (x['method'],x['channel'],x['source']) ==
                    (method,h,src)]
            best = min(pick, key=lambda x:x['at_least'])
            print(src, 'total/max', pick[0]['at_least'], pick[0]['worst'],
                  'best', best['model'], best['at_least'], 'fits',
                  sum(x['compatible'] for x in pick))


if __name__ == '__main__':
    t = tables()
    gate(t)
    summary(compare(t, end_bounds())[1])

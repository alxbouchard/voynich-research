"""Additional, post-score check of the single unknown that affects four-letter placements."""
from impact124 import *


def main():
    rows=[]
    fits=[]
    ws=corpus(['f1r'])[:72]
    assert ws[34]=='Q*AR' and ws[41]=='SCAR' and ws[46]=='*'
    alphabet=sorted(set(ABC.values())|set(''.join(corpus(edition()[0])))-{'*'})
    assert len(alphabet)==36
    for letter in alphabet+['!']:
        arr=ws.copy()
        arr[34]='Q'+letter+'AR'
        # Rank 47 is a one-character slot. None of the five targets has length 1.
        pairs=corr.matches(arr,corr.HINTS,'clean')
        stats,sites,keys=corr.stats(arr,corr.HINTS,pairs,'clean')
        u,v,m,items=corr.cert(arr,corr.HINTS,'clean')
        assert (u,v,m*u,m*v)==(stats['coordinates'],stats['placements'],stats['pairs'],stats['placements_with_keys'])
        rows.append(dict(sign=letter,positions_2=' '.join(map(str,sites[1])),
                         positions_4=' '.join(map(str,sites[3])),**stats))
        for loc,key in pairs:
            corr.check(arr,corr.HINTS,(loc,key),'clean')
            assert {loc[1],loc[3]}=={h.bag(arr[34]),h.bag(arr[41])}
            fits.append(dict(sign=letter,selected='/'.join(loc),partial_key=corr.fmt(key)))
    assert [r['sign'] for r in rows if r['placements']]==['C','S']
    h.write(OUT/'one_hole.csv',rows)
    h.write(OUT/'completions.csv',fits)
    print(len(rows),len(fits))


if __name__=='__main__':
    main()

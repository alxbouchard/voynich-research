"""Audit the implications of the two conjunctions under explicit binding models."""
from itertools import permutations,product
from fold150 import HERE,save,read,OUT

SMALL=tuple(range(75,80))
PAGES=tuple(range(75,85))
ORDERS=tuple(permutations(SMALL))
FIRST=(77,78,75,76,79)
NEXT=(76,77,79,75,78)
def sequential(order):
    return tuple(f for i in order for f in (i,159-i))
def nested(order):
    return order+tuple(159-i for i in order[::-1])
def joins(sequence):
    return tuple(zip(sequence,sequence[1:]))
def extra(order):
    return joins(sequential(order))[1::2]
def names(edges):
    return ' '.join(f'{i}v-{j}r' for i,j in edges)
def mark(order):
    return ' '.join(map(str,order))

def audit():
    rows=read(HERE/'notes.csv')
    note={r['page']:r for r in rows}
    assert len(rows)==len(note)==20 and note.keys()=={r['page'] for r in read(OUT/'margins.csv')}
    now=joins(PAGES)
    assert nested(SMALL)==PAGES
    seq={s:joins(sequential(s)) for s in ORDERS}
    nes={s:joins(nested(s)) for s in ORDERS}
    constraints={s:set(extra(s)) for s in ORDERS}
    assert len(set(frozenset(g) for g in constraints.values()))==120
    assert not constraints[FIRST].intersection(constraints[NEXT])
    configs=[]
    for s in ORDERS:
        nsol=[sum(set(extra(s)[:k])<=g for g in constraints.values()) for k in range(5)]
        assert nsol==[120,24,6,2,1]
        configs.append(dict(order=mark(s),label='Table14' if s==FIRST else 'Table15' if s==NEXT else '',
                        sequence=mark(sequential(s)),inside=names(seq[s][::2]),outside=names(extra(s)),
                        nested=mark(nested(s)),central=names([nes[s][4]]),n_from_first_four=mark(nsol)))
    save('orders',configs)
    edges=[]
    for i,j in product(PAGES,repeat=2):
        a,b=note[f'f{i}v'],note[f'f{j}r']
        def both(field):
            return int(a[field])*int(b[field])
        pair=(i,j)
        edges.append(dict(verso=a['page'],recto=b['page'],edge=names([pair]),
                  pipes=both('branches'),dots=both('points'),
                  relation='same-leaf' if i==j else 'conjugate' if i+j==159 else 'other-sheet',
                  now=int(pair in now),table14=int(pair in seq[FIRST]),table15=int(pair in seq[NEXT]),
                  n_sequence=sum(pair in e for e in seq.values()),n_nested=sum(pair in e for e in nes.values())))
    assert sum(r['pipes'] for r in edges)==1 and not any(r['dots'] for r in edges)
    assert sum(r['n_sequence'] for r in edges)==sum(r['n_nested'] for r in edges)==9*120
    assert [r['edge'] for r in edges if r['pipes']]==['78v-81r']
    assert [r['n_sequence'] for r in edges if r['pipes']]==[120]
    assert [r['n_nested'] for r in edges if r['pipes']]==[24]
    save('contacts',edges)
    print('same sheet in both',names(sorted(set(seq[FIRST])&set(seq[NEXT]))))
    for nm,s in [('14',FIRST),('15',NEXT)]:
        print(nm,names(extra(s)), 'also current', names(sorted(set(now)&set(seq[s]))))
    print('20 margins, 100 combinations, 120 sequential orders and 120 nested orders checked')
if __name__=='__main__':
    audit()

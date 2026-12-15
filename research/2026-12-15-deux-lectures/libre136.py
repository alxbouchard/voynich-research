"""Adversarial check with arbitrary concatenation across all boundaries on each line."""
from table136 import (iv, OUT, law, minimum, breadth, trie, factors, form)
from controle136 import drawer
from frontieres136 import fields, anchorage
from collections import Counter
from itertools import product
from random import Random
import heapq
import sys


def generators(words):
    atoms = set()
    for w in sorted(words, key=lambda t: (len(t), t)):
        if minimum(w, atoms)[0] < 0:
            atoms.add(w)
    return atoms


class Machine:
    """Trie acceptor with returns to 0 at any complete output."""
    def __init__(self, atoms):
        self.atoms = sorted(atoms)
        labels = [''] + sorted({w[:i] for w in atoms for i in range(1, len(w))})
        ids = {t: i for i, t in enumerate(labels)}
        arcs = [set() for _ in labels]
        for w in atoms:
            for j, t in enumerate(w):
                arcs[ids[w[:j]]].add((t, ids.get(w[:j+1], 0) if j+1 < len(w) else 0))
        self.arcs = list(map(sorted, arcs))

    def distance(self, w):
        n = len(w)
        start = (0, 0)
        seen = {start: 0}
        todo = [(0, start)]
        while todo:
            d, z = heapq.heappop(todo)
            i, p = z
            if z == (n, 0):
                return d
            if d != seen[z]:
                continue
            def put(v, add):
                h = d + add
                if h < seen.get(v, n+1):
                    seen[v] = h
                    heapq.heappush(todo, (h, v))
            if i < n:
                put((i+1, p), 1)
            for t, end in self.arcs[p]:
                put((i, end), 1)
                if i < n:
                    put((i+1, end), int(t != w[i]))
        raise AssertionError('empty string allowed')

    def factors(self, w):
        # Earliest ending disjoint forbidden factors. Any start and end state allowed.
        pos = set(range(len(self.arcs)))
        back = 0
        bad = []
        for j, t in enumerate(w, 1):
            pos = {end for p in pos for s, end in self.arcs[p] if t == s}
            if not pos:
                start = {p for p in range(len(self.arcs))}
                i = j
                while i > back and start:
                    i -= 1
                    start = {p for p, v in enumerate(self.arcs)
                             if any(x==w[i] and end in start for x, end in v)}
                assert not start
                bad.append((i, j, w[i:j]))
                back = j
                pos = set(range(len(self.arcs)))
        return bad


def editor(w, atoms):
    """Unrelated checker. Segment the input and align each piece to each atom."""
    n = len(w)
    price = list(range(n+1))
    for i in range(n):
        for v in atoms:
            row = list(range(n-i+1))
            for k, t in enumerate(v, 1):
                nxt = [k]
                for j, x in enumerate(w[i:], 1):
                    nxt.append(min(row[j]+1, nxt[-1]+1, row[j-1]+(t != x)))
                row = nxt
            for j, val in enumerate(row[1:], i+1):
                price[j] = min(price[j], price[i]+val)
    return price[-1]


def setup():
    weights, _ = law()
    atoms = generators(weights)
    assert atoms <= weights.keys()
    assert len(atoms) == 108
    assert all(minimum(w, atoms-{w})[0]<0 for w in atoms)
    t = trie(atoms)
    assert all(breadth(w, t)[0]>=1 for w in weights)
    return weights, atoms


def control():
    small = ['a','b','aa','ab','ba','bb']
    tested = 0
    for mask in range(64):
        words = {k for j,k in enumerate(small) if mask & (1 << j)}
        machine = Machine(generators(words))
        for length in range(6):
            for s in product('ab', repeat=length):
                w = ''.join(s)
                d = machine.distance(w)
                assert d == editor(w, words)
                assert len(machine.factors(w)) <= d
                assert (d == 0) == (minimum(w, words)[0] >= 0)
                tested += 1
    weights, atoms = setup()
    assert all('q' not in w.replace('qo','') for w in weights)
    m = Machine(atoms)
    draws = list(map(drawer, factors()))
    rng = Random(136333)
    good = bad = 0
    for k in range(100):
        def emit():
            return form(*(f(rng) for f in draws))
        words = [emit() for _ in range(12)]
        left = ''.join(words)
        assert m.distance(left) == 0 and not m.factors(left)
        good += 1
        # Three corruptions, each local to one whole controlled output.
        right = ''.join(''.join(words[j:j+4])+'qe' for j in (0,4,8))
        assert 'qo' in atoms and m.distance(right) == len(m.factors(right)) == 3
        bad += 1
    print(tested, good, bad)
    iv.dump(OUT/'controle_libre.json', dict(exhaustive=tested, joined=good, damaged=bad))
    iv.write_csv(OUT/'atomes.csv', [{'entry':a} for a in sorted(atoms,key=lambda x:(len(x),x))])


def experiment():
    weights, atoms = setup()
    alphabet = set(''.join(atoms))
    m = Machine(atoms)
    t = trie(weights)
    it, a = fields('IT')
    zl, b = fields('ZL')
    res, witnesses, marks = [], [], []
    for loc, x in a.items():
        if loc not in b:
            continue
        y = b[loc]
        r, s = it[loc], zl[loc]
        if (r.group,r.sheet,r.hand) != (s.group,s.sheet,s.hand):
            continue
        w = x.body
        if w != y.body or '?' in w or x.gaps != y.gaps:
            continue
        gaps = [0]+sorted(x.gaps)+[len(w)]
        chunks = [w[i:j] for i,j in zip(gaps,gaps[1:])]
        d = m.distance(w)
        certificates = m.factors(w)
        assert (d == 0) == (breadth(w,t)[0] >= 0)
        assert len(certificates) <= d
        for i, j, v in certificates:
            witnesses.append(dict(loc=loc, start=i, stop=j, forbidden=v, in_alphabet=int(set(v)<=alphabet)))
        cost = sum(m.distance(z) for z in chunks) if len(chunks)>1 else d
        assert cost>=d
        if cost:
            assert editor(w, atoms) == d
            if len(chunks)>1:
                assert sum(editor(z, atoms) for z in chunks)==cost
        res.append(dict(loc=loc, sheet=r.sheet, hand=r.hand, group=r.group, characters=len(w),
                        gaps=len(chunks)-1, in_alphabet=int(set(w)<=alphabet),
                        edits=d, with_gaps=cost, lower=len(certificates)))
        for left, end, word in x.pieces:
            anchor, start = anchorage(x, y, left, end)
            if anchor!='whole' or y.interior(start, start+len(word)):
                continue
            nt = minimum(word, weights)[0]
            if nt<0 or nt>2:
                marks.append(dict(loc=loc, sheet=r.sheet, group=r.group, offset=left, word=word,
                                  turns=nt, in_alphabet=int(set(word)<=alphabet),
                                  line_edits=d, local=' '.join(v for i,j,v in m.factors(word))))
    assert len(res)==2016 and len(marks)==238
    iv.write_csv(OUT/'par_ligne.csv',res)
    iv.write_csv(OUT/'obstacles.csv',witnesses)
    iv.write_csv(OUT/'residus.csv',marks)
    table=[]
    for label, dataset in [('all',res),('alphabet',[r for r in res if r['in_alphabet']])]:
        for code in ('AB','A','B'):
            rows=[r for r in dataset if r['group'] in code]
            table.append(dict(coverage=label, group=code, lines=len(rows), chars=sum(r['characters'] for r in rows),
                              before=sum(r['with_gaps']>0 for r in rows),
                              before_cost=sum(r['with_gaps'] for r in rows),
                              failed=sum(r['edits']>0 for r in rows), cost=sum(r['edits'] for r in rows),
                              hard_lines=sum(r['lower']>0 for r in rows),
                              hard_cost=sum(r['lower'] for r in rows),
                              hard_sheets=len({r['sheet'] for r in rows if r['lower']})))
    print(*table,sep='\n')
    print(Counter(w['forbidden'] for w in witnesses).most_common(15))
    iv.write_csv(OUT/'sans_espaces.csv',table)


if __name__ == '__main__':
    {'controle':control, 'lignes':experiment}[sys.argv[1]]()

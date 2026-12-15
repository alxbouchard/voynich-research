"""Tests and independent recount for the one-off label comparison, study 156.

The definitions follow Stark & Claude Opus 5.5, Appendix E and oo.py. No program
from the external project is imported. NumPy is needed only for the optional
reconstruction of their Monte Carlo reference.
"""
from collections import Counter, defaultdict
from csv import DictReader, DictWriter
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from math import comb, prod
from pathlib import Path
import argparse
import json
import re

BASE = Path(__file__).resolve().parent
DATA = BASE.parents[1]/'voynich_20261028/data'
OUT = BASE/'resultats'
SOURCES = {
    'ZL': ('ZL3b-n.txt', 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
    'IT': ('IT2a-n.txt', '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')
}
CATALOGUE = 'f0daf239a877e169f5587c605d8703f3c7d1bf87ebe213f2f0c5313f5e3b956b'
PLACE = {'P': 'paragraph', 'L': 'label', 'C': 'circle', 'R': 'radial'}
if not __debug__:
    raise RuntimeError('Enable assertions')


def output(name, obj):
    OUT.mkdir(exist_ok=True)
    path = OUT/name
    if name.endswith('.csv'):
        with path.open('w', encoding='utf-8', newline='') as f:
            w = DictWriter(f, fieldnames=list(obj[0]), lineterminator='\n')
            w.writeheader()
            w.writerows(obj)
    else:
        path.write_text(json.dumps(obj, indent=2, sort_keys=True)+'\n', encoding='utf-8')


def tokenize(raw):
    raw = raw.replace('<->', '.')
    while '[' in raw:
        # Select primary values without constructing additional observations.
        raw, edits = re.subn(r'\[([^\]]*)\]', lambda m: m[1].partition(':')[0], raw)
        if not edits:
            break
    raw = re.sub(r'<[^>]*>', '', raw).replace('{', '').replace('}', '')
    for rank, word in enumerate(re.findall(r'[^.,\s]+', raw), 1):
        if re.fullmatch('[a-z]+', word):
            yield rank, word


def corpus(ed):
    path, checksum = SOURCES[ed]
    raw = (DATA/path).read_bytes()
    assert sha256(raw).hexdigest() == checksum
    pages, n_form = {}, Counter()
    panel = None
    for lineno, line in enumerate(raw.decode('latin1').splitlines(), 1):
        head = re.match(r'^<(f\w+)>\s*<!(.*)>', line)
        if head:
            panel = head[1]
            assert panel not in pages
            tags = dict(re.findall(r'\$(\w)=(\w+)', head[2]))
            pages[panel] = []
        row = re.match(r'^<(f\w+)\.(\w+),.([A-Za-z0-9_])\w*>\s+(.+)', line)
        if row:
            assert row[1] == panel and row[3] in PLACE, (ed, lineno)
            for pos, word in tokenize(row[4].strip()):
                pages[panel].append(dict(page=panel, line=row[2], source_line=lineno, rank=pos,
                    unit=row[3], word=word, length=len(word), section=tags.get('I',''),
                    currier=tags.get('L',''), hand=tags.get('H',''), quire=tags.get('Q','')))
                n_form[word] += 1
    return {p: V for p,V in pages.items() if V}, n_form


def distances(pattern):
    """Bit-vector Levenshtein distance, unit weight edit operations."""
    char_mask = defaultdict(int)
    for idx, char in enumerate(pattern):
        char_mask[char] |= 1 << idx
    end = 1 << (len(pattern)-1)
    def calculate(text):
        plus, minus, result = -1, 0, len(pattern)
        for c in text:
            active = char_mask[c] | minus
            diag = (((active & plus) + plus) ^ plus) | active
            left, right = minus | ~(diag | plus), diag & plus
            if left & end:
                result += 1
            elif right & end:
                result -= 1
            left = 1 | (left << 1)
            plus, minus = (right << 1) | ~(diag | left), diag & left
        return result
    return calculate


@lru_cache(maxsize=None)
def chance(n, k, width=40):
    # Conditional on the number of predecessors, their set is uniform.
    stop = min(n-1, width)
    parts = [Fraction(comb(n-1-k, t), comb(n-1, t)) for t in range(stop+1)]
    return (sum(parts) + (n-1-stop)*parts[-1])/n


def classify(pages, counts):
    stock = sorted((s for s in counts if counts[s] >= 10), key=lambda s: -counts[s])
    assert stock
    rows = []
    for page, tokens in pages.items():
        words = [t['word'] for t in tokens]
        for i,t in enumerate(tokens):
            word = t['word']
            if counts[word] != 1:
                continue
            d = distances(word)
            best, near = len(word)+max(map(len, stock))+1, None
            for v in stock:
                if abs(len(word)-len(v)) < best:
                    a = d(v)
                    if a < best:
                        best, near = a, v
                        if best == 1:
                            break
            neighbors = [j for j,v in enumerate(words) if i != j and
                         abs(len(v)-len(word)) <= 2 and d(v) <= 2]
            prior = [j for j in neighbors if 0 < i-j <= 40]
            later = [j for j in neighbors if 0 < j-i <= 40]
            def which(index):
                return f"{tokens[index]['line']}.{tokens[index]['rank']}" if index is not None else ''
            rows.append(dict(**t, freq_d=best, nearest=near, n_panel=len(words), order=i+1,
                             neighbors=len(neighbors), left=which(prior[-1] if prior else None),
                             right=which(later[0] if later else None),
                             forward=int(best>=3 and not prior), backward=int(best>=3 and not later),
                             panel=int(best>=3 and not neighbors),
                             random_prob=round(float(chance(len(words),len(neighbors))) if best>=3 else 0.0, 10)))
    assert len(rows) == sum(v==1 for v in counts.values())
    return rows


def catalogue(rows, supplied):
    assert sha256(supplied.read_bytes()).hexdigest() == CATALOGUE
    with supplied.open(encoding='utf-8', newline='') as f:
        ref = list(DictReader(f))
    got = [t for t in rows if t['forward']]
    a = [(t['word'],t['page'],t['line'],t['word_in_line'],t['placement'],t['length'],
          t['dist_frequent'],t['nearest_frequent']) for t in ref]
    b = [(t['word'],t['page'],t['line'],str(t['rank']),PLACE[t['unit']],str(t['length']),
          str(t['freq_d']),t['nearest']) for t in got]
    assert a == b and len(a) == 1328, (len(a),len(b),list(set(a)-set(b))[:3],list(set(b)-set(a))[:3])
    return dict(rows=len(a), sha256=CATALOGUE, ordered_fields=
        ['word','page','line','word_in_line','placement','length','dist_frequent','nearest_frequent'])


def describe(rows):
    return dict(hapax=len(rows), forward=sum(x['forward'] for x in rows),
                backward=sum(x['backward'] for x in rows), panel=sum(x['panel'] for x in rows),
                retained_both=sum(x['forward'] and x['backward'] for x in rows),
                changed=sum(x['forward']!=x['backward'] for x in rows),
                expected_uniform=round(float(sum(chance(x['n_panel'],x['neighbors']) for x in rows
                                               if x['freq_d']>=3)),8))


def montecarlo(rows, control_length):
    """Same group ordering and RNG as cluster.py C1, with a two-sided centred tail."""
    import numpy as np
    groups = defaultdict(list)
    for i,t in enumerate(rows):
        g = (t['section'],t['currier'])
        if control_length:
            g += (max(4,min(11,t['length'])),)
        groups[g].append(i)
    seed, runs = int(control_length), 2000
    rng = np.random.default_rng(seed)
    original = np.array([bool(t['forward']) for t in rows])
    labels, paras = [np.array([t['unit']==k for t in rows]) for k in 'LP']
    def delta(mask):
        return mask[labels].mean() - mask[paras].mean()
    observed = delta(original)
    null = []
    for _ in range(runs):
        mask = original.copy()
        for idx in groups.values():
            mask[idx] = rng.permutation(mask[idx])
        null.append(delta(mask))
    center = np.mean(null)
    extreme = sum(abs(z-center) >= abs(observed-center) for z in null)
    return dict(length=control_length, seed=seed, permutations=runs, difference=round(float(observed),10),
                null_mean=round(float(center),10), extreme=int(extreme), raw_p=(1+int(extreme))/(runs+1))


def stratify(rows):
    split = defaultdict(list)
    for t in rows:
        if t['unit'] in 'LP':
            split[t['page'], t['length']].append(t)
    mixed = []
    for (p, k), records in sorted(split.items()):
        l, b = [[t for t in records if t['unit']==u] for u in 'LP']
        if not l or not b:
            continue
        assert len({(x['hand'],x['quire'],x['section']) for x in records}) == 1
        x, y = sum(t['panel'] for t in l), sum(t['panel'] for t in b)
        leaf = 'f85-86' if p == 'fRos' or p.startswith(('f85','f86')) else re.match(r'f\d+',p)[0]
        mixed.append(dict(page=p, leaf=leaf, length=k, hand=l[0]['hand'],
                          quire=l[0]['quire'], section=l[0]['section'], L=len(l), P=len(b),
                          isolated_L=x, isolated_P=y, pairs=len(l)*len(b),
                          wins=x*(len(b)-y), losses=y*(len(l)-x)))
    return mixed


def distribution(specs):
    mass = Counter({0:1})
    for n,m,k in specs:
        law = [(j,comb(n,j)*comb(m,k-j)) for j in range(max(k-m,0), min(n,k)+1)]
        acc = Counter()
        for i,v in mass.items():
            for j,w in law:
                acc[i+j] += v*w
        mass = acc
    assert sum(mass.values()) == prod(comb(n+m,k) for n,m,k in specs)
    return mass


def contrast(strata):
    total = lambda key: sum(t[key] for t in strata)
    if not strata:
        return dict(pairs=0,auc=None)
    ties = total('pairs') - total('wins') - total('losses')
    return dict(pairs=total('pairs'), wins=total('wins'), losses=total('losses'),
                ties=ties, auc=float(Fraction(2*total('wins')+ties, 2*total('pairs'))))


def exact(strata):
    specs = [(t['L'],t['P'],t['isolated_L']+t['isolated_P']) for t in strata]
    dist = distribution(specs)
    observed = sum(t['isolated_L'] for t in strata)
    total = sum(dist.values())
    tail = lambda x: sum(q for h,q in dist.items() if h>=x)
    critical = min([i for i in dist if 40*tail(i)<=total] or [max(dist)+1])
    def tilted(n,m):
        # Fixed-margin odds n/m. A common denominator cancels within a single tilt.
        w = {i:v*n**(i-min(dist))*m**(max(dist)-i) for i,v in dist.items()}
        return {i:Fraction(v,sum(w.values())) for i,v in w.items()}
    power, export = {}, []
    for n,m in [(1,4),(1,1),(2,1),(4,1)]:
        wt = tilted(n,m)
        power[str(Fraction(n,m))] = float(sum(v for i,v in wt.items() if i>=critical))
        for i in sorted(wt):
            export.append(dict(odds=str(Fraction(n,m)),hits=i,probability=float(wt[i]),
                               null_ways=dist[i],null_tail=tail(i),null_total=total))
    assert power['1']<=0.025 and power['1/4']<=power['1']<=power['2']<=power['4']
    omitted = {f:contrast([r for r in strata if r['leaf']!=f])['auc']
               for f in sorted({t['leaf'] for t in strata})}
    evidence = contrast(strata)
    p = tail(observed)/total
    full = bool(strata and p<=0.025 and evidence['auc']>=0.55 and
                all(v is not None and v>0.5 for v in omitted.values()))
    return dict(panels=len({t['page'] for t in strata}), leaves=len(omitted),
                strata=len(strata), informative=sum(0<k<n+m for n,m,k in specs),
                labels=sum(z[0] for z in specs), paragraphs=sum(z[1] for z in specs),
                isolated_labels=observed, isolated_paragraphs=sum(t['isolated_P'] for t in strata),
                expected=sum(i*q for i,q in dist.items())/total,
                upper_p=p, critical=critical, power=power, omission_auc=omitted, **evidence,
                count_sensitive=power['4']>=0.8, passes=full), export


def checks():
    assert list(tokenize('aa.b?c.[ch:k]oi<->d{ea},f<!n>gh')) == [(1,'aa'),(3,'choi'),(4,'dea'),(5,'fgh')]
    def edit(a,b):
        row = list(range(len(a)+1))
        for j, y in enumerate(b):
            up, row = row, [j+1]
            for i,x in enumerate(a):
                row.append(min(up[i]+(x!=y),1+up[i+1],1+row[i]))
        return row[-1]
    words = [''.join(x) for n in range(1,6) for x in product('ab',repeat=n)]
    for a in words:
        d = distances(a)
        for b in words:
            assert d(b) == edit(a,b)
    for n in range(1,10):
        for k in range(n):
            for w in (0,2,40):
                brute = [int(all(j>=min(w,i) for j in v)) for v in combinations(range(n-1),k)
                         for i in range(n)]
                assert chance(n,k,w)==Fraction(sum(brute),len(brute))
    s = [(2,3,2),(1,3,3),(2,1,1)]
    by_hand = [[sum(j<n for j in v) for v in combinations(range(n+m),k)] for n,m,k in s]
    assert distribution(s) == Counter(map(sum,product(*by_hand)))
    return dict(word_pairs=len(words)**2, enumeration=prod(map(len,by_hand)), windows=135)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--catalogue',type=Path)
    cli.add_argument('--permutations',action='store_true')
    cli.add_argument('--checks-only',action='store_true')
    args = cli.parse_args()
    print('checks',checks(),flush=True)
    if args.checks_only:
        return
    for ed in SOURCES:
        pages, c = corpus(ed)
        rows = classify(pages,c)
        groups = {u:describe([t for t in rows if t['unit']==u]) for u in PLACE}
        summary = dict(name=SOURCES[ed][0],sha256=SOURCES[ed][1],panels=len(pages),
                       tokens=sum(c.values()), types=len(c), units=groups, all=describe(rows))
        if ed=='ZL' and args.catalogue:
            print('catalogue',catalogue(rows,args.catalogue),flush=True)
        if ed=='ZL' and args.permutations:
            perms = [montecarlo(rows,control) for control in (False,True)]
            output('permutations.json',perms)
            print('Monte Carlo',perms,flush=True)
        strata = stratify(rows)
        summary['comparison'], weights = exact(strata)
        output(ed+'-law.csv',weights)
        output(ed+'-strata.csv',strata)
        output(ed+'-positions.csv',rows)
        output(ed+'-summary.json',summary)
        print(ed,summary,flush=True)


if __name__=='__main__':
    main()

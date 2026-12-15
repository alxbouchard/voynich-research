"""IT-only predictions and necessary conditions. No use of alternative readings."""
from table136 import (OUT, LG, iv, source, text, pages, law, strict, surface, predict,
                      minimum, breadth, trie)
from collections import Counter, defaultdict
import re


def boundaries(js):
    return ' '.join(map(str, js))


def inventory():
    raw = source.parse_ivtff_with_sections(str(LG / 'data/IT2a-n.txt'))
    fb, single, counts = source.get_fallback_hapax(raw)
    assert counts == Counter(w for line in pages('IT').values() for w in line)
    pools = source.test_relaxations(set(fb))
    union = set.union(*(v for k, v in pools.items() if k != 'combined'))
    target = pools['suffix_extension']
    assert (len(raw), len(counts), len(single), len(fb), len(target)) == (37886, 8148, 5645, 4044, 1690)
    summary = dict(all_tokens=len(raw), all_types=len(counts), all_hapax=len(single),
                   refused_singletons=len(fb), **{k: len(v) for k, v in pools.items()},
                   union_of_four=len(union), extra_combined=len(pools['combined'] - union),
                   union_only=len(union - pools['combined']))
    iv.dump(OUT / 'reproduction.json', summary)
    print(summary)
    return fb, counts, target


def sheet_and_attestations():
    sheets, seen = {}, defaultdict(set)
    for line in text('IT'):
        if row := iv.PAGE.match(line):
            meta = dict(iv.META.findall(row[2]))
            if 'Q' in meta and 'B' in meta:
                sheets[row[1]] = meta['Q'] + meta['B']
        if not (m := iv.LINE.match(line)) or m[1] not in sheets:
            continue
        body = re.sub(r'<![^>]*>|<@H=.>|<%>|<\$>', '', m[5]).strip()
        body = re.sub(r'\[[^\]]*\]|\{[^}]*\}', '?', body)
        for w in re.split(r'<->|<~>|\.', body):
            if re.fullmatch('[a-z]+', w):
                seen[w].add(sheets[m[1]])
    return sheets, seen


def stats(v, domain, name, token=True):
    count = Counter()
    for w, n in domain.items():
        r = v[w]
        n = n if token else 1
        k = r['turns']
        count['n'] += n
        count['one' if k == 1 else 'two' if k == 2 else 'more' if k > 2 else 'never'] += n
        count['strict'] += n * r['strict']
        count['double_possible'] += n * (r['ways'] > 0)
        count['ambiguous'] += n * (r['ways'] > 1)
        count['not_simple'] += n * (1-r['simple'])
    return dict(set=name, unit='tokens' if token else 'types',
                **{k: count[k] for k in 'n strict one two more never double_possible ambiguous not_simple'.split()})


def main():
    fb, counts, target = inventory()
    sheets, seen = sheet_and_attestations()
    weights, paths = law()
    root = trie(weights)
    assert all(strict(w) for w in weights)
    support = {}
    predictions = []
    for w, n in sorted(counts.items()):
        a, b, witness = minimum(w, weights)
        assert (a, b) == breadth(w, root)
        assert (a < 0 or ''.join(witness) == w) and (a == 1) == (w in weights)
        js, mode, center, greedy = predict(w, weights)
        support[w] = dict(word=w, count=n, strict=int(bool(strict(w))),
                          simple=int(bool(re.fullmatch('[a-z]+', w))),
                          turns=a, shortest=b, witness='+'.join(witness), ways=len(js))
        if w not in target:
            continue
        loc = fb[w][0]
        sh = sheets.get(loc.split('.')[0], '')
        ss = surface(w)
        assert ss and greedy in ss and a != 1
        both = [j for j in js if j in ss]
        outside = [j for j in js if sh and seen[w[:j]]-{sh} and seen[w[j:]]-{sh}]
        by_row = sum(len(paths[w[:j]]) * len(paths[w[j:]]) for j in js)
        latent = sum(paths[w[:j]].total() * paths[w[j:]].total() for j in js)
        rowpairs = {(r, s) for j in js for r in paths[w[:j]] for s in paths[w[j:]]}
        assert (a == 2) == bool(js)
        assert latent >= by_row >= len(rowpairs)
        predictions.append(dict(loc=loc, sheet=sh, word=w, turns=a, witness='+'.join(witness),
                                suffix=boundaries(ss), greedy=greedy, valid=boundaries(js), n=len(js),
                                mode=mode, middle=center, compatible=boundaries(both),
                                greedy_possible=int(greedy in js), elsewhere=boundaries(outside),
                                compatible_elsewhere=boundaries([j for j in both if j in outside]),
                                row_pairs=len(rowpairs), joint_row_cut=by_row, paths=latent))
    assert len(predictions) == len(target)
    iv.write_csv(OUT / 'predictions.csv', predictions)
    iv.write_csv(OUT / 'lexique.csv', support.values())
    datasets = {'IT': counts, 'IT-simple': {w:n for w,n in counts.items() if support[w]['simple']},
                'IT-fail-strict': {w:n for w,n in counts.items() if not support[w]['strict']},
                'IT-fail-GenB': {w:n for w,n in counts.items() if w not in weights},
                'IT-fail-singletons': {w:1 for w in fb},
                'IT-extension': {w:1 for w in target},
                'IT-fail-singletons-other': {w:1 for w in fb if w not in target}}
    stats_it = [stats(support, domain, name, token)
                for name, domain in datasets.items() for token in [True, False]]
    iv.write_csv(OUT / 'besoins.csv', stats_it)
    print(*[r for r in stats_it if r['unit'] == 'tokens'], sep='\n')
    d = {k:sum(bool(r[k]) for r in predictions)
         for k in 'sheet valid mode compatible greedy_possible elsewhere compatible_elsewhere'.split()}
    d.update(single_cut=sum(r['n'] == 1 for r in predictions),
             single_rowpair=sum(r['row_pairs'] == 1 for r in predictions),
             one_cut_many_rowpairs=sum(r['n'] == 1 and r['row_pairs'] > 1 for r in predictions),
             several_cuts_single_pair=sum(r['n'] > 1 and r['row_pairs'] == 1 for r in predictions),
             several_suffix=sum(' ' in r['suffix'] for r in predictions),
             equal_weight_ties=sum(r['n'] and not r['mode'] for r in predictions))
    iv.dump(OUT / 'jonctions.json', d)
    print(d)


if __name__ == '__main__':
    main()

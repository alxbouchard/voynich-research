"""Score the fixed IT predictions against ZL annotations of word spacing."""
from collections import Counter, defaultdict
import csv
import re
from pathlib import Path
from table136 import OUT, iv, text
from prevoir136 import stats


def read(name):
    with (OUT / name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


class Stream:
    """Retain obstacles. '?' represents an entire unusable field. It cannot be aligned."""
    def __init__(self, raw):
        s = re.sub(r'<![^>]*>|<@H=.>', '', raw).strip().removeprefix('<%>').removesuffix('<$>')
        s = re.sub(r'\[[^\]]*\]|\{[^}]*\}', '?', s)
        items = re.split(r'(<->|<~>|\.|,)', s)
        self.body, self.limits, self.pieces = '', {}, []
        for i in range(0, len(items), 2):
            t = items[i] if re.fullmatch(r'[a-z]+', items[i]) else '?'
            l = len(self.body)
            self.body += t
            u = len(self.body)
            if i + 1 < len(items):
                self.limits[u] = items[i+1]
            if t != '?':
                self.pieces.append((l, u, t))
        self.gaps = {v for v, k in self.limits.items() if k.startswith('<')}

    def strong(self, i):
        return i in (0, len(self.body)) or self.limits.get(i) in ('.', '<->', '<~>')

    def interior(self, l, u):
        return [(i-l, k) for i, k in self.limits.items() if l < i < u]


def anchorage(a, b, l, u):
    if not a.strong(l) or not a.strong(u):
        return 'weak IT', None
    n, m = len(a.body), len(b.body)
    same = a.body == b.body and '?' not in a.body and a.gaps == b.gaps
    left = (u <= m and a.body[:u] == b.body[:u] and '?' not in a.body[:u] and
            {i for i in a.gaps if i <= u} == {i for i in b.gaps if i <= u})
    right = (n-l <= m and a.body[l:] == b.body[m-n+l:] and '?' not in a.body[l:] and
             {n-i for i in a.gaps if i >= l} == {m-i for i in b.gaps if i >= m-n+l})
    if left and right and n != m:
        return 'conflict', None
    if not left and not right:
        return 'no anchor', None
    offset = 0 if left else m-n
    L, U = l+offset, u+offset
    if not b.strong(L) or not b.strong(U):
        return 'weak ZL', None
    assert b.body[L:U] == a.body[l:u] and not {i for i in b.gaps if L < i < U}
    return ('whole' if same else 'both' if left and right else 'left' if left else 'right'), L


def fields(tr):
    valid = {r.loc:r for r in iv.read_ivt(tr + '-char')[0]}
    stream = {}
    for x in text(tr):
        if (m := iv.LINE.match(x)) and m[4] == 'P0':
            loc = m[1] + '.' + m[2]
            if loc in valid:
                stream[loc] = Stream(m[5])
    assert stream.keys() == valid.keys()
    return valid, stream


def check():
    def trial(x, y, idx, expected):
        a, b = Stream(x), Stream(y)
        l, u, w = a.pieces[idx]
        op, start = anchorage(a, b, l, u)
        score = (op, b.interior(start, start+len(w)) if start is not None else None)
        assert score == expected, (x, y, score)
    trial('ab.cd', 'a,b.c.d', 1, ('whole', [(1, '.')]))
    trial('ab.cd', 'a,b.c.d', 0, ('whole', [(1, ',')]))
    trial('ab<->cd', 'a,b.c.d', 1, ('no anchor', None))
    trial('a.by.c', 'a,by.c', 1, ('weak ZL', None))
    trial('x.ab.y', 'xx.a,b.y', 1, ('right', [(1, ',')]))
    trial('ab.y', 'ab.ab.y', 0, ('conflict', None))
    trial('a.bc.d', 'a.bc.[d:q]', 1, ('left', []))
    trial('a.bc.d', 'a.b.c<->d', 1, ('no anchor', None))
    trial('a.bc.d', '{x.y}.b,c.d', 1, ('right', [(1, ',')]))
    trial('ab.y?', 'a,b.y?', 0, ('left', [(1, ',')]))
    trial('a.bc.d', 'a.b<c>c.d', 1, ('no anchor', None))
    trial('ab.cd.ef', 'ab.c.d.ef', 1, ('whole', [(1, '.')]))
    trial('a.bcd.e', 'a.b.c,d.e', 1, ('whole', [(1, '.'), (2, ',')]))


def gather():
    pred = {p['word']:p for p in read('predictions.csv')}
    support = {p['word']: dict(p, **{k:int(p[k]) for k in ['strict', 'simple', 'turns', 'ways']})
               for p in read('lexique.csv')}
    it, aa = fields('IT')
    zl, bb = fields('ZL')
    groups = defaultdict(Counter)
    matches = {}
    lines = Counter()
    for loc, x in it.items():
        if loc not in zl or (x.group, x.hand, x.sheet) != (zl[loc].group, zl[loc].hand, zl[loc].sheet):
            continue
        lines['paired_P0'] += 1
        a, b = aa[loc], bb[loc]
        if a.body == b.body and '?' not in a.body and a.gaps == b.gaps:
            lines['same_string_and_gaps'] += 1
        for l, u, w in a.pieces:
            where, start = anchorage(a, b, l, u)
            target = w in pred and pred[w]['loc'] == loc
            if start is None:
                if target:
                    assert w not in matches
                    matches[w] = (loc, where)
                continue
            assert w in support and support[w]['simple']
            inner = b.interior(start, start + len(w))
            mark = 'none' if not inner else 'several' if len(inner) > 1 else 'dot' if inner[0][1] == '.' else 'comma'
            border = int(bool({l,u} & a.gaps or {start,start+len(w)} & b.gaps))
            for domain in (['all_anchors', 'whole'] if where == 'whole' else ['all_anchors']):
                groups[domain+'_all'][w] += 1
                if mark == 'none':
                    groups[domain+'_no_split'][w] += 1
                    if not border:
                        groups[domain+'_no_split_no_gap_edge'][w] += 1
            if not target:
                continue
            assert w not in matches and x.sheet == pred[w]['sheet']
            matches[w] = dict(loc=loc, anchor=where, sheet=x.sheet, group=x.group, hand=x.hand,
                              word=w, left_it=l, left_zl=start, beside_gap=border,
                              spacing=mark, inside=' '.join(str(j)+ch for j,ch in inner),
                              cut=inner[0][0] if len(inner)==1 else 0,
                              valid=pred[w]['valid'], n=int(pred[w]['n']),
                              **{k:int(pred[w][k]) for k in ('mode', 'middle', 'greedy', 'turns')})
    eligible = []
    excluded = []
    for w, p in sorted(pred.items()):
        loc = p['loc']
        if w not in matches:
            reason = ('outside IT' if loc not in it else 'outside ZL' if loc not in zl else
                      'metadata' if loc not in aa or loc not in bb or
                      (it[loc].group,it[loc].hand,it[loc].sheet) != (zl[loc].group,zl[loc].hand,zl[loc].sheet)
                      else 'not plain IT field')
        elif isinstance(matches[w], tuple):
            reason = matches[w][1]
        else:
            eligible.append(matches[w])
            continue
        excluded.append(dict(loc=loc, word=w, reason=reason))
    assert len(eligible)+len(excluded)==len(pred)
    iv.write_csv(OUT/'frontieres.csv', eligible)
    iv.write_csv(OUT/'exclusions.csv', excluded)
    iv.write_csv(OUT/'accords.csv', [stats(support, data, name, token)
                                     for name, data in sorted(groups.items()) for token in (True, False)])
    print(lines, Counter(q['reason'] for q in excluded))
    print(Counter((q['anchor'],q['spacing']) for q in eligible))
    iv.dump(OUT/'lignes.json', dict(lines, eligible=len(eligible), excluded=len(excluded)))
    return eligible


def symmetry(delta):
    dist = Counter({0:1})
    for j in delta.values():
        nxt = Counter()
        for k, n in dist.items():
            nxt[k+j] += n
            nxt[k-j] += n
        dist = nxt
    return sum(n for k, n in dist.items() if k >= sum(delta.values())) / dist.total()


def score(rows, corpus, mark, case):
    d = Counter()
    for r in rows:
        d[r['sheet']] += int(r['mode']==r['cut']) - int(r['middle']==r['cut'])
    return dict(selection=corpus, spacing=mark, group=case, n=len(rows), sheets=len(d),
                possible_truth=sum(r['cut'] in list(map(int,r['valid'].split())) for r in rows),
                abstain=sum(not r['mode'] for r in rows),
                **{k:sum(r[k]==r['cut'] for r in rows) for k in ['mode','middle','greedy']},
                advantage=sum(d.values()), p=symmetry(d))


def main():
    check()
    observed = gather()
    test = []
    tab = []
    for corpus in ('whole','all_anchors','extra_only','whole_away_from_gap'):
        use = [r for r in observed if (corpus=='all_anchors' or (corpus=='whole' and r['anchor']=='whole') or
               (corpus=='extra_only' and r['anchor']!='whole') or
               (corpus=='whole_away_from_gap' and r['anchor']=='whole' and not r['beside_gap']))]
        for mark in ('any_single','dot','comma'):
            rows = [r for r in use if r['cut'] and (mark=='any_single' or r['spacing']==mark)]
            for group, dataset in [('all',rows),('possible',[r for r in rows if r['n']]),
                                   ('unique',[r for r in rows if r['n']==1]),
                                   ('ambiguous',[r for r in rows if r['n']>1])]:
                test.append(score(dataset, corpus, mark, group))
        for mark in ('none','dot','comma','several'):
            rows = [r for r in use if r['spacing']==mark]
            tab.append(dict(selection=corpus, spacing=mark, n=len(rows), sheets=len({r['sheet'] for r in rows}),
                            possible=sum(r['n']>0 for r in rows), several=sum(r['n']>1 for r in rows),
                            more=sum(r['turns']>2 for r in rows), never=sum(r['turns']<0 for r in rows)))
    iv.write_csv(OUT/'scores.csv', test)
    iv.write_csv(OUT/'espaces.csv', tab)
    print(*[r for r in test if r['selection'] in ['whole','all_anchors'] and
            r['group']=='ambiguous'], sep='\n')


if __name__ == '__main__':
    main()

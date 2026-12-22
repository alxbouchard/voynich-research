"""Pin paper sources and preserve a union of paragraph-level screens. No predictive model."""
from pathlib import Path
from hashlib import sha256
import csv
import re
from collections import Counter

HERE = Path(__file__).resolve().parent
M = r'\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\b'
F = r'\b(?:flower|bloom|blossom)(?:ing|s|ed)?\b'
MONTH = re.compile(M)
FLOWER = re.compile(F, re.I)
A = re.compile('(?i:' + F + ')[^.;]{0,24}' + M)
REF = re.compile(r'\b(former|latter|respectively|first of these|last named|first.named|second.named)\b', re.I)
BLOCK = re.compile(r'(?:^|\n\s*?\n)(.+?)(?=\n\s*?\n|\Z)', re.S)
MONTHS = 'January February March April May June July August September October November December'.split()


def require(test, message):
    if not test:
        raise ValueError(message)


def sha(raw):
    return sha256(raw).hexdigest()


def readcsv(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def writecsv(path, rows):
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def registry():
    rr = readcsv(HERE / 'controls/sources.csv')
    require(len({r['id'] for r in rr}) == len(rr) == 64, 'source count')
    for row in rr:
        n = row['id']
        require(n.isascii() and n.isdecimal() and 1 <= int(n) <= 100000, 'source id')
        require(row['mirror'] == f'https://gutenberg.pglaf.org/cache/epub/{n}/pg{n}.txt', 'mirror')
        require(row['catalog'] == 'https://www.gutenberg.org/ebooks/' + n, 'catalog')
    return rr


def read_source(folder, row):
    p = folder / (row['id'] + '.txt')
    require(not p.is_symlink() and p.is_file() and p.stat().st_size == int(row['bytes']), 'size ' + row['id'])
    raw = p.read_bytes()
    require(sha(raw) == row['sha256'], 'version ' + row['id'])
    return raw.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')


def flags(s):
    if len(s) > 2400:
        return ''
    months = list(MONTH.finditer(s))
    if len({m[0][:3] for m in months}) < 2:
        return ''
    terms = list(FLOWER.finditer(s))
    if not terms:
        return ''
    a = len({MONTH.search(g[0])[0][:3] for g in A.finditer(s)}) >= 2
    near = [(i, m[0][:3]) for i, u in enumerate(terms) for m in months
            if max(u.start()-m.end(), m.start()-u.end()) <= 24 and
            not re.search(r'[.;?!]', s[min(u.end(), m.end()):max(u.start(), m.start())])]
    b = any(i != j and m != n for i, m in near for j, n in near)
    return 'A' * a + 'B' * b + 'C' * bool(REF.search(s))


def clean(s):
    return ' '.join(s.split())


def inventory(folder):
    candidates, coverage, files = [], [], {}
    for row in registry():
        book = row['id']
        t = files[book] = read_source(folder, row)
        counts = Counter()
        for b in BLOCK.finditer(t):
            counts['blocks'] += 1
            body = b[1]
            s = clean(body)
            f = flags(s)
            if not f:
                continue
            counts['union'] += 1
            counts.update(f)
            n = t.count('\n', 0, b.start(1)) + 1
            candidates.append(dict(case=len(candidates)+1, book=book, line=n,
                                   last=n+body.count('\n'), screens=f,
                                   sha256=sha(s.encode('utf-8')), text=s))
        coverage.append(dict(book=book, group=row['group'], **{k:counts[k] for k in ['blocks','A','B','C','union']}))
    require(len(candidates) == 295, 'unexpected screening population')
    return candidates, coverage, files


TIME = re.compile(r'(?im)^[ \t]*The [Tt][iy]me\.[ \t]*$\n\s*([^\n]+(?:\n[^\n]+)*)')
OLD = re.compile(r"\b(?:(?:I|J)anuar\w*|Februar\w*|March|Aprill?|May|[IJ]une|[IJ]uly|[IJ]ulie|[IJ]unie|August|September|October|No[uv]ember|December)\b")
SIGN = re.compile(r"\b(?:first|1|firstly|last|second|latter|former|later|next|third|fourth|fifth|sixth|other|both|two|the one|the rest)\b", re.I)


def month(token):
    w = token.lower().replace('v','u')
    if w.startswith('i'):
        w = 'j' + w[1:]
    if w.startswith('noue'):
        w = w.replace('noue','nove')
    w = {'julie':'july','junie':'june','sept':'sep'}.get(w, w)
    return [i[:3].lower() for i in MONTHS].index(w[:3])+1


def verify_cross(t):
    rows = readcsv(HERE/'controls/times.csv')
    heads = list(TIME.finditer(t))
    require(len(rows) == len(heads) == 192, 'Parkinson heading count')
    keep = set()
    for h, row in zip(heads, rows):
        s = clean(h[1])
        line = 1 + t.count('\n',0,h.start(1))
        ms = [month(m) for m in OLD.findall(s)]
        eligible = len(set(ms)) > 1 and SIGN.search(s) is not None
        require((line, line+h[1].count('\n'), '|'.join(map(str,ms)), int(bool(SIGN.search(s))),
                 int(eligible), sha(s.encode())) == (
                 int(row['line']), int(row['end']), row['months'], int(row['cue']),
                 int(row['candidate']), row['sha256']), 'time ' + str(line))
        if row['result'] == 'exploratory':
            require(eligible, 'heading eligibility')
            keep.add(line)
    require(keep == {int(c['line']) for c in readcsv(HERE/'controls/cross.csv')}, 'heading set')
    return rows


def gather(folder):
    candidates, coverage, files = inventory(folder)
    require(coverage == [{k:(v if k in ('book','group') else int(v)) for k,v in row.items()}
                         for row in readcsv(HERE/'controls/coverage.csv')], 'book-by-book count')
    decisions = readcsv(HERE/'controls/screening.csv')
    require(len(decisions) == len(candidates), 'paragraph count')
    for rec, gold in zip(candidates, decisions):
        require(all(str(v) == gold[k] for k,v in rec.items() if k!='text'), 'paragraph provenance')
    anchors = readcsv(HERE/'controls/anchors.csv')
    require([r['case'] for r in decisions if r['decision']=='retain'] ==
            [r['case'] for r in anchors], 'natural cases')
    for a in anchors:
        q = candidates[int(a['case'])-1]
        require(a['book']==q['book'] and int(a['line'])==q['line'], 'reference')
    times = verify_cross(files['69425'])
    return candidates, {n:t.splitlines() for n,t in files.items()}, times

"""Offline page-locator checks. Python 3.9+. No document text or network access."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
ROOT = 'uuid:3babfa90-7138-11e2-b1d4-005056827e51'
FILTER = f'root_pid:"{ROOT}" AND datum_str:1969 AND '
HOST = 'https://kramerius5.nkp.cz/search/api/v5.0/'
FIELDS = 'PID,title,dc.title,dc.creator,root_title,root_pid,policy,dostupnost,fedora.model,details,datum_str'
PARTS = [
    ('A', 'a5334a60-23df-11e6-8803-005056827e51', 312),
    ('B', '72ef10bc-d22e-4fca-9373-17ae85197d6f', 313),
]
PAGES = list(range(95, 111))
IDS = [f'Q{i:02}' for i in range(1, 53)]
COLUMNS = ['id', 'terms', 'rows', 'total_records', 'A', 'B', 'sha256', 'url']
CIDS = ['series', 'issue', 'position', 'page', 'pid', 'url']
IDPAT = r'uuid:[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}'


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def table(src, header):
    with src.open(encoding='utf-8', newline='') as f:
        rows = csv.DictReader(f)
        check(rows.fieldnames == header, f'{src.name} header')
        result = list(rows)
    check(all(set(row) == set(header) and None not in row.values()
              for row in result), f'{src.name} fields')
    return result


def url(terms, rows):
    return (HOST + 'search?q=' + quote(FILTER + terms, safe='*')
            + '&fl=' + FIELDS + '&rows=' + str(rows) + '&wt=json')


def read(source, code, expected):
    path = source / (code + '.json')
    check(path.is_file() and not path.is_symlink(), code + ' regular file')
    data = path.read_bytes()
    check(hashlib.sha256(data).hexdigest() == expected, code + ' digest')
    return json.loads(data)


def mapping(rows):
    result = {}
    check(len(rows) == 2 * len(PAGES), 'page count')
    for (series, issue, _), subset in zip(PARTS, (rows[:16], rows[16:])):
        for page, row in zip(PAGES, subset):
            pid = row['pid']
            check((row['series'], row['issue'], row['page'], row['position']) ==
                  (series, 'uuid:' + issue, str(page), str(page + 1)), 'page sequence')
            check(re.fullmatch(IDPAT, pid) and pid not in result, 'page identifier')
            check(row['url'] == 'https://ndk.cz/view/' + pid, 'page URL')
            result[pid] = (series, page)
    return result


def issue(data, series, size, ids):
    check(isinstance(data, list) and len(data) == size, 'issue size ' + series)
    matched = {}
    for k, row in enumerate(data):
        if row['title'] not in {str(p) for p in PAGES} or row['model'] != 'page':
            continue
        page = int(row['title'])
        pid = row['pid']
        check(pid not in matched and k == page + 1 and row['root_pid'] == ROOT and
              row['policy'] == 'private' and row['details']['pagenumber'].strip() == str(page),
              'issue page ' + series)
        matched[pid] = (series, page)
    check(matched == {pid: value for pid, value in ids.items() if value[0] == series},
          'mismatched issue ' + series)


def select(records, ids):
    hits = {'A': [], 'B': []}
    seen = set()
    for item in records:
        pid = item['PID']
        check(pid not in seen and re.fullmatch(IDPAT, pid), 'duplicate or malformed hit')
        seen.add(pid)
        check(item['root_pid'] == ROOT and item['datum_str'] == '1969', 'scope of hit')
        if pid in ids:
            series, page = ids[pid]
            check(item['fedora.model'] == 'page' and item['dc.title'] == str(page)
                  and item['dostupnost'] == 'private', 'article metadata')
            hits[series].append(page)
    return [' '.join(map(str, sorted(hits[s]))) for s in ('A', 'B')]


def response(data, row, ids):
    params = data['responseHeader']['params']
    check(data['responseHeader']['status'] == 0 and
          params['q'] == FILTER + row['terms'] and params['fl'] == FIELDS and
          str(params['rows']) == row['rows'], 'query ' + row['id'])
    res = data['response']
    records = res['docs']
    check(res['start'] == 0 and len(records) == res['numFound'] == int(row['total_records']),
          'incomplete result ' + row['id'])
    check(select(records, ids) == [row['A'], row['B']], 'page mismatch ' + row['id'])


EXTRA_PID = 'uuid:f3ba173b-3932-4115-b87e-86dcec916d3b'
EXTRA_HASHES = {
    'S': '5a49067fa2affeb1cad02dbe57eea7e2e68b784895e09a83b1c4db95ba7719a8',
    'pages': '1208605c2bde3b483a44e1b9d4de1101c3241d344ec94a364eb1e2c9f739a19a',
}


def select_range(rows, end):
    empty, different, count = set(), set(), 0
    for row in rows:
        pair = []
        for tag in ('A', 'B'):
            values = [int(p) for p in row[tag].split()]
            check(values == sorted(set(values)) and set(values) <= set(PAGES),
                  'selection outside window or unordered')
            pair.append({p for p in values if p <= end})
        if not any(pair):
            empty.add(row['id'])
        if pair[0] != pair[1]:
            different.add(row['id'])
        count += sum(map(len, pair))
    return empty, different, count


def classify(groups, data):
    lookup = {}
    for label, items in groups.items():
        for item in items:
            pid = item['pid']
            check(pid not in lookup, 'ambiguous assignment')
            lookup[pid] = label
    hits = {k: [] for k in groups}
    for query, records in data.items():
        for hit in records:
            pid = hit['PID']
            check(pid in lookup, 'unmapped record')
            group = lookup[pid]
            if group == 'T':
                wanted = 'supplement' if pid == EXTRA_PID else 'periodicalitem'
                check(query == 'Q30' and hit['fedora.model'] == wanted, 'container')
            else:
                check(hit['fedora.model'] == 'page', 'page expected')
            hits[group].append(pid)
    return {k: (len(v), len(set(v))) for k, v in hits.items()}


def extra_checks(folder, issues, data):
    info = read(folder, 'S', EXTRA_HASHES['S'])
    items = read(folder, 'pages', EXTRA_HASHES['pages'])
    volume = 'uuid:0805989a-8090-471c-8aab-e72089ec5468'
    parents = ['uuid:' + t[1] for t in PARTS]
    check([x['pid'] for x in info['context'][0]] ==
          [ROOT, volume, parents[1], EXTRA_PID] and info['pid'] == EXTRA_PID and
          info['model'] == 'supplement' and info['details']['date'] == '1969',
          'supplement parent')
    check(len(items) == 64 and issues['B'][-1]['pid'] == EXTRA_PID and
          issues['B'][-1]['model'] == 'supplement', 'supplement size and link')
    groups = {'A': issues['A'], 'B': issues['B'][:-1], 'S': items}
    expected = [str(i) for i in range(145, 209)]
    check([x['title'] for x in items] == expected, 'supplement sequence')
    for tag, pages in groups.items():
        check(all(x['model'] == 'page' and x['root_pid'] == ROOT for x in pages)
              and set(expected) <= {x['title'] for x in pages}, 'page group ' + tag)
    groups['T'] = [{'pid': pid} for pid in parents + [EXTRA_PID]]
    counts = classify(groups, data)
    check(counts == {'A': (452, 194), 'B': (400, 183), 'S': (90, 56),
                     'T': (3, 3)}, 'query assignments')
    check(items[2]['pid'] == 'uuid:e9b98c40-697d-11e8-8298-005056820560'
          and items[2]['pid'] in {x['PID'] for x in data['Q47']}, 'supplement 147')
    print('Supplement verified. All 945 hits assigned to 436 distinct IDs.', counts)


def lexical_checks(pages, folder=None):
    rows = table(HERE / 'barschaft.csv', COLUMNS)
    pair = ('109', '109')
    none = ('', '')
    broad = ('95 100 103 106 108 109',) * 2
    rest = ('95 100 103 106 108',) * 2
    context = '(Hinterlassenschaft* OR Nachlass* OR Geld* OR Gulden* OR Vermögen* OR Erbe*)'
    tests = [
        ('"Barschaft"', pair), ('Barschaft*', pair),
        ('(Barsch* AND NOT Barschaft*)', none),
        ('(Testament* AND (Kronland* OR Cronland*))', broad),
        ('(Barsch* AND ' + context + ')', pair),
        ('(Barsch* AND NOT Baresch*)', pair),
        ('((Kronland* OR Cronland*) AND NOT Barschaft*)', rest),
        ('(Barsch* AND NOT (Kronland* OR Cronland*))', none),
    ]
    check(len(rows) == len(tests), 'lexical count')
    for n, (row, (term, expected)) in enumerate(zip(rows, tests), 1):
        check(row['id'] == f'J{n:02}' and row['terms'] == term and
              row['rows'] == '450' and row['url'] == url(term, '450') and
              re.fullmatch('[a-f0-9]{64}', row['sha256']), 'lexical query')
        check((row['A'], row['B']) == expected and
              int(row['total_records']) == sum(len(s.split()) for s in expected),
              'lexical pages')
        if folder is not None:
            response(read(folder, row['id'], row['sha256']), row, pages)
    print('8 supplementary queries, 30 returns including overlaps.',
          'Snapshots checked.' if folder else 'Table only.')


def verify(source=None, supplement=None, lexical=None):
    check(source is not None or supplement is None, 'supplement requires snapshots')
    issues, data = {}, {}
    pages = mapping(table(HERE / 'pages.csv', CIDS))
    parts = table(HERE / 'series.csv', ['series', 'sha256', 'url'])
    check(len(parts) == 2, 'issue count')
    for row, (series, pid, size) in zip(parts, PARTS):
        check(row['series'] == series and re.fullmatch('[a-f0-9]{64}', row['sha256'])
              and row['url'] == HOST + 'item/uuid:' + pid + '/children', 'issue link')
        if source is not None:
            issues[series] = read(source, series, row['sha256'])
            issue(issues[series], series, size, pages)
    rows = table(HERE / 'queries.csv', COLUMNS)
    check([r['id'] for r in rows] == IDS and len({r['terms'] for r in rows}) == len(IDS),
          'query inventory')
    by_term = {}
    for row in rows:
        check(row['url'] == url(row['terms'], int(row['rows'])) and
              re.fullmatch('[0-9a-f]{64}', row['sha256']), 'source ' + row['id'])
        for code in 'AB':
            vals = list(map(int, row[code].split()))
            check(vals == sorted(set(vals)) and all(n in PAGES for n in vals)
                  and row[code] == ' '.join(map(str, vals)), 'page list ' + row['id'])
        count = len((row['A'] + ' ' + row['B']).split())
        check(count <= int(row['total_records']) <= int(row['rows']), 'result count')
        if source is not None:
            raw = read(source, row['id'], row['sha256'])
            response(raw, row, pages)
            data[row['id']] = raw['response']['docs']
        by_term[row['terms']] = (row['A'], row['B'])
    for query, expected in (
        ('(Kronland* OR Cronland*) AND Franchimont*', ('95 100 106 109', '95 100 106')),
        ('(knihovn* OR bibliothec*) AND instrument*', ('98', '98')),
        ('astronom*', ('', '')),
        ('(Ludvík* OR Ludvik*) AND (Zaháň* OR Zaháni)', ('103', '103')),
        ('(inventář* OR soupis*) AND (Zaháň* OR Zaháni)', ('103', '103')),
        ('"svině"', ('101 104', '104')),
        ('"472"', ('104 109', '104 109')),
        ('Barsch*', ('109', '109')),
        ('(Georg* OR Jiř*) AND (Baresch* OR Barsch*)', ('', '')),
    ):
        check(by_term.get(query) == expected, 'reported locator ' + query)
    wide = select_range(rows, 110)
    short = select_range(rows, 108)
    check((len(wide[0]), len(wide[1]), wide[2]) == (17, 10, 187), 'pp. 95-110')
    check((len(short[0]), len(short[1]), short[2]) == (21, 9, 163), 'pp. 95-108')
    check(short[0] == wide[0] | {'Q17', 'Q22', 'Q35', 'Q44'} and
          short[1] == wide[1] - {'Q39'}, 'change of scope')
    lexical_checks(pages, lexical)
    if supplement is not None:
        extra_checks(supplement, issues, data)
    total = sum(int(r['total_records']) for r in rows)
    check(total == 945, 'sum including repeated records')
    print(f'2 issue lists, 32 page identifiers, {len(rows)} queries, '
          '95-108: 21 empty / 9 disagree / 163 hits, 95-110: 17 / 10 / 187')
    if source is not None:
        print(f'54 files verified, {total} result records replayed including overlaps')
    else:
        print('Tables only. Supply --snapshots to replay the metadata.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshots', type=Path, help='A.json, B.json and Q01.json to Q52.json')
    parser.add_argument('--supplement', type=Path, help='optional folder with S.json and pages.json')
    parser.add_argument('--lexical', type=Path, help='optional J01.json to J08.json')
    args = parser.parse_args()
    if args.supplement and not args.snapshots:
        parser.error('--supplement requires --snapshots')
    if args.lexical and not args.snapshots:
        parser.error('--lexical requires --snapshots')
    verify(args.snapshots, args.supplement, args.lexical)

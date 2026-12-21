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


def verify(source=None):
    pages = mapping(table(HERE / 'pages.csv', CIDS))
    parts = table(HERE / 'series.csv', ['series', 'sha256', 'url'])
    check(len(parts) == 2, 'issue count')
    for row, (series, pid, size) in zip(parts, PARTS):
        check(row['series'] == series and re.fullmatch('[a-f0-9]{64}', row['sha256'])
              and row['url'] == HOST + 'item/uuid:' + pid + '/children', 'issue link')
        if source is not None:
            issue(read(source, series, row['sha256']), series, size, pages)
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
            response(read(source, row['id'], row['sha256']), row, pages)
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
    disagreements = sum(r['A'] != r['B'] for r in rows)
    empty = sum(not (r['A'] or r['B']) for r in rows)
    total = sum(int(r['total_records']) for r in rows)
    check(total == 945, 'sum including repeated records')
    print(f'2 issue lists, 32 page identifiers, {len(rows)} queries, '
          f'{empty} empty within the article, {disagreements} disagree')
    if source is not None:
        print(f'54 files verified, {total} result records replayed including overlaps')
    else:
        print('Tables only. Supply --snapshots to replay the metadata.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshots', type=Path, help='A.json, B.json and Q01.json to Q52.json')
    verify(parser.parse_args().snapshots)

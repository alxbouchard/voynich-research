"""Check Prague provenance tables locally. No network access. Python 3.9+."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import quote
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
STT = 'https://aleph.nkp.cz/F/?func=direct&doc_number={}&local_base=STT&format=001'
KALLIOPE = 'https://kalliope-verbund.info/'
KRAMERIUS = 'https://kramerius5.nkp.cz/search/api/v5.0/search?q='
FIELDS = 'PID,title,dc.title,dc.creator,root_title,root_pid,policy,dostupnost,fedora.model,details,datum_str'
ROW = 'id query count identifiers sha256 url'
MAPPING = [
    ('000015335', 'stt20100015335', '49 B 000024', '260', '1683', '4', 'Löw z Erlsfeldu, Jan František', '1684'),
    ('000093689', 'stt20130093689', '18 H 000351', '260', '1683', '0', '', ''),
    ('000177416', 'stt20170177416', 'D VI 000007', '264', '1683', '1', 'Kinští (rod)', ''),
    ('000031116', 'stt20110031116', '49 C 000038', '260', '1680', '0', '', ''),
]
HOUSE = 'uuid:02c42750-a00f-11e3-ad99-001018b5eb5c'
CHAPTER = 'uuid:95229490-db56-11e5-9f76-5ef3fc9bb22f'
HANOVER = 'DE-611-HS-958586'
GOTHA = 'DE-611-HS-3017840'


PRAHA = 'uuid:dc920070-1ddd-11e2-a61d-005056827e52'
P36 = 'uuid:942b2bf028225308ce27c9983ea4873f'
P37 = 'uuid:5455c10f7ecdd4a093b5e35ad2c30207'
R103 = {'uuid:04015b50-3efb-11e6-beb0-001018b5eb5c', 'uuid:c2376980-697d-11e8-8298-005056820560'}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def table(root, name, fields, n):
    with (root / (name + '.csv')).open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames == fields.split(), name + ' header')
        rows = list(reader)
    require(len(rows) == n, name + ' count')
    for row in rows:
        require(None not in row and None not in row.values(), name + ' columns')
        if 'sha256' in row:
            require(re.fullmatch('[0-9a-f]{64}', row['sha256']), name + ' digest')
    return rows


def read(path, digest):
    require(path.is_file() and not path.is_symlink(), path.name + ' regular file')
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, path.name + ' changed')
    return data


def parse_k(data):
    require(b'<!DOCTYPE' not in data.upper() and b'<!ENTITY' not in data.upper(), 'XML declaration')
    tree = ET.fromstring(data)
    require(not tree.findall('.//{*}diagnostic'), 'SRU error')
    out = []
    for x in tree.findall('.//{*}mods'):
        url = x.findtext('./{*}identifier[@type="uri"]', '')
        out.append(dict(identifier=url.split('/')[-1],
                        date_first=x.findtext('./{*}originInfo/{*}dateCreated'),
                        date_end=x.findtext('./{*}originInfo/{*}dateCreated[@point="end"]', ''),
                        shelfmark=x.findtext('./{*}location/{*}shelfLocator'),
                        title=x.findtext('./{*}titleInfo/{*}title'), url=url))
    require(str(len(out)) == tree.findtext('./{*}numberOfRecords'), 'incomplete SRU response')
    return out


def parse_m(data, query, rows='35'):
    full = json.loads(data)
    params = full['responseHeader']['params']
    require(full['responseHeader']['status'] == 0 and params['q'] == query and
            params['fl'] == FIELDS and str(params['rows']) == rows and
            params['wt'] in ('json', ['json', 'json']), 'Kramerius query')
    response = full['response']
    hits = response['docs']
    require(response['start'] == 0 and response['numFound'] == len(hits), 'incomplete Kramerius response')
    for x in hits:
        if rows == '100':
            require(x['dostupnost'] == 'private', 'catalogue restriction')
            if x['PID'] == PRAHA:
                require(x['fedora.model'] == 'monograph' and x['datum_str'] == '2001',
                        'Praha 1648 edition')
            elif x['PID'] in {P36, P37} or x['PID'] in R103:
                page = '36' if x['PID'] == P36 else ('37' if x['PID'] == P37 else '103')
                root = PRAHA if page != '103' else 'uuid:3babfa90-7138-11e2-b1d4-005056827e51'
                require(x['dc.title'] == page and x['root_pid'] == root and x['fedora.model'] == 'page',
                        'family page metadata')
        if x['PID'] in (HOUSE, CHAPTER):
            page = '13' if x['PID'] == HOUSE else '730'
            require(x['dc.title'] == page and x['fedora.model'] == 'page'
                    and x['dostupnost'] == 'private', 'page metadata')
    return [x['PID'] for x in hits]


def check_subset(rows, label, sizes, snapshots, entries):
    all_ids = []
    require(len(rows) == len(sizes), label + ' row count')
    for i, (r, count) in enumerate(zip(rows, sizes), 1):
        key = f'{label}{i:02}'
        require(r['id'] == key and r['query'].strip(), key + ' query ID')
        ids = r['identifiers'].split()
        require(len(ids) == len(set(ids)) == count and str(count) == r['count'], key + ' unique hits')
        if label == 'K':
            link = (KALLIOPE + 'sru?version=1.2&operation=searchRetrieve&query='
                    + quote(r['query'], safe='()*') + '&recordSchema=mods37&startRecord=1&maximumRecords=100')
            require(all(pid in entries for pid in ids), key + ' unlisted hit')
            if snapshots is not None:
                data = read(snapshots / (key + '.xml'), r['sha256'])
                require(parse_k(data) == [entries[pid] for pid in ids], key + ' result metadata')
        else:
            limit = '100' if label == 'F' else '35'
            safe = '()*' if label == 'F' else '*'
            link = (KRAMERIUS + quote(r['query'], safe=safe) + '&fl=' + FIELDS
                    + '&rows=' + limit + '&wt=json')
            require(all(re.fullmatch(r'uuid:(?:[a-f0-9]{32}|[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12})', pid)
                        for pid in ids), key + ' page ID')
            if snapshots is not None:
                data = read(snapshots / (key + '.json'), r['sha256'])
                require(parse_m(data, r['query'], limit) == ids, key + ' result metadata')
        require(link == r['url'], key + ' public URL')
        all_ids.extend(ids)
    return all_ids


def verify(root=HERE, snapshots=None):
    books = table(root, 'livres', 'id sys control_number shelfmark date_tag imprint count_561 '
                  'former_owner_981 mark_year url', 4)
    for i, (entry, facts) in enumerate(zip(books, MAPPING), 1):
        require(list(entry.values()) == [f'L{i}', *facts, STT.format(facts[0])], 'STT mapping')
    docs = table(root, 'pieces', 'id source locator format bytes sha256 url', 16)
    require(len({r['sha256'] for r in docs}) == len({r['url'] for r in docs}) == 16, 'source duplicates')
    for i, doc in enumerate(docs, 1):
        require(doc['id'] == f'P{i:02}' and doc['source'] and doc['locator'] and int(doc['bytes']) > 0
                and doc['format'] == ('JPEG' if 8 <= i <= 12 else 'PDF') and doc['url'].startswith('https://'),
                'source metadata')
    notices = table(root, 'notices', 'identifier date_first date_end shelfmark title url', 24)
    entries = {r['identifier']: r for r in notices}
    require(len(entries) == 24 and all(x['url'] == KALLIOPE + p for p, x in entries.items()), 'notice IDs')
    k = table(root, 'kalliope', ROW, 12)
    m = table(root, 'maisons', ROW, 9)
    kids = check_subset(k, 'K', [0, 3, 0, 5, 5, 0, 1, 0, 0, 11, 0, 1], snapshots, entries)
    mids = check_subset(m, 'M', [25, 1, 1, 1, 0, 0, 0, 2, 1], snapshots, entries)
    require(set(kids) == set(entries) and kids.count(HANOVER) == 3, 'Kalliope coverage')
    require(k[-1]['identifiers'] == GOTHA and entries[GOTHA]['date_first'] == '1743-03-14'
            and all(term in entries[GOTHA]['title'] for term in ('Friedrich Otto', 'Ernst Salomon')),
            'homonyms')
    h = entries[HANOVER]
    require((h['date_first'], h['date_end'], h['shelfmark']) == ('1680-05-22', '1697-05', 'LBr. 189'),
            'date range')
    require({entries[i]['date_first'] for i in k[3]['identifiers'].split()}
            == {'1683-03-07', '1683-10-25', '1683-12-06'}, 'dates in 1683')
    require(len(set(mids)) == 28 and all(r['identifiers'] == HOUSE for r in m[1:4]) and
            m[8]['identifiers'] == CHAPTER and CHAPTER in m[7]['identifiers'].split(), 'page controls')
    family = table(root, 'michle', ROW, 13)
    fids = check_subset(family, 'F', [1, 0, 3, 2, 2, 0, 3, 6, 1, 1, 0, 0, 1], snapshots, entries)
    sets = [set(r['identifiers'].split()) for r in family]
    require(len(set(fids)) == 12 and sets[0] == {PRAHA} and sets[3] == sets[4] == R103
            and R103 < sets[2] and sets[6] == R103 | {P37}, 'family controls')
    require(P36 in sets[7] and P36 in m[0]['identifiers'].split()
            and P37 not in sets[7] and sets[8] == sets[9] == {P37}
            and not sets[12].intersection({P36, P37}), 'house and mill')
    print('STT 4 entries, 16 source descriptors, Kalliope 26 hits / 24 IDs, '
          'Kramerius M 31 hits / 28 IDs, F 20 hits / 12 IDs')
    print('34 responses replayed' if snapshots is not None else 'Metadata tables only')


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--snapshots', type=Path, help='K01.xml to K12.xml plus M01.json to M09.json and F01.json to F13.json')
    verify(snapshots=args.parse_args().snapshots)

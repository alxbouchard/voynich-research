"""Post-selection readings. Coordinates serve as locators, not new glyph labels."""
from pathlib import Path
import csv
import os
import hashlib
import re
import sys
from table136 import OUT, HOME, iv, text

places = {
    'f41r.10': ('qekchdy','qekchdy','4CFS89','4CDT8G','4ch189'),
    'f76v.17': ('qekchdy','qekchdy','4CFS89','4CDT8G','4ch189'),
    'f107v.18': ('qekchdy','qekchdy',None,'4CDT8G','4ch179')
}


def read():
    external = Path(os.environ['PLACE_91'])
    with (HOME.parent/'2026-12-14-alphabet-de-ligne/SOURCES.csv').open() as f:
        pins = {row['path']:row for row in csv.DictReader(f)}
    rows = []
    for k, prefix in enumerate(('IT2a', 'ZL3b', 'CD2a', 'FG2a', 'GC2a')):
        name = prefix+'-n.txt'
        if k < 2:
            doc = text(prefix[:2])
        else:
            data = (external / name).read_bytes()
            assert hashlib.sha256(data).hexdigest() == pins[name]['sha256']
            doc = data.decode('latin1').splitlines()
        for loc, wanted in places.items():
            hits = [(n, q) for n, q in enumerate(doc, 1) if q.startswith('<'+loc+',')]
            if wanted[k] is None:
                assert not hits
                rows.append(dict(file=name, loc=loc, line='', field='', group='', previous='', following=''))
                continue
            [(n, line)] = hits
            words = re.split(r'\.|<->|<~>', line.split('>',1)[1].strip())
            assert words.count(wanted[k]) == 1
            i = words.index(wanted[k])
            rows.append(dict(file=name, loc=loc, line=n, field=i+1, group=words[i],
                             previous=words[i-1], following=words[i+1]))
    iv.write_csv(OUT/'temoins.csv', rows)


def check(path):
    with (HOME/'photos.csv').open() as f:
        for item in csv.DictReader(f):
            data = (path/f"{item['oid']}-{item['region']}-full.jpg").read_bytes()
            assert hashlib.sha256(data).hexdigest() == item['sha256']
            print('ok', item['loc'])


if __name__ == '__main__':
    if len(sys.argv)==2:
        check(Path(sys.argv[1]))
    else:
        read()

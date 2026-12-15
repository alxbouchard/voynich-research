"""Sample via collection metadata. Write keyed manifests for the vision review."""
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from collections import defaultdict

BASE = Path(__file__).resolve().parent
CAT = BASE.parent/'2026-12-14-manuscrits-apparentes'/'catalogues'
OUT = BASE/'resultats'
EXCLUDE = {611,176,618,525,999,15,57,564}
ARMS = ('jade','lin','sable','ble')


def get(path):
    with path.open(encoding='utf8',newline='') as fp:
        return list(csv.DictReader(fp))


def write(path, rows):
    rows=list(rows)
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',encoding='utf8',newline='') as fp:
        d=csv.DictWriter(fp,list(rows[0]),lineterminator='\n')
        d.writeheader()
        d.writerows(rows)


def digest(s):
    return hashlib.sha256(s.encode('ascii')).hexdigest()


def check(f, expected):
    assert hashlib.sha256(f.read_bytes()).hexdigest()==expected, f


def collect(src):
    from lxml.html import parse
    book={r['file']:r['sha256'] for r in get(CAT/'documents.csv')}
    meta={r['item']:r for r in get(CAT/'external.csv')}
    images={r['item']:r for r in get(CAT/'hash-external.csv')}
    loci=defaultdict(list)
    for k in ('jac','nap','m652'):
        check(src/k,book[k])
        for i,card in enumerate(parse(str(src/k)).xpath('//article')):
            item=f'{k}-{i:04d}'
            if item not in images or meta[item]['status']!='available':
                continue
            info=images[item]
            if min(int(info[q]) for q in ('width','height'))<130:
                continue
            text=' '.join(card.text_content().split())
            num=int(re.search(r'Set (\d+)',text)[1])
            if num in EXCLUDE:
                continue
            assert int(meta[item]['match'])==num and int(meta[item]['catalogue'])==i
            family=re.search(r' Family(.*?) Common Name',text)[1].strip()
            v='A' if re.search('Apiaceae|Umbelliferae',family) else '-' if not family or '?' in family else 'C'
            loci[num].append((k,item,v))
    sample={}
    for num,rows in loci.items():
        if len(rows)<2 or rows[0][0]!='jac' or rows[0][2]=='-':
            continue
        assert len({r[0] for r in rows})==len(rows)
        tags={q[2] for q in rows}-{'-'}
        if len(tags)!=1:
            continue
        sample[num]=dict(subject=num,family=rows[0][2],main=rows[0][1],second=rows[1][1])
    a=sorted(n for n,v in sample.items() if v['family']=='A')
    b=sorted((n for n,v in sample.items() if v['family']=='C'),key=lambda s:digest(f'control138/{s}'))
    assert len(a)==29 and len(b)>=67
    ids=sorted(a+b[:67])
    keep=[sample[x] for x in ids]
    write(OUT/'sujets.csv',keep)
    info=[]
    for r in keep:
        for side in ('main','second'):
            z=r[side]
            check(src/'sources'/(z+'.jpg'),images[z]['sha256'])
            m=meta[z]
            info.append(dict(subject=r['subject'],part=side,**images[z],label=m['label'],
                             position=m['part'],url=m['url']))
    write(OUT/'sources.csv',info)
    return keep


def order(keep,arm):
    assert arm in ARMS
    batch=['main'] if arm in ARMS[:2] else ['main','second']
    inventory=[r[q] for r in keep for q in batch]
    assert len(set(inventory))==len(inventory)
    return sorted(inventory,key=lambda s:digest(f'cards138/{arm}/{s}'))


def make(src,place):
    keep=collect(src)
    for arm in ARMS:
        (place/arm).mkdir(exist_ok=True,parents=True)
        with (place/(arm+'.txt')).open('w') as handle:
            for z in order(keep,arm):
                print(src/'sources'/(z+'.jpg'),file=handle)


if __name__=='__main__':
    make(Path(os.environ['HIST']),Path(os.environ['ARB']))

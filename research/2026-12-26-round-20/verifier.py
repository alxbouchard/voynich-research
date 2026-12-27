"""Verify the R20 dossier and optional locally prepared cards. Never fetch."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from audit_textes import audit
from evaluer import compute, require, jsonfile, HERE


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checksums(folder, manifest):
    seen=set()
    for line in (HERE/manifest).read_text(encoding='utf-8').splitlines():
        code,name=line.split('  ',1)
        require(bool(re.fullmatch(r'[\w.-]+',name)) and name not in ('.','..')
                and name not in seen, 'unexpected member '+name)
        path=folder/name
        require(not path.is_symlink() and path.is_file() and digest(path)==code,
                'file differs or missing '+name)
        seen.add(name)
    return seen


def rows(name):
    with (HERE/name).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--cartes',type=Path,help='optional directory of numbered PNGs')
    args=cli.parse_args()
    members=checksums(HERE,'SHA256SUMS')
    require(members=={p.name for p in HERE.iterdir() if p.is_file()
                      and p.name!='SHA256SUMS' and not p.name.startswith('.')},
            'check all dossier members')
    urls=rows('sources.csv')+rows('complements.csv')
    require(len(urls)==160==len({r['fichier'] for r in urls}), 'source count')
    for ref in urls:
        u=urlsplit(ref['url'])
        require(u.scheme=='https' and u.hostname and not (u.username or u.password)
                and re.fullmatch(r'[a-f0-9]{64}',ref['sha256'])
                and int(ref['octets'])>0, 'invalid source reference')
    require(sum(r.get('role')=='carte' for r in urls)==11,'inputs')
    for name,data in compute().items():
        require((HERE/name).read_bytes()==data.encode('utf-8'),name)
    draw=jsonfile('tirage.json')
    diag=audit(draw)
    require(list(csv.reader(io.StringIO((HERE/'audit_textes.csv').read_text(encoding='utf-8'))))[1:]
            == [list(map(str,line)) for line in diag],'post hoc text audit')
    # Separate, non-fractional cross-check on the fixed material. No fitting.
    ds=rows('decisions.csv')
    present={k for k,v in draw.items() if any(o['source']==v['site'] for o in v['choix'].values())}
    require(present=={'L03','L04','L06','L07','L10'},'presence')
    for name,hits in [('azur',{'L03','L06','L07'}),('ocre',{'L06','L07'})]:
        good=set()
        false=set()
        for r in ds:
            k=r['lot']
            if r[name]!='X':
                src=draw[k]['choix'][r[name]]['source']
                (good if src==draw[k]['site'] else false).add(k)
        require(good==hits and false=={'L08'},'identity match '+name)
    print(f'OK: {len(members)} dossier members, 160 reference records, draw, 20 decisions, scores and wording audit.')
    if args.cartes:
        verified=checksums(args.cartes,'images.sha256')
        require(verified=={f'{i:02}.png' for i in range(1,11)},'card set')
        print('OK: ten local masked PNGs match the pre-draw hashes.')
    else:
        print('PNG verification not requested. Source documents and model readings were not regenerated.')


if __name__=='__main__':
    main()

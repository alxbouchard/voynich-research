"""Opt-in retrieval of checksum-pinned plain texts. No program is downloaded or run."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import re
import time
import urllib.request
import urllib.error

HERE=Path(__file__).resolve().parent
PIN='e2f798a549f4302d6d6921ae3f2c2b01f6c95d082bcab01a5c4adaea73c9c09d'


class LocalOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path,help='New or existing local directory outside checkout')
    p.add_argument('--fetch',action='store_true',help='Allow HTTPS requests. Default is a local inventory.')
    p.add_argument('--set',choices=['validation','retained','all'],default='validation')
    a=p.parse_args()
    data=(HERE/'sources.csv').read_bytes()
    if hashlib.sha256(data).hexdigest()!=PIN:
        raise ValueError('Roster mismatch')
    opener=urllib.request.build_opener(LocalOnly())
    if a.fetch:
        a.dest.mkdir(exist_ok=True,parents=True)
    ok=total=0
    for r in csv.DictReader(io.StringIO(data.decode())):
        if a.set!='all' and r['decision']!='eligible':
            continue
        if a.set=='validation' and r['partition']!='validation':
            continue
        i=r['source_id']
        if not re.fullmatch(r'[1-9][0-9]{1,6}',i):
            raise ValueError('Bad ID')
        url=f'https://gutenberg.pglaf.org/cache/epub/{i}/pg{i}.txt'
        if url!=r['mirror']:
            raise ValueError('Mirror mismatch')
        f=a.dest/(i+'.txt')
        total+=1
        if f.is_symlink():
            raise ValueError('Refusing a link')
        if f.is_file():
            raw=f.read_bytes()
        elif a.fetch:
            try:
                with opener.open(url,timeout=40) as resp:
                    raw=resp.read(int(r['nbytes'])+1)
            except (OSError,urllib.error.URLError) as ex:
                print(i,'unavailable',type(ex).__name__)
                continue
            finally:
                time.sleep(2.1)
        else:
            print(i,'missing',url)
            continue
        if len(raw)!=int(r['nbytes']) or hashlib.sha256(raw).hexdigest()!=r['sha256']:
            print(i,'version mismatch, no write')
            continue
        if not f.exists() and a.fetch:
            with f.open('xb') as out:
                out.write(raw)
        ok+=1
    print(ok,'of',total,'exact texts')
    if ok!=total:
        raise SystemExit(1)


if __name__=='__main__':
    main()

"""Optional acquisition of the 64 specified editions. Never execute downloaded material."""
from argparse import ArgumentParser
from pathlib import Path
import time
from urllib.request import build_opener, HTTPRedirectHandler, Request
from inventory import HERE, registry, read_source, require, sha


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError('Unexpected redirect. Check the current edition manually.')


def fetch(folder):
    folder = folder.resolve()
    require(folder != HERE and HERE not in folder.parents, 'use a directory outside the study')
    rows = registry()
    folder.mkdir(parents=True,exist_ok=True)
    opener = build_opener(NoRedirect())
    for row in rows:
        n = row['id']
        target = folder/(n+'.txt')
        if target.exists() or target.is_symlink():
            read_source(folder,row)
            print(n,'verified local copy',flush=True)
            continue
        size = int(row['bytes'])
        require(1000 < size <= 15000000, 'unexpected file size')
        req = Request(row['mirror'], headers={'User-Agent':'Voynich-R14-replication/1.0'})
        with opener.open(req,timeout=60) as response:
            require(response.status == 200 and response.geturl() == row['mirror'], 'edition endpoint')
            data = response.read(size+1)
        require(len(data) == size and sha(data) == row['sha256'], 'different edition '+n)
        data.decode('utf-8-sig')
        with target.open('xb') as fd:
            fd.write(data)
        print(n,'downloaded verified text',flush=True)
        time.sleep(2)


if __name__ == '__main__':
    p = ArgumentParser()
    p.add_argument('--download',required=True,action='store_true',help='Allow access to the PGLAF mirror')
    p.add_argument('folder',type=Path)
    fetch(p.parse_args().folder)

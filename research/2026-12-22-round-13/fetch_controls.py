"""Optional explicit download of 13 pinned publications. No HTML interpretation."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import ssl
from urllib.request import build_opener,HTTPRedirectHandler,HTTPSHandler,Request

ROOT=Path(__file__).resolve().parent
ALLOWED={45676,17198,17531,17672,17979,19123,21843,23579,24670,38382,59035,47339,76618}

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        return None

def main(folder):
    if folder.resolve().is_relative_to(ROOT):raise ValueError('choose a folder outside the study')
    meta=json.loads((ROOT/'controls/archives.json').read_text())
    if {int(k) for k in meta}!=ALLOWED:raise ValueError('unexpected identifier')
    folder.mkdir(parents=True,exist_ok=True)
    request=build_opener(NoRedirect(),HTTPSHandler(context=ssl.create_default_context()))
    for n in sorted(ALLOWED):
        dest=folder/(str(n)+'.zip')
        url=f'https://www.gutenberg.org/cache/epub/{n}/pg{n}-h.zip'
        ref=meta[str(n)]
        if url!=ref['archive'] or not 0<ref['bytes']<30000000:raise ValueError(n)
        if dest.is_symlink():raise ValueError('unexpected symbolic link')
        exists=dest.exists()
        if exists:
            if not dest.is_file() or dest.stat().st_size!=ref['bytes']:raise ValueError(n)
            content=dest.read_bytes()
        else:
            with request.open(Request(url,headers={'User-Agent':'Round13-Botanical-Control-Check/1.0'}),
                              timeout=60) as response:
                content=response.read(ref['bytes']+1)
        if len(content)!=ref['bytes'] or sha256(content).hexdigest()!=ref['sha256']:
            raise ValueError(f'{n}: edition differs, stop and record the change')
        if not exists:
            with dest.open('xb') as f:f.write(content)
        print(n,'verified' if exists else 'downloaded and verified')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--download',required=True,type=Path,help='explicit download directory')
    main(p.parse_args().download)

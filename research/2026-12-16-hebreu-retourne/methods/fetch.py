"""S162. Explicit, hash-checked acquisition. No access to credentials or local session.
Without --fetch this only checks local files. Never overwrite a different edition.
"""
import argparse, csv, hashlib, json, os, re, shutil, tempfile, urllib.parse, urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
REPO=Path(os.environ.get('N1_REPO',ROOT.parents[1]))
INPUTS=ROOT/'inputs'
WITNESSES={
    'vienna.zip':('https://codeload.github.com/HTR-School-Vienna/2025-hebrew/zip/05848594fd0659a02c9d69d07944edc8863679be',
                  'b626fd573ca456bb94b0f951563b249e7a84b6f352610c3fcb690281f9545f9f'),
    'cremma.zip':('https://codeload.github.com/HTR-United/CREMMA-Medieval-LAT/zip/292525969ad98380b398e6606a9c2a36d51913ae',
                  '4ddc8c18449af77b589388f31081f2d770b00ec2cb7d14dec3132c1a4f7879c5'),
    'oshb.zip':('https://codeload.github.com/openscriptures/morphhb/zip/db6c5c9b46b8f39346f10915ddb1a70dcd429901',
                '607f76d5def08654c2ef59ac1d318794cec7fcf6c9f3c6c445adfc9d35467c8a'),
    'genesis.pdf':('https://upload.wikimedia.org/wikipedia/commons/d/d4/Leningrad-codex-01-genesis.pdf',
                   '095f9eaf77f2dc71f3ff771033e6355e02b972af08501f850ad1a66043ddc005'),
}
def check_url(url):
    p=urllib.parse.urlsplit(url)
    allowed={'storage.googleapis.com':'/sefaria-export/json/','collections.library.yale.edu':'/iiif/2/',
             'codeload.github.com':'/','upload.wikimedia.org':'/wikipedia/commons/'}
    if p.scheme!='https' or p.netloc not in allowed or not p.path.startswith(allowed[p.netloc]) or p.query or p.fragment:
        raise ValueError('Source URL not allowed')
class PublicOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        check_url(newurl)
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def resources(group):
    if group=='texts':
        for file in ('sefaria.json','additional.json'):
            for row in json.loads((INPUTS/file).read_bytes()):
                if not re.fullmatch('(se|ex)[0-9]+',row['id']):raise ValueError('Edition ID')
                yield INPUTS/(row['id']+'.json'),row['url'],row['sha256']
    elif group=='controls':
        for name,(url,h) in WITNESSES.items():
            out=Path(os.environ.get('N1_OSHB',INPUTS/name)) if name=='oshb.zip' else INPUTS/name
            yield out,url,h
    else:
        dest=Path(os.environ['N1_YALE'])
        with (REPO/'sources/yale.csv').open(encoding='utf8',newline='') as f:
            for row in csv.DictReader(f):
                if not row['oid'].isdigit():raise ValueError('Yale ID')
                named=dest/Path(row['member']).name
                out=dest/(row['oid']+'.jpg')
                if named.is_file() and not out.is_file():out=named
                yield out,row['jpeg'],row['sha256']
def digest(f):
    with f.open('rb') as fobj:return hashlib.file_digest(fobj,'sha256').hexdigest()
def retrieve(name,url,expected,fetch):
    check_url(url)
    if not re.fullmatch('[a-f0-9]{64}',expected):raise ValueError('Malformed SHA-256')
    if name.exists():
        if digest(name)!=expected:raise ValueError(f'{name.name} checksum mismatch. Kept unchanged.')
        return
    if not fetch:raise FileNotFoundError(name.name)
    name.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=name.parent) as tmp:
        f=Path(tmp)/'download'
        req=urllib.request.Request(url,headers={'User-Agent':'Voynich-S162-source-check/1.0'})
        with urllib.request.build_opener(PublicOnly()).open(req,timeout=120) as response,f.open('xb') as output:
            shutil.copyfileobj(response,output)
        if digest(f)!=expected:raise ValueError(f'{name.name} download did not match. Not installed.')
        os.link(f,name)  # exclusive, even if another process wrote the same name
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('group',choices=('texts','controls','yale'))
    p.add_argument('--fetch',action='store_true',help='download missing public files over HTTPS')
    args=p.parse_args()
    n=0
    for name,url,h in resources(args.group):
        retrieve(name,url,h,args.fetch);n+=1
    print(args.group,n,'checksums verified')

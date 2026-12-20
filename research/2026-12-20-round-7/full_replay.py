"""Regenerate all analytic tables from passive inputs. Network is opt-in."""
import sys,json,csv,gzip,math,hashlib,re,subprocess,shutil,argparse
from pathlib import Path
import urllib.request as net
if not __debug__:raise ValueError('Assertions required.')
R=Path(__file__).resolve().parent
def digest(b):return hashlib.sha256(b).hexdigest()
class StopRedirect(net.HTTPRedirectHandler):
    def redirect_request(self,*a,**k):raise ValueError('Unexpected redirection')
P=('https://raw.githubusercontent.com/alxbouchard/voynich-research/816e49d80f5451d258511b551060feb070ea9d41/',
   'https://raw.githubusercontent.com/danielgaskell/voynich/d076a7d081f35098fa405928239595afd2e75927/')
def load_data(opts,d):
    src=(R/'sources.json').read_bytes()
    assert digest(src)=='e6fba49ccf5b090828672a0441c411803c080095fb1a1d7daad4b810db764780'
    for n,(url,h)in json.loads(src).items():
        assert url.startswith(P) and Path(n).name==n and '..'not in n
        if opts.download:
            with net.build_opener(StopRedirect()).open(url,timeout=90)as r:
                assert r.geturl()==url
                b=r.read(19000001)
        else:b=(opts.inputs/n).read_bytes()
        if digest(b)!=h:raise ValueError('Wrong input '+n)
        with (d/n).open('xb')as f:f.write(b)
    for n in ['common-loci.csv','per-seed.csv','topics.json','entries.json','receipt.json','themes.json','hypotheses.json']:
        shutil.copyfile(R/'data'/n,d/n)
def equal(a,b):
    if a==b:return True
    if isinstance(a,list):return isinstance(b,list)and len(a)==len(b)and all(equal(x,y)for x,y in zip(a,b))
    if isinstance(a,dict):return isinstance(b,dict)and a.keys()==b.keys()and all(equal(a[k],b[k])for k in a)
    try:return math.isclose(float(a),float(b),abs_tol=1e-9,rel_tol=1e-9)
    except (TypeError,ValueError):return False
def same(expected,computed):
    if expected.read_bytes()==computed.read_bytes():return
    if expected.suffix=='.gz':
        assert gzip.decompress(expected.read_bytes())==gzip.decompress(computed.read_bytes())
    elif expected.suffix=='.csv':
        with expected.open(encoding='utf8',newline='') as f,computed.open(encoding='utf8',newline='')as g:
            assert equal(list(csv.reader(f)),list(csv.reader(g))),expected.name
    elif expected.suffix=='.json':
        assert equal(json.loads(expected.read_bytes()),json.loads(computed.read_bytes())),expected.name
    else:raise ValueError(expected.name)
def replay(opt):
    if Path.cwd().resolve()!=R:raise ValueError('Run from the archive directory.')
    def run(script,*files):subprocess.run([sys.executable,'-I','-B',str(R/script),*[str(a)for a in files]],check=True,cwd=R)
    run('verify_offline.py')
    w=opt.destination.resolve()
    w.mkdir(parents=False,exist_ok=False)
    d=w/'data';d.mkdir()
    load_data(opt,d)
    res=w/'results'
    run('compare.py',d,res/'A')
    run('two_constraints.py',d,res/'B')
    run('cross_check.py',d,res)
    run('ledger.py',d,res/'D')
    allfiles=lambda p:{q.relative_to(p)for q in p.rglob('*')if q.is_file()}
    assert allfiles(R/'results')==allfiles(res)
    for rel in sorted(allfiles(res)):same(R/'results'/rel,res/rel)
    print('All',len(allfiles(res)),'tables and decision records match the delivered results.')
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('destination',type=Path,help='A new, non-existent directory for the run')
    g=cli.add_mutually_exclusive_group(required=True)
    g.add_argument('--inputs',type=Path,help='Local folder containing the 14 inputs with the names in sources.json')
    g.add_argument('--download',action='store_true',help='Read only the pinned data files from raw.githubusercontent.com')
    replay(cli.parse_args())

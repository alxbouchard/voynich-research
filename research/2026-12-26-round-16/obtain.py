"""Optional fetch of public IIIF JPEGs. Uses three allowlisted paths only."""
import concurrent.futures, csv, hashlib, sys, time, subprocess, re
from pathlib import Path
from inputs import OUT,rows,sha
def fetch(r):
    item,url=r['item'],r['url']
    if not re.fullmatch(r'(f\d+[rv](?:\+f\d+[rv])?(?:-part(?:-2)?)?|(?:apul|bl)-\d{4})',item): raise ValueError(item)
    if not re.fullmatch(r'https://(collections.library.yale.edu/iiif/2/\d+/full/full|iiif.bodleian.ox.ac.uk/iiif/image/[a-f0-9-]+/full/512,|bl.digirati.io/images/ark:/81055/vdc_[a-f0-9.x]+/full/769,1024)/0/default.jpg',url) or url.split('/')[2] not in ('collections.library.yale.edu','iiif.bodleian.ox.ac.uk','bl.digirati.io'): raise ValueError(url)
    fn=folder/(item+'.jpg')
    if fn.is_file(): return 'exists' if sha(fn)==r['sha256'] else 'different'
    for i in range(3):
        p=subprocess.run(['curl','-q','--proto','=https','--connect-timeout','10','--max-time','60','--max-filesize','16000000','--retry','1','-fsS',url],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        if p.returncode==0:
            if hashlib.sha256(p.stdout).hexdigest()!=r['sha256']:return 'digest_mismatch'
            with fn.open('xb') as f: f.write(p.stdout)
            return 'ok'
        if p.returncode==6:return 'dns'
        time.sleep(1+i)
    return 'unavailable_'+str(p.returncode)
if __name__=='__main__':
    folder=Path(sys.argv[1]); folder.mkdir(parents=True,exist_ok=True)
    items=rows(OUT/'images.csv')
    for extra in ['additional.csv','zodiac.csv','astronomy.csv']:
        if (OUT/extra).is_file():items+=rows(OUT/extra)
    if len(sys.argv)>2: items=[r for r in items if r['item'] in sys.argv[2:]]
    items.sort(key=lambda r:r['source']=='Yale')
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for r,s in zip(items,pool.map(fetch,items)):
            print(r['item'],s,flush=True)

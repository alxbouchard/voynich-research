"""Write a frozen study roster without using any of the word records."""
from pathlib import Path
import gzip,csv,json
HERE=Path(__file__).resolve().parent
REF=HERE.parent/'2026-12-12-unites-de-lecture/references/allen-2026-11-22'
MISSING='1006277 1006187 1006195 1006197 1006198 1006199 1006200 1006201 1006203 1006204 1006205 1006206'.split()
def inventory():
    pages,_=json.load(gzip.open(REF/'register.json.gz'))
    for name,j in sorted(pages.items(),key=lambda q:q[1]['url']):
        oid=j['url'].split('/')[5]
        s='transfer'
        if oid in MISSING:
            s='not-cached'
        elif j['width']*10>=j['height']*9:
            s='wide'
        elif name in ('f38r','f38v'):
            s='pilot' if name=='f38v' else 'pilot-back'
        yield dict(oid=oid,page=name,subset=s,**j)
if __name__=='__main__':
    rows=list(inventory())
    with (HERE/'inventory.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

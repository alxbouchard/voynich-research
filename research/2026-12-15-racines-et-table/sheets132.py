"""Create two blinded orders using Yale images and automatic word boxes."""
import csv,json,os,hashlib,gzip
from pathlib import Path
H=Path(__file__).resolve().parent
LG=Path(os.environ["LG"])
PAN=Path(os.environ["PAN"])
REF=H.parent/'2026-12-12-unites-de-lecture/references/allen-2026-11-22'
def main():
    _,reg=json.load(gzip.open(REF/'register.json.gz'))
    pages={r['page']:r for r in csv.DictReader((H.parent/'2026-12-15-encre-seule/inventory.csv').open())}
    ann=[p for f in sorted((LG/'analysis').glob('annotations_*.json')) for p in json.load(f.open())]
    yale=json.load((LG/'data/folio_image_map.json').open())
    assert len(set(ann))==len(ann)==120
    for p in ann:
        q=pages[p]
        assert q['oid']==yale[p]
        src=Path(os.environ['YALE'])/(q['oid']+'.jpg')
        assert hashlib.sha256(src.read_bytes()).hexdigest()==q['sha256']
        with (PAN/(p+'.txt')).open('w') as out:
            print(src,file=out)
            for v in reg.values():
                if v['image']==p:
                    print(*v['ink'],file=out)
    for version in 'ij':
        order=sorted(ann,key=lambda s:hashlib.sha256(('roots132'+version+s).encode()).digest())
        (PAN/version).mkdir(exist_ok=True)
        with (PAN/(version+'.txt')).open('w') as out:
            for p in order: print(PAN/(p+'.txt'),file=out)
if __name__=='__main__': main()

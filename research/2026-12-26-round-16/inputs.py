"""Offline source selection. Only public, content-addressed catalog entries."""
import csv, gzip, json, hashlib, re, sys
from pathlib import Path
from collections import defaultdict, Counter
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / 'voynich_20261028' / 'data'
MAP = ROOT/'research'/'2026-12-12-unites-de-lecture'/'references'/'allen-2026-11-22'/'register.json.gz'
CAT = ROOT/'research'/'2026-12-14-manuscrits-apparentes'/'catalogues'
BOOKS = ROOT/'research'/'2026-12-14-autour-des-tiges'/'resultats'/'01-latin'
OUT = HERE/'results'
def rows(p):
    with Path(p).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def table(p,values):
    if not values: raise ValueError(p)
    with Path(p).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(values[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(values)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def reg():
    with gzip.open(MAP) as f: return json.load(f)
def read_ed(code):
    pages={}; lines={}
    for s in (DATA/(code+'-n.txt')).read_text('utf8').splitlines():
        m=re.match(r'^<(f\d+[rv]\d*)>\s+<!\s+(.*)>',s)
        if m:
            pages[m[1]]=dict(re.findall(r'\$(\w)=(\w)',m[2]));continue
        m=re.match(r'^<((f\d+[rv]\d*)\.\d+),.P0>\s*(.*)',s)
        if not m: continue
        ident,p,raw=m.groups()
        # Only unambiguous group boundaries. Do not infer a missing gap or direction.
        a=re.sub(r'\[[^\]]+:.*?\]',lambda x:x[0][1:-1].split(':')[0],raw)
        a=re.sub(r'<(?!->).*?>','',a)
        pieces=a.replace(',','').strip('.').split('<->')
        segments=[s.strip('.').split('.') for s in pieces]
        wall=[s for seg in segments for s in seg]
        lines[ident]=dict(page=p,loc=ident,open='<%>' in raw,end='<$>' in raw,
              n=len(wall),cut=len(segments[0]) if len(segments)==2 else None,segments=len(segments),
              words=[re.sub(r'[^a-z]','',s) for s in wall])
    return pages,lines
def sources():
    imgs,words=reg(); pages,z=read_ed('ZL3b');rows_out=[]
    # Single-panel, non-foldout botanical faces with a stem gap or paragraph start.
    ims=sorted({w['image'] for k,w in words.items() if pages.get(k.split('.')[0],{}).get('I')=='H' and k.split('.')[0]==w['image'] and re.fullmatch(r'f\d+[rv]',w['image'])})
    for p in ims:
        w=imgs[p]
        rows_out.append(dict(source='Yale',item=p,folio=p,sha256=w['sha256'],width=w['width'],height=w['height'],url=w['url']))
    ext={r['item']:r for r in rows(CAT/'external.csv')}
    dims={r['item']:r for r in rows(CAT/'hash-external.csv')}
    for book,prefix in [('oxford','apul'),('londres','bl')]:
        ls=rows(BOOKS/(book+'-pairs.csv'))
        chosen={int(r['scan']) for r in ls if r['match']=='complete' and r['a_kind']=='I' and r['b_kind']=='I'}
        for i in sorted(chosen):
            k=prefix+'-%04d'%i
            w=ext[k]; dim=dims[k]
            assert w['url'] in [r['url'] for r in ls if int(r['scan'])==i]
            rows_out.append(dict(source=book,item=k,folio=w['label'],sha256=dim['sha256'],width=dim['width'],height=dim['height'],url=w['url']))
    return rows_out
if __name__=='__main__':
    ll=sources()
    print(Counter(l['source'] for l in ll))
    table(OUT/'images.csv',ll)
    for p in [MAP,DATA/'IT2a-n.txt',DATA/'ZL3b-n.txt',CAT/'external.csv',CAT/'hash-external.csv',BOOKS/'oxford-pairs.csv',BOOKS/'londres-pairs.csv']:
        print(sha(p),p.relative_to(ROOT))

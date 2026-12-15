"""Make source-based inspection strips, audit source bytes and keep image handles."""
from pathlib import Path
from PIL import Image
import csv, hashlib, io, os, sys, math
if not __debug__:raise RuntimeError('Assertions required')
HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'2026-12-15-encre-seule/inventory.csv'
OUT=HERE/'resultats'
OUT.mkdir(exist_ok=True)
P=Path(os.environ.get('PANELS','.'))
P.mkdir(exist_ok=True,parents=True)
Y=Path(os.environ.get('YALE','.'))
B=Path(os.environ.get('ADDITIONS','.'))
def digest(b):return hashlib.sha256(b).hexdigest()
def key(s):return digest(s.encode('utf8'))
def read(p):
    with Path(p).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def save(n,rows):
    rows=list(rows)
    with (OUT/(n+'.csv')).open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
def named(i):
    return f'https://api.digitale-sammlungen.de/iiif/image/v2/bsb00110714_{i:05d}/full/920,/0/default.jpg'
def munich(i):
    b=(B/f'cgm-{i}.jpg').read_bytes()
    im=Image.open(io.BytesIO(b)).convert('RGB')
    assert im.width==920
    return im,dict(scan=i,url=named(i),sha256=digest(b),width=im.width,height=im.height)
def down():
    rows=[]
    for i in range(124,176,2):
        im,tab=munich(i)
        top=im.height*3//4
        im.crop((0,top,im.width,im.height)).save(P/f'm{i}.png')
        rows.append(dict(**tab,top=top))
    save('munich_versos',rows)
def choices(q):
    others=sorted([i for i in range(124,176,2) if i!=q],key=lambda i:key(f'alt{q}_{i}'))[:7]
    return sorted([v+1 for v in [q]+others],key=lambda i:key(f'slot{q}_{i}'))
def contest():
    heads=[]
    for a in read(HERE/'munich.csv'):
        if a['probe']!='1':continue
        ix=int(a['scan'])
        for tag,i in zip('ABCDEFGH',choices(ix),strict=True):
            im,tab=munich(i)
            # Cover right-hand foliation, retain incipit and two or three lines.
            block=im.crop((80,round(.066*im.height),663,round(.19*im.height)))
            block.save(P/f'b{ix}{tag}.png')
            heads.append(dict(probe=ix,tag=tag,**tab))
    save('openings',heads)
if __name__=='__main__':
    {'m':down,'b':contest}[sys.argv[1]]()

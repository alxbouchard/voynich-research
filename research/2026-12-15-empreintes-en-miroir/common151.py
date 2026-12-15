"""Inputs, image decoding and results."""
import csv,hashlib,io,os
from pathlib import Path
import numpy as np
import cv2
from PIL import Image

cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
D=Path(__file__).resolve().parent
R=D/'resultats'
def read(p):
    with p.open(newline='',encoding='utf8') as f:return list(csv.DictReader(f))
def write(name,data):
    R.mkdir(exist_ok=True)
    with (R/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(data)

INDEX={r['page']:r for r in read(D.parent/'2026-12-15-encre-seule'/'inventory.csv')}
FRONTS=[f'f{i}r' for i in range(1,58) if i!=12]
BACKS=[f'f{i}v' for i in range(1,57) if i!=12]
def url(page,rect):
    return INDEX[page]['url'].replace('/full/full/', '/'+','.join(map(str,rect))+'/full/')
def photo(page):
    r=INDEX[page]
    b=(Path(os.environ['YALE'])/(r['oid']+'.jpg')).read_bytes()
    assert hashlib.sha256(b).hexdigest()==r['sha256'],page
    img=Image.open(io.BytesIO(b))
    assert img.size==(int(r['width']),int(r['height'])) and img.mode=='RGB'
    return img
def check(pages):
    write('sources',[{k:INDEX[p][k] for k in ('page','oid','width','height','sha256','url')} for p in pages])
def region(im,rect):
    x,y,w,h=rect
    assert min(x,y)>=0 and x+w<=im.width and y+h<=im.height
    return np.asarray(im.crop((x,y,x+w,y+h)))
def fmt(x):
    return f'{x:.6f}'

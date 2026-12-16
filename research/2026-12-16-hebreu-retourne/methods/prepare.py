"""Prepare positive and negative line controls. No external OCR, language model or lexicon."""
import hashlib,math,re,json,sys,zipfile,unicodedata,collections,io
from pathlib import Path
import numpy as np,cv2
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent.parent
inputs=ROOT/'inputs';work=ROOT/'work';results=ROOT/'results'
cv2.setNumThreads(1)
H=32
rLatin=['Latin8236','PalLat373','LaurentianusPluteus39.34','LaurentianusPluteus53.08','LaurentianusPluteus53.09']
def normalize(s):
    s=unicodedata.normalize('NFKC',s)
    return ' '.join(''.join(c for c in s if 'א'<=c<='ת' or c.isspace()).split())
def sha(b):return hashlib.sha256(b).hexdigest()
def sourcefile(name,expected):
    f=inputs/name
    assert sha(f.read_bytes())==expected
    return zipfile.ZipFile(f)
def image(blob):
    return cv2.imdecode(np.frombuffer(blob,dtype=np.uint8),cv2.IMREAD_GRAYSCALE)
def points(s):
    return np.array(list(map(int,re.findall(r'-?\d+',s))),np.int32).reshape(-1,2)
def patch(im,xy,expand=0):
    x,y,w,h=cv2.boundingRect(xy)
    if min(h,w)<6:return
    x0,y0=max(x-expand,0),max(y-expand,0)
    tile=im[y0:y+h+expand,x0:x+w+expand]
    if tile.size==0:return
    mask=np.zeros_like(tile)
    cv2.fillPoly(mask,[xy-(x0,y0)],255)
    if expand:mask=cv2.dilate(mask,np.ones((2*expand+1,2*expand+1),np.uint8))
    return tile,mask
def normink(tile,mask=None):
    if mask is None:mask=np.ones_like(tile,np.uint8)*255
    a=tile[mask>0]
    if len(a)<64:return
    # A percentile guard against shadows and coloured parchment, then Otsu on normalized contrast.
    scale=max(5,min(51,int(tile.shape[0]*.36)//2*2+1))
    bg=cv2.morphologyEx(tile,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(scale,scale)))
    b=cv2.subtract(bg,tile)
    b[mask==0]=0
    top=float(np.percentile(b[mask>0],99.5))
    if top<6:return
    b=np.uint8(np.clip(b.astype(np.float32)*(245/top),0,255))
    v,_=cv2.threshold(b[mask>0],0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    a=np.uint8(np.clip((b.astype(np.float32)-max(30,v*.52))*(255/max(60.,v*.92)),0,255))
    # Prune tiny specks only.
    m,lab,stats,_=cv2.connectedComponentsWithStats((a>=90).astype(np.uint8),8)
    keep=stats[:,4]>=max(3,int((a.shape[0]/64)**2*2))
    keep[0]=False
    a[~keep[lab]]=0
    if np.count_nonzero(a)<35:return
    return a
def fit(a):
    if a is None or len(a)<3:return
    p=np.sum(a,axis=1,dtype=np.float64)
    h=float(p.sum())
    if h<=1:return
    s=np.cumsum(p)/h
    lo,hi=np.searchsorted(s,[.004,.996])
    if hi-lo<4:return
    a=a[max(0,lo-1):hi+2]
    pts=np.nonzero(a.sum(axis=0)>0)[0]
    if len(pts)<5:return
    a=a[:,pts[0]:pts[-1]+1]
    w=round(a.shape[1]*(H-4)/len(a))
    if w<5 or w>1700:return
    a=cv2.resize(a,(w,H-4),interpolation=cv2.INTER_AREA if len(a)>H-4 else cv2.INTER_LINEAR)
    return np.pad(a,((2,2),(6,6)))
def process(im,poly):
    p=patch(im,poly)
    if p is not None:return fit(normink(*p))
def prepare_he(split):
    z=sourcefile("vienna.zip","b626fd573ca456bb94b0f951563b249e7a84b6f352610c3fcb690281f9545f9f")
    total=collections.Counter()
    for f in sorted(x for x in z.namelist() if '/page/' in x and x.endswith('.xml')):
        pg=Path(f).name[:4]
        which='train' if int(pg)<440 else 'dev' if int(pg)<448 else 'test'
        if which!=split:continue
        t=ET.fromstring(z.read(f));p=t.find('.//{*}Page')
        im=image(z.read(f.replace('/page/','/').replace('.xml','.jpg')))
        assert tuple(im.shape)==(int(p.get("imageHeight")),int(p.get("imageWidth")))
        for region in p.findall('.//{*}TextRegion'):
            if 'type:Column_' not in region.get('custom',''):continue
            for l in region.findall('./{*}TextLine'):
                total['column_line']+=1
                s=normalize(l.findtext('./{*}TextEquiv/{*}Unicode','') or '')
                if not 6<=len(s)<=85:total['length']+=1;continue
                polygon=points(l.find('./{*}Coords').get('points'))
                a=process(im,polygon)
                if a is None or a.shape[1]//4<len(s)+sum(a==b for a,b in zip(s,s[1:])):total['geometry']+=1;continue
                total['retained']+=1
                yield 'Or10037',pg,l.get('id'),s,a
    print(split,'filtering',dict(total),flush=True)
def prepare_la():
    z=sourcefile('cremma.zip','4ddc8c18449af77b589388f31081f2d770b00ec2cb7d14dec3132c1a4f7879c5')
    for book in rLatin:
        tot=collections.Counter()
        for f in sorted(x for x in z.namelist() if '/'+book+'/' in x and x.endswith('.xml') and '.chocomufin.' not in x):
            root=ET.fromstring(z.read(f));pg=Path(f).stem
            file=next((x for x in z.namelist() if x.rsplit('.',1)[0]==f[:-4] and x.lower().endswith(('.jpg','.png','.jpeg'))),None)
            if not file:tot['missing']+=1;continue
            im=image(z.read(file));page=root.find('.//{*}Page')
            if im.shape!=(int(page.get('HEIGHT')),int(page.get('WIDTH'))):tot['size']+=1;continue
            tags={r.get('ID'):r.get('LABEL') for r in root.findall('.//{*}OtherTag')}
            for b in page.findall('.//{*}TextBlock'):
                if tags.get(b.get('TAGREFS'))!='MainZone':continue
                for l in b.findall('.//{*}TextLine'):
                    tot['main']+=1
                    p=l.find('./{*}Shape/{*}Polygon')
                    if p is None:tot['geometry']+=1;continue
                    a=process(im,points(p.get('POINTS')))
                    if a is None or a.shape[1]<100:tot['size_filter']+=1;continue
                    tot['retained']+=1
                    yield book,pg,l.get('ID'),'',a
        print(book,dict(tot),flush=True)
def prepare(split):
    pixels=[];index=[]
    for ms,pg,ln,s,a in (prepare_la() if split=='latin' else prepare_he(split)):
        index.append((ms,pg,ln,s,a.shape[1]));pixels.append(a.T)
    print(split,len(index),len(set((a,b) for a,b,*_ in index)),np.quantile([x[-1] for x in index],[0,.1,.5,.9,1]),flush=True)
    assert len(index)==len({(a,b,l) for a,b,l,*_ in index})
    np.save(work/(split+'.npy'),np.concatenate(pixels,0))
    (work/(split+'.json')).write_text(json.dumps(index,ensure_ascii=False))
def read(split):
    p=np.load(work/(split+'.npy'),mmap_mode='r')
    i=0
    for ms,pg,ln,s,w in json.loads((work/(split+'.json')).read_text()):
        yield ms,pg,ln,s,p[i:i+w].T
        i+=w
    assert i==len(p)
if __name__=='__main__':
    for split in sys.argv[1:]:prepare(split)

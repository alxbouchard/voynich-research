"""Visual inventory, full-size details, source files and text nearest the joins."""
import csv,os,hashlib,io,zipfile,re
from pathlib import Path
from PIL import Image,ImageDraw

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
OUT=HERE/'resultats'
I=HERE.parent/'2026-12-15-encre-seule'/'inventory.csv'
D=ROOT/'voynich_20261028'/'data'
MAP='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
def read(path):
    with path.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def save(stem,items):
    OUT.mkdir(exist_ok=True)
    with (OUT/(stem+'.csv')).open('w',encoding='utf8',newline='') as f:
        t=csv.DictWriter(f,fieldnames=list(items[0]),lineterminator='\n')
        t.writeheader()
        t.writerows(items)
def checked(p,h):
    b=p.read_bytes()
    assert hashlib.sha256(b).hexdigest()==h,p
    return b

def windows():
    places={r['page']:r for r in read(I)}
    pics=Path(os.environ['BOARDS'])
    pics.mkdir(parents=True,exist_ok=True)
    data=[]
    for side in ('v','r'):
        for start in (75,80):
            page=Image.new('RGB',(5*250,1280),'#202d37')
            draw=ImageDraw.Draw(page)
            for i,n in enumerate(range(start,start+5)):
                f=f'f{n}{side}'
                r=places[f]
                im=Image.open(io.BytesIO(checked(Path(os.environ['YALE'])/(r['oid']+'.jpg'),r['sha256'])))
                w,h=im.size
                assert (w,h)==(int(r['width']),int(r['height']))
                x=w-640 if side=='v' else 0
                rect=f'{x},0,640,{h}'
                sub=im.crop((x,0,x+640,h))
                sub.save(pics/(f+'_margin.png'))
                draw.text((250*i+22,8),f,fill='white',font_size=19)
                page.paste(sub.resize((212,1230),Image.Resampling.LANCZOS),(250*i+19,38))
                data.append(dict(page=f,oid=r['oid'],rect=rect,detail=r['url'].replace('full/full/',rect+'/full/'),
                                 source=r['url'],sha256=r['sha256']))
            page.save(pics/(side+str(start)+'.png'))
    save('margins',data)
    photos=[]
    if (HERE/'crops.csv').exists():
        for row in read(HERE/'crops.csv'):
            r=places[row['page']]
            im=Image.open(io.BytesIO(checked(Path(os.environ['YALE'])/(r['oid']+'.jpg'),r['sha256'])))
            x,y,w,h=map(int,row['rect'].split(','))
            assert x+w<=im.width and y+h<=im.height
            im.crop((x,y,x+w,y+h)).save(pics/(row['id']+'.png'))
            photos.append(dict(**row,oid=r['oid'],detail=r['url'].replace('full/full/',row['rect']+'/full/'),
                               source=r['url'],sha256=r['sha256']))
        save('details',photos)
    tiles=[]
    for f,y0,h,x0,w in [('f76v',0,3,14,4),('f83r',0,3,0,3),('f78v',10,4,15,3),('f81r',10,5,0,3)]:
        im=Image.new('RGB',(256*w,256*h))
        for y in range(y0,y0+h):
            for x in range(x0,x0+w):
                if f=='f76v' and y==2 and x==14:continue
                loc=Path(os.environ['CHECK150'])/f'{f}-5-{y}-{x}.webp'
                url=f'https://voynich.jasondavies.com/{f}/5/{y}/{x}.webp'
                b=loc.read_bytes()
                im.paste(Image.open(io.BytesIO(b)),((x-x0)*256,(y-y0)*256))
                tiles.append(dict(page=f,row=y,col=x,filename=loc.name,url=url,sha256=hashlib.sha256(b).hexdigest()))
        if f=='f76v':
            im.crop((0,0,768,512)).save(pics/(f+'_left.png'))
            im=im.crop((256,0,1024,768))
        im.save(pics/(f+'_second.png'))
    assert len(tiles)==47
    save('tiles',tiles)

def excerpts():
    want=['f76v.1','f76v.2','f83r.1','f83r.2','f78v.19','f78v.20','f81r.20','f81r.21','f81r.22','f81r.23','f81r.24','f81r.25']
    texts=[]
    for label in ('ZL3b','IT2a'):
        data=(D/(label+'-n.txt')).read_bytes()
        sha=hashlib.sha256(data).hexdigest()
        for n,r in enumerate(data.decode('latin1').splitlines(),1):
            loc=re.match(r'<([^,>]+),.P0>\s+(.*)',r)
            if loc and loc[1] in want:
                texts.append(dict(source=label,sha256=sha,line=n,loc=loc[1],groups=loc[2]))
    assert len(texts)==len(want)*2
    save('readings',texts)
    words=[]
    with zipfile.ZipFile(io.BytesIO(checked(Path(os.environ['YALE'])/'allen-glyph-map.zip',MAP))) as z:
        q=csv.DictReader(io.TextIOWrapper(z.open('glyph-map/words.tsv')),delimiter='\t')
        for r in q:
            if r['locus'] in want:
                words.append({k:r[k] for k in ['image','locus','word','reading','trust','ink_x0','ink_y0','ink_x1','ink_y1']})
    assert set(want)=={r['locus'] for r in words}
    save('mapped',words)
if __name__=='__main__':
    windows()
    excerpts()

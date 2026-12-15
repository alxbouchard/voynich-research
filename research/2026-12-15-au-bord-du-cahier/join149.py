"""Fixed translational checks on two proposed continuations of medieval marks."""
import csv
import hashlib
import math
import os
from pathlib import Path

HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
PREV=HERE.parent/'2026-12-15-reclames'/'resultats'

def read(file):
    with file.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))

def save(stem,rows):
    with (OUT/(stem+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def exhibits(data):
    # Only coordinates and hashes are distributed. Optional local overlays.
    from PIL import Image, ImageDraw, ImageFilter
    from collections import defaultdict
    boards=Path(os.environ['BOARDS'])
    boards.mkdir(parents=True,exist_ok=True)
    by=defaultdict(list)
    for r in data:
        by[r['crop']].append(r)
    details={v['id']:v for v in read(PREV/'details.csv')}
    pages={v['tag']:v for v in read(PREV/'yale.csv')}
    sources=[]
    checks=[]
    for key,rs in sorted(by.items()):
        if key.startswith('d'):
            meta=details[key]
            p=pages[meta['tag']]
            x,y,w,h=map(int,meta['rect'].split(','))
            loc=Path(os.environ['YALE'])/(p['oid']+'.jpg')
            assert digest(loc)==p['sha256'],key
            sources.append(dict(crop=key,page=p['page'],rect=meta['rect'],local=loc.name,url=p['source'],sha256=p['sha256']))
            with Image.open(loc) as im:
                assert im.size==(int(p['width']),int(p['height']))
                panel=im.crop((x,y,x+w,y+h)).convert('RGB')
        else:
            panel=Image.new('RGB',(768,768))
            col=12 if key in ['f7v','f8v'] else 14
            for y in range(20,23):
                for x in range(col,col+3):
                    loc=Path(os.environ['CHECK149'])/f'{key}-5-{y}-{x}.webp'
                    url=f'https://voynich.jasondavies.com/{key}/5/{y}/{x}.webp'
                    sources.append(dict(crop=key,page=key,rect=f'{256*col},5260,720,465',local=loc.name,url=url,sha256=digest(loc)))
                    with Image.open(loc) as im:
                        assert im.size==(256,256)
                        panel.paste(im.convert('RGB'),(256*(x-col),256*(y-20)))
            panel=panel.crop((0,140,720,605))
        panel.save(boards/(key+'_patch.png'))
        g=panel.convert('L')
        bg=g.filter(ImageFilter.GaussianBlur(6))
        fg=g.filter(ImageFilter.GaussianBlur(0.85))
        pic=panel.resize((panel.width*3,panel.height*3),Image.Resampling.NEAREST)
        draw=ImageDraw.Draw(pic)
        for r in rs:
            for side in ('l','r'):
                for tag,(x,y) in zip(('tip','other'),pts(r,side)):
                    assert 0<=x<g.width and 0<=y<g.height
                    checks.append(dict(crop=key,kind=r['kind'],side=side,point=tag,x=x,y=y,
                                       gray=g.getpixel((x,y)),local_contrast=bg.getpixel((x,y))-fg.getpixel((x,y))))
                    u,v=3*x+1,3*y+1
                    draw.ellipse((u-11,v-11,u+11,v+11),outline=('#0074a9' if tag=='tip' else '#a53949'),width=2)
        pic.save(boards/(key+'.png'))
    assert len(sources)==46
    save('sources',sources)
    save('inspection',checks)

def pts(r,side):
    x=int(r[side+'x'])
    y=int(r[side+'y'])
    out=[(x,y)]
    if r['other_'+side+'x']:
        sign=1 if r['kind']=='under' else -1
        out.append((int(r['other_'+side+'x']),y+sign*(15 if r['version']=='Y' else 23)))
    return out

def slope(row,side):
    p=pts(row,side)
    if len(p)==1:
        return None
    (x,y),(u,v)=p
    return (u-x)/(v-y)

def residual(a,b,gap=0,jitter=0):
    def delta(s):
        x,y=pts(a,s)[0]
        u,v=pts(b,s)[0]
        return u+(jitter if s=='r' else 0)-x-(gap*slope(a,s) if gap else 0),v-y-gap
    dx,dy=delta('l')
    e,f=delta('r')
    return dx,dy,e-dx,f-dy,math.hypot(e-dx,f-dy)

def angle(a,b,side):
    x,y=slope(a,side),slope(b,side)
    if x is None or y is None:
        return ''
    return round(abs(math.degrees(math.atan(x)-math.atan(y))),3)

def radii(v):
    return (3.,6.,9.) if v=='Y' else (4.5,9.,13.5)

def show(a,b,gap=0,jitter=0):
    v=a['version']
    dx,dy,ex,ey,d=residual(a,b,gap,jitter)
    return dict(version=v,top=a['crop'],bottom=b['crop'],top_n=a['quire'],bottom_n=b['quire'],
                gap=gap,x_perturbation=jitter,dx=round(dx,4),dy=round(dy,4),
                error_x=round(ex,4),error_y=round(ey,4),distance=round(d,4),
                narrow=int(d<=radii(v)[0]),main=int(d<=radii(v)[1]),wide=int(d<=radii(v)[2]))

def run():
    OUT.mkdir(exist_ok=True)
    data=read(HERE/'points.csv')
    rows={(r['version'],r['kind'],int(r['quire'])):r for r in data}
    assert len(data)==len(rows)==18
    if 'BOARDS' in os.environ:
        exhibits(data)
    ctrls=[]
    for v,n in [('Y',2),('Y',1),('Y',3),('D',1),('D',3)]:
        a,b=rows[v,'top' if n==2 else 'under',n],rows[v,'separate',n]
        ctrls.extend(show(a,b,jitter=h) for h in [0,-15,15])
    save('controls',ctrls)
    small=[]
    allg=[]
    for v in ('Y','D'):
        for n in [1,3]:
            b=rows[v,'under',n]
            for m in (range(1,8) if v=='Y' else (1,3)):
                a=rows[v,'top',m]
                trial=[show(a,b,gap) for gap in range(13 if v=='Y' else 19)]
                allg.extend(trial)
                best=min(trial,key=lambda t:t['distance'])
                small.append(dict(**trial[0],angle_l=angle(a,b,'l'),angle_r=angle(a,b,'r'),
                                  best_gap=best['gap'],best_d=best['distance'],best_main=best['main']))
    assert len(small)==18 and len(allg)==258
    save('offsets',allg)
    save('pairs',small)
    print('Control distances',[(r['version'],r['top_n'],r['distance']) for r in ctrls if not r['x_perturbation']])
    print('Perturbed passing',sum(r['main'] for r in ctrls if r['x_perturbation']))
    for r in small:
        if r['top_n']==r['bottom_n'] or r['wide'] or r['best_main']:
            print(*[r[k] for k in ('version','top','bottom','dx','dy','error_x','error_y','distance','angle_l','angle_r','best_gap','best_d')])

if __name__=='__main__':
    run()

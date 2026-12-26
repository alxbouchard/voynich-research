"""Inventory of available images with illustrated passages and a common paragraph opening."""
from inputs import *
import io,zipfile
from geometry import folder

def additional():
    pages,z=read_ed('ZL3b'); _,it=read_ed('IT2a'); images,w=reg()
    already={r['item'] for r in rows(OUT/'images.csv')}
    needed=set()
    for k,l in z.items():
        page=l['page']
        if not(l['open'] and it.get(k,{}).get('open') and pages[page]['I'] in ('H','B','P','T')):continue
        for j,token in enumerate(l['words'],1):
            q=k+'.w'+str(j)
            if j>1 and q in w and w[q]['eva']==token and len(re.findall('[kfpt]',token))==1:
                needed.add(w[q]['image'])
    ls=[]
    for image in sorted(needed-already):
        r=images[image]
        ls.append(dict(source='Yale',item=image,folio=r.get('label',image),sha256=r['sha256'],width=r['width'],height=r['height'],url=r['url']))
    return ls
if __name__=='__main__': table(OUT/'additional.csv',additional())

from statistics import median
from PIL import Image,ImageDraw
import cv2
import numpy as np
import math
from geometry import dump
from measure import raw_image,digest
LOW=set('oaeinch')
def sources_B():
    return {r['item']:r for r in rows(OUT/'images.csv')+rows(OUT/'additional.csv') if r['source']=='Yale'}
def sourcezip():
    path=folder()/'allen-glyph-map.zip'
    expected=json.loads((MAP.parent/'receipt.json').read_text())['source']['sha256']
    if sha(path)!=expected: raise ValueError('Mismatch: Allen snapshot, 22 Nov 2026 required')
    return zipfile.ZipFile(path)

def make_sites():
    images,words=reg();pages,z=read_ed('ZL3b');_,it=read_ed('IT2a')
    low=defaultdict(list); coords=defaultdict(list); high=defaultdict(list); trials=[]
    with sourcezip() as ar:
        reader=csv.DictReader(io.TextIOWrapper(ar.open('glyph-map/letters.tsv'),encoding='utf-8'),delimiter='\t')
        for t in reader:
            if not all(t[s].isnumeric() for s in ('x0','y0','x1','y1')):continue
            bb=tuple(int(t[s]) for s in ('x0','y0','x1','y1'))
            if not (bb[0]<bb[2] and bb[1]<bb[3]):continue
            q=t['word_id'];k=q.rsplit('.w',1)[0];im=t['image']
            if k not in z:continue
            line_id=(k,im)
            coords[line_id].append(bb)
            if t['eva'] in LOW:low[line_id].append(((bb[0]+bb[2])/2,bb[3]))
            elif t['eva'] in 'ktfp':high[q].append(bb)
    def support(key,x):
        values=sorted((abs(x-a),b) for a,b in low[key] if abs(x-a)<=360)
        if len(values)<3:return None
        return median([b for a,b in values[:7]])
    region={key:(min(b[0] for b in ll),max(b[2] for b in ll)) for key,ll in coords.items()}
    per=defaultdict(list); per_hand=defaultdict(list); by_im=defaultdict(list)
    for key,(left,right) in region.items():
        k,im=key
        by_im[im].append(key)
        loc=z[k]; pg=loc['page']; j=int(k.rsplit('.',1)[-1])
        prev=(pg+'.'+str(j-1),im)
        if loc['open'] or it.get(k,{}).get('open') or prev not in region:continue
        a=max(region[prev][0],left); b=min(region[prev][1],right)
        if b-a<=100:continue
        y0=support(prev,(a+b)/2);y1=support(key,(a+b)/2)
        if y0 is None or y1 is None:continue
        if 35<=y1-y0<=180:
            per[(pg,im)].append(y1-y0);per_hand[pages[pg].get('H','?')].append(y1-y0)
    for k,l in z.items():
        pg=l['page'];meta=pages[pg];hand=meta.get('H','?')
        if not(l['open'] and it.get(k,{}).get('open') and meta['I'] in ('H','B','P','T')): continue
        for i,token in enumerate(l['words'],1):
            q=k+'.w'+str(i)
            if i<=1 or q not in words or words[q]['eva']!=token or len(re.findall('[kfpt]',token))!=1: continue
            im=words[q]['image'];key=(k,im)
            left,right=region[key]
            default=len(per[(pg,im)])<3
            step=median(per_hand[hand] if default else per[pg,im])
            r=dict(uid=digest('R16B/'+q)[:12],item=im,page=pg,locus=k,word=q,sheet=meta['Q']+meta['B'],
                   section=meta['I'],hand=hand,step=step,fallback=int(default),x='',base='',x0=left,x1=right,status='card')
            trials.append(r)
            if len(high[q])!=1:r['status']='unmapped';continue
            a,b,c,d=high[q][0]
            if c-a<5 or d-b<8:r['status']='tiny';continue
            x=(a+c)/2;y=support(key,x);r['x']=x
            if y is None:r['status']='no_support';continue
            r['base']=y
            if (y<2.1*step or min(x,images[im]['width']-x)<step):r['status']='edge';continue
            for other in by_im[im]:
                if other==key: continue
                # Local bottom anchor for a different P0 line with ink in the corridor.
                if not any(xx0<=x+.25*step and xx1>=x-.25*step for xx0,_,xx1,_ in coords[other]): continue
                oy=support(other,x)
                if oy is not None and .40*step<y-oy<=1.75*step:
                    r['status']='text_above';break
    if len({t['uid'] for t in trials})!=len(trials): raise ValueError('duplicate')
    if len(trials)!=1155 or sum(r['status']=='tiny' for r in trials)!=1: raise ValueError('source dimensions check')
    table(OUT/'eligibility.csv',trials)
    print('sites',len(trials),Counter(t['status'] for t in trials))
    return trials
def physical_controls():
    ims=sources_B()
    controls=[]
    for i,r in enumerate(rows(HERE/'controls_drawings.csv')):
        k=r['item']; w=int(ims[k]['width']);h=int(ims[k]['height'])
        step=float(r['step'])*h/int(r['thumbh'])
        controls.append(dict(uid=digest('R16B/positive/'+str(i))[:12],item=k,
            x=float(r['cx'])*w/int(r['thumbw']),base=float(r['cy'])*h/int(r['thumbh'])+.9*step,step=step,label=r['class']))
    return controls

def plates(path):
    path.mkdir(exist_ok=True,parents=True)
    by=defaultdict(list);imgs=sources_B()
    selections=[t for t in rows(OUT/'eligibility.csv') if t['status']=='card']+physical_controls()
    for r in selections:by[r['item']].append(r)
    tiles={}
    with sourcezip() as z:
        for item,rs in sorted(by.items()):
            source=np.array(raw_image(imgs[item])); masks={}
            for r in rs:
                if 'page' not in r:continue
                pg=r['page']
                if pg in masks: continue
                with np.load(io.BytesIO(z.read('glyph-map/masks/'+pg+'.npz')),allow_pickle=False) as v:
                    imgid=v['images'].tolist().index(item)
                    loci=np.array([s.rsplit('.w',1)[0] for s in v['words'].tolist()])
                    ok=v['image']==imgid
                    masks[pg]=(loci,v['word'][ok],v['x'][ok],v['y'][ok])
            for r in rs:
                x=float(r['x']);y=float(r['base']);step=float(r['step'])
                xa=round(x-step);xb=round(x+step);ya=round(y-2.1*step);yb=round(y-.6*step)
                patch=source[ya:yb,xa:xb].copy()
                if 'page' in r:
                    ids,seq,X,Y=masks[r['page']]
                    match=(ids==r['locus'])[seq]&(X>=xa)&(X<xb)&(Y>=ya)&(Y<yb)
                    if match.any():
                        # Hide directly mapped pixels of the *current* row with local substrate colour.
                        mask=np.zeros(patch.shape[:2],np.uint8);mask[Y[match]-ya,X[match]-xa]=255
                        mask=cv2.dilate(mask,np.ones((7,7),np.uint8))
                        patch=cv2.inpaint(patch,mask,5,cv2.INPAINT_TELEA)
                tiles[r['uid']]=Image.fromarray(patch).resize((120,90),Image.Resampling.LANCZOS)
    table(OUT/'order.csv',[dict(card=i+1,uid=u) for i,u in enumerate(sorted(tiles))])
    width=10; height=8;size=width*height
    for idx in range(0,len(tiles),size):
        sel=sorted(tiles)[idx:idx+size]
        sheet=Image.new('RGB',(124*width,111*math.ceil(len(sel)/width)),'white');d=ImageDraw.Draw(sheet)
        for j,u in enumerate(sel):
            x=124*(j%width)+2;y=111*(j//width)+17
            sheet.paste(tiles[u],(x,y));d.text((x,y-15),str(idx+j+1),fill='black')
            # Cyan corners 0.50 pitch corridor. Blue horizontal = 1.75. Orange = 1.25.
            for dx in (45,75):
                d.line((x+dx,y-4,x+dx,y+3),fill='#075ecc',width=2)
                d.line((x+dx,y+86,x+dx,y+92),fill='#075ecc',width=2)
                for dy,color in [(21,'#075ecc'),(51,'#ee4700')]:
                    start=dx-5 if dx==45 else dx
                    d.line((x+start,y+dy,x+start+5,y+dy),fill=color,width=2)
            for dx in (45,75):
                for dy in range(8,90,7):d.point((x+dx,y+dy),fill='#0872b9')
        sheet.save(path/('sky%02d.png'%(idx//size+1)))
    print(len(tiles),'cards')
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='prepare':
    make_sites()
    plates(Path(sys.argv[2]))

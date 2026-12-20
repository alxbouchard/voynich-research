"""Make local QA sheets. Never publish full-resolution source scans."""
from pathlib import Path
import argparse, json
from collections import defaultdict
import numpy as np
import cv2
from sites import Corpus, Page, digest, RADIUS as R
from geometry import frame, upper, dilate, local_mask
from sampling import on_face
from run import table

def blind_code(kind,key):
    return digest(('ms408/r10/card/'+kind+'/'+key).encode())

def stack(out,label,items,cols,rows):
    index=[]
    size=cols*rows
    for i,(_,meta,im) in enumerate(sorted(items,key=lambda it:it[0]),1):
        code=label+str(i).zfill(3)
        cv2.putText(im,code,(7,im.shape[0]-7),0,.53,(39,39,39),1,cv2.LINE_AA)
        index.append((im,dict(code=code,**meta)))
    for k in range(0,len(index),size):
        ims=[t[0] for t in index[k:k+size]]
        while len(ims)%cols:
            ims.append(np.full_like(ims[0],242))
        board=np.vstack([np.hstack(ims[j:j+cols]) for j in range(0,len(ims),cols)])
        assert cv2.imwrite(str(out/(label+str(1+k//size).zfill(2)+'.jpg')),board,
                           [cv2.IMWRITE_JPEG_QUALITY,95])
    table(out,label+'_key',[t[1] for t in index])

def initials(p,wid):
    # Anchor by glyph-map ink x. Include context on both sides but no metadata.
    x,y,*_=p.base[wid]
    tile=np.full((218,246,3),245,np.uint8)
    tile[0:178,2:244]=p.image[y-134:y+44,x-66:x+176]
    cv2.line(tile,(68,179),(68,191),(160,60,0),2)
    return tile

def surroundings(p,wid):
    f=frame(p,wid)
    tile=np.full((229,278,3),245,np.uint8)
    a=f.bgr.copy()
    # Hide text on the right with a flat patch. The outline of the word must not leak.
    a[R-54:,R-1:]=(231,234,234)
    yy,xx=np.mgrid[:len(a),:len(a)]
    a[dilate(f.assigned,3)&(yy<R-54)]=(231,234,234)
    tile[:190,2:276]=a[R-140:R+50,R-145:R+129]
    cv2.line(tile,(147,192),(147,204),(160,60,0),2)
    return tile

def detail(p,key,donor):
    # Original, assigned pixels, high stroke transfer, donor with outline.
    f=frame(p,key)
    a=f.bgr.copy()
    b=a.copy()
    b[dilate(f.assigned,2)]=(226,236,243)
    h=p.base[key][2]
    mask=upper(p,donor,h)
    clean=f.foreground&~dilate(f.assigned,2)
    m=b.copy()
    m[mask]=(179,86,9)
    m[mask&clean]=(22,24,236)
    r=p.crop(donor)
    q=local_mask(p,donor,True)>0
    r[dilate(q,1)&~q]=(214,123,18)
    for v in [a,b,m,r]:
        cv2.line(v,(R,R+23),(R,R+33),(160,60,0),2)
    tiles=[v[R-139:R+39,R-84:R+113] for v in [a,b,m,r]]
    stacked=np.hstack(tiles)
    return cv2.copyMakeBorder(stacked,0,26,0,0,cv2.BORDER_CONSTANT,value=(245,245,245))

def all_cards(c,out,stage):
    collection=defaultdict(list)
    for pg in sorted(c.groups):
        p=Page(c,pg)
        if stage=='check':
            include=set(p.donors)
            include.update(sorted(p.ordinary,key=lambda t:blind_code('O',t))[:len(p.donors)])
            for key in sorted(include):
                meta=dict(wid=key,truth='T' if key in p.donors else 'N')
                collection['C'].append((blind_code('C',key),meta,initials(p,key)))
            continue
        visits=set()
        for kind,key,link,reason in on_face(p):
            if reason:
                continue
            attr=dict(wid=key,role=kind)
            visits.add(key)
            if stage=='blind':
                collection['B'].append((blind_code('B',key),attr,surroundings(p,key)))
            for j,d in enumerate(p.choices(key)):
                visits.add(d)
                if stage=='detail':
                    meta=dict(**attr,donor=d,rank=j+1)
                    collection['D'].append((blind_code('D',key+'/'+d),meta,detail(p,key,d)))
        if stage=='blind':
            for key in sorted(visits):
                meta=dict(wid=key,truth='T' if key in p.donors else 'N')
                collection['I'].append((blind_code('I',key),meta,initials(p,key)))
    for a,b in collection.items():
        cols,rows={'C':(5,5),'I':(5,5),'B':(5,5),'D':(2,7)}[a]
        stack(out,a,b,cols,rows)
        print(a,len(b))

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--map',type=Path,required=True)
    cli.add_argument('--scans',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--gate',type=Path)
    cli.add_argument('stage',choices=('check','blind','detail'))
    a=cli.parse_args()
    if a.stage!='check':
        if not a.gate or json.loads(a.gate.read_text()).get('pass') is not True:
            raise ValueError('No calibration')
    a.out.mkdir(parents=True,exist_ok=False)
    all_cards(Corpus(a.map,a.scans,'check' if a.stage=='check' else 'test'),a.out,a.stage)

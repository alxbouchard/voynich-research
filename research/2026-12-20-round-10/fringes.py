"""Enlarged views of subtle marks at the ten candidate sites. Inspection only."""
from argparse import ArgumentParser
from pathlib import Path
import cv2
import numpy as np
from sites import Corpus, Page, RADIUS as R
from geometry import frame, upper, envelope, dilate
from plates import label

def inspect(src,scans,out,who):
    c=Corpus(src,scans,'test')
    out.mkdir(parents=True,exist_ok=False)
    items=[]
    for pg in sorted(c.groups):
        hits=[s for s in who if s.split('.')[0]==pg]
        if not hits:
            continue
        p=Page(c,pg)
        for w in hits:
            f=frame(p,w)
            m=np.logical_or.reduce([upper(p,d,p.base[w][2]) for d in p.choices(w)])
            gray=cv2.cvtColor(f.bgr,cv2.COLOR_BGR2GRAY)
            dif=np.clip((gray.astype(float)-np.percentile(gray,92))*2.5+238,0,255).astype(np.uint8)
            adj=cv2.cvtColor(dif,cv2.COLOR_GRAY2BGR)
            a=adj.copy()
            e=envelope(m)
            a[dilate(e,1)&~e]=(227,117,2)
            a[m&~dilate(f.assigned,2)&f.foreground]=(8,12,244)
            z=adj.copy()
            z[e&f.strict&~dilate(f.assigned,1)]=(0,0,255)
            strip=np.hstack([b[R-113:R+10,R-30:R+110] for b in [f.bgr,adj,a,z]])
            items.append(label(cv2.resize(strip,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST),w))
    for i in range(0,len(items),4):
        assert cv2.imwrite(str(out/('fringes%d.png'%(i//4+1))),np.vstack(items[i:i+4]))

if __name__=='__main__':
    cli=ArgumentParser()
    cli.add_argument('--map',type=Path,required=True)
    cli.add_argument('--scans',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--ids',nargs='+',required=True)
    a=cli.parse_args()
    inspect(a.map,a.scans,a.out,a.ids)

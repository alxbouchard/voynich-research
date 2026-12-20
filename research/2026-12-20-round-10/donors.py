"""Inspect map assignment on raw donor crops and local contrast. Does not change any mask."""
from argparse import ArgumentParser
from pathlib import Path
import cv2
import numpy as np
from sites import Corpus, Page, RADIUS as R
from geometry import local_mask
from plates import label

def donors(src,scans,out,who):
    c=Corpus(src,scans,'test')
    out.mkdir(parents=True,exist_ok=False)
    items=[]
    for pg in sorted(c.groups):
        hits=[s for s in who if s.split('.')[0]==pg]
        if not hits:
            continue
        p=Page(c,pg)
        for d in sorted({d for w in hits for d in p.choices(w)}):
            f=p.crop(d)
            m=local_mask(p,d,True).astype(bool)
            v=f.copy()
            v[m]=[182,86,0]
            gray=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
            dif=np.clip((gray.astype(float)-np.percentile(gray,92))*2.7+238,0,255).astype(np.uint8)
            adj=cv2.cvtColor(dif,cv2.COLOR_GRAY2BGR)
            strip=np.hstack([a[R-108:R+15,R-32:R+108] for a in [f,adj,v]])
            items.append(label(cv2.resize(strip,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST),d+'   '+p.c.words[d]['reading']))
    for i in range(0,len(items),5):
        assert cv2.imwrite(str(out/('donors%d.png'%(i//5+1))),np.vstack(items[i:i+5]))

if __name__=='__main__':
    cli=ArgumentParser()
    cli.add_argument('--map',type=Path,required=True)
    cli.add_argument('--scans',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--ids',nargs='+',required=True)
    a=cli.parse_args()
    donors(a.map,a.scans,a.out,a.ids)

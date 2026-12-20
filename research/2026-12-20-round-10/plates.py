"""Recreate local review plates from the original pixels. Read only after blind decisions."""
import argparse
import csv
from pathlib import Path
from collections import defaultdict
import numpy as np
import cv2
from cards import detail
from sites import Corpus, Page, RADIUS as R
from geometry import frame, upper, dilate, local_mask, envelope

def label(a,s):
    b=cv2.copyMakeBorder(a,0,27,0,0,cv2.BORDER_CONSTANT,value=(245,245,245))
    cv2.putText(b,s,(5,len(a)+19),0,.52,(59,56,46),1,cv2.LINE_AA)
    return b

def audit_view(p,wid,donors):
    x,y,h,*_=p.base[wid]
    f=frame(p,wid)
    first=p.image[y-214:y+70,x-262:x+254].copy()
    assert first.shape[:2]==(284,516)
    cv2.line(first,(262,259),(262,280),(185,57,3),2)
    first=label(first,wid+'  '+p.sheet+'    1:1    x='+str(x)+'  y='+str(y)+'   h='+str(h))
    original=p.crop(wid)
    mask=dilate(f.assigned,2)
    own=original.copy()
    own[mask]=(222,231,243)
    union=np.zeros_like(mask)
    comparisons=[]
    for don in donors:
        d=detail(p,wid,don)[:178,2*197:3*197]
        blue=upper(p,don,h)
        union|=blue
        value=p.crop(don)
        z=local_mask(p,don,True)>0
        marked=value.copy()
        marked[dilate(z,1)&~z]=(247,101,0)
        im=[a[R-139:R+39,R-84:R+113] for a in [original,own]]+[d]+[a[R-139:R+39,R-84:R+113] for a in [value,marked]]
        comparisons.append(label(np.hstack(im),don+'   '+p.c.letters[don][0]['eva']+'     '+str(int(blue.sum()))+' px'))
    ov=original.copy()
    e=envelope(union,6,9)
    ov[dilate(e,1)&~e]=(230,116,8)
    ov[union&~mask&f.foreground]=(0,0,235)
    strict=original.copy()
    strict[envelope(union)&f.strict&~dilate(f.assigned,1)]=(40,39,255)
    both=np.hstack([a[5:289,68:302] for a in [ov,strict]])
    both=label(both,'Wide envelope on original     |    Strict conflicts')
    pad=np.full((len(first),1,3),255,np.uint8)
    return np.vstack([np.hstack([first,pad,both])]+comparisons)

def make(src,scans,out,who):
    c=Corpus(src,scans,'test')
    out.mkdir(exist_ok=False,parents=True)
    unresolved=set(who)
    for pg in sorted(c.groups):
        hits=[s for s in who if s.split('.')[0]==pg]
        if not hits:
            continue
        p=Page(c,pg)
        for w in hits:
            assert p.reason(w)==''
            im=audit_view(p,w,p.choices(w))
            assert cv2.imwrite(str(out/(w+'.png')),im)
            unresolved.remove(w)
    assert not unresolved

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--map',type=Path,required=True)
    cli.add_argument('--scans',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--ids',nargs='+',required=True)
    a=cli.parse_args()
    make(a.map,a.scans,a.out,a.ids)

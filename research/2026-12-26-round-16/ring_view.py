"""Local geometric work sheets, using only the Yale scans in results/zodiac.csv."""
from inputs import rows, OUT, sha, Path, sys
from ring_sim import RINGS
import os
from PIL import Image, ImageDraw
import numpy as np
import cv2
CENTERS={'f71r':(2,1287,1758),'f71v':(3,1420,1410),'f72r1':(3,3232,1397),
         'f72r3':(3,7030,1461),'f72v3':(4,2278,1766),'f72v2':(4,4603,1790),
         'f73r':(6,1260,1745),'f73v':(7,1670,1710)}
def polar(p,r0,r1,w,h):
    k,cx,cy=CENTERS[p]
    row=rows(OUT/'zodiac.csv')[k]
    path=Path(os.environ['R16_IMAGES'])/(row['item']+'.jpg')
    assert sha(path)==row['sha256']
    im=cv2.imread(str(path))
    r=np.linspace(r1,r0,h,endpoint=False,dtype=np.float32)[:,None]
    a=np.arange(w,dtype=np.float32)*(2*np.pi/w)
    return Image.fromarray(cv2.remap(im,cx+r*np.sin(a),cy-r*np.cos(a),cv2.INTER_LINEAR)[:,:,::-1])
def overview(dest):
    sheet=Image.new('RGB',(880,1240),'white')
    for i,p in enumerate(RINGS):
        s=polar(p,200,1400,840,144)
        sheet.paste(s,(37,155*i))
        d=ImageDraw.Draw(sheet)
        for k in range(1400,200,-200):
            d.text((1,i*155+(1400-k)*.12),str(k),fill=(20,40,80))
        d.text((1,i*155+139),p,fill=(0,0,0))
    sheet.save(dest/'e_overview.jpg',quality=95)
if __name__=='__main__':
    dest=Path(sys.argv[2]);dest.mkdir(exist_ok=True,parents=True)
    if sys.argv[1]=='overview':overview(dest)
# Radius centres for the narrow strips. Each head gets an approximate radius
# solely for the sensitivity check after moving the origin.
RADIUS={'f71r':(1050,620),'f71v':(820,495),'f72r1':(790,435),'f72r3':(795,440),
        'f72v3':(1180,757),'f72v2':(1060,680),'f73r':(910,520),'f73v':(885,550)}
def sheet(p,dest,contrast=False):
    v=Image.new('RGB',(1100,4*158),'white')
    d=ImageDraw.Draw(v)
    for j,(b,n) in enumerate(RINGS[p]):
        r=RADIUS[p][j]
        a=polar(p,r-112,r+112,2000,116)
        if contrast:
            # Contrast only for faint head localization. No modifications to source.
            grey=np.asarray(a.convert("L"),dtype=np.float32)
            local=cv2.GaussianBlur(grey,(0,0),6.0)
            a=Image.fromarray(np.uint8(np.clip(210+(grey-local)*5,0,255))).convert('RGB')
        for h in range(2):
            y=(2*j+h)*158
            x0=h*1000
            # wrap the photograph at the 0 / 360 boundary
            for x in (-2000,0,2000):
                left=50-x0+x
                a1=max(0,-left);a2=min(2000,1100-left)
                if a2>a1:v.paste(a.crop((a1,0,a2,116)),(a1+left,y+20))
            d.text((0,y+2),p+'-'+str(b),fill='black')
            for x in range(0,1001,10):
                for yy,sg in [(y+18,1),(y+137,-1)]:
                    length=3 if x%50 else 9
                    d.line((50+x,yy,50+x,yy+sg*length),fill=(5,50,116))
                if x%50==0:
                    for a0 in [y+1,y+139]:
                        d.text((50+x-10,a0),str(x0+x),fill='black')
    v.save(dest/(p+('_contrast' if contrast else '')+'.png'))
if __name__=='__main__' and sys.argv[1]=='sheets':
    for p in RINGS:
        sheet(p,dest)
        if p in ('f72v3','f72v2','f73v'):sheet(p,dest,True)

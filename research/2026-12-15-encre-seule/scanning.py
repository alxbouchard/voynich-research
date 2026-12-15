"""Secondary full-scan retrieval using two frozen anchors. Never used to alter the primary result."""
from recurrence import *
def retrieve(jpeg,root):
 obs=json.loads((root/'first.json').read_text()); core=json.loads((root/'extension.json').read_text())
 assert digest(jpeg)==obs['jpeg_sha256']
 p=obs['metadata']['pitch'];H,W=obs['metadata']['shape']
 g=cv.imread(str(jpeg),cv.IMREAD_GRAYSCALE | cv.IMREAD_IGNORE_ORIENTATION)
 p0=obs['metadata']['initial_pitch']
 gf=blur(g,.018*p0)
 sz=odd(.416*p0)
 bg=cv.morphologyEx(gf,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(sz,sz)))
 signal=(bg>110)*np.clip((cv.subtract(bg,gf).astype('f')-13)/27.,0,1)
 del g,gf,bg
 signal=blur(signal,.034*p)
 dec=4
 page=cv.resize(signal,(W//dec,H//dec),interpolation=cv.INTER_AREA)
 h,w=page.shape
 anchors=obs['first']['boxes']
 score=[];sizes=[];pad=round(p*.095)
 for x,y,u,v in anchors:
  t=signal[y-pad:v+pad,x-pad:u+pad]
  best=np.full((h,w),-1,dtype='f');bw=best.copy();bh=best.copy()
  for sx in [.82,.91,1.,1.1,1.2,1.3]:
   for sy in [.88,1.,1.15]:
    ww=odd(t.shape[1]*sx/dec);hh=odd(t.shape[0]*sy/dec)
    d=cv.resize(t,(ww,hh),interpolation=cv.INTER_AREA)
    r=cv.matchTemplate(page,d,cv.TM_CCOEFF_NORMED)
    sel=np.s_[hh//2:hh//2+r.shape[0],ww//2:ww//2+r.shape[1]]
    up=r>best[sel]
    best[sel][up]=r[up];bw[sel][up]=(u-x)*sx;bh[sel][up]=(v-y)*sy
  score.append(best);sizes.append((bw,bh))
 # Allow 1 coarse pixel either way in the center of the second template.
 score0,score1=score
 adjacent=cv.dilate(score1,np.ones((3,3),'uint8'))
 s=np.minimum(score0,adjacent)
 loc=cv.dilate(s,np.ones((7,21),'uint8'))
 yy,xx=np.where((loc==s)&(s>.20))
 order=np.argsort(-s[yy,xx]); kept=[]
 for i in order:
  x,y=int(xx[i]),int(yy[i])
  cx,cy=(x+.5)*W/w,(y+.5)*H/h
  if any(abs(cx-z['center'][0])<p and abs(cy-z['center'][1])<.51*p for z in kept):continue
  w0,h0=sizes[0][0][y,x],sizes[0][1][y,x]
  box=[round(cx-w0/2),round(cy-h0/2),round(cx+w0/2),round(cy+h0/2)]
  matches=[q['id'] for q in core['core'] if abs((q['box'][0]+q['box'][2])*.5-cx)<p*.43 and abs((q['box'][1]+q['box'][3])*.5-cy)<p*.38]
  kept.append(dict(rank=len(kept)+1,center=[round(cx,1),round(cy,1)],box_approx=box,score=round(float(s[y,x]),5),scores=[round(float(val[y,x]),5) for val in [score0,adjacent]],matches=matches))
 return dict(code=digest(__file__),jpeg=digest(jpeg),primary=obs['first'],pad=pad,decimation=dec,local_peaks=kept)
if __name__=='__main__':
 a=argparse.ArgumentParser()
 a.add_argument('jpeg',type=Path);a.add_argument('prediction_dir',type=Path);a.add_argument('output',type=Path)
 q=a.parse_args();z=retrieve(q.jpeg,q.prediction_dir)
 with q.output.open('x') as f:json.dump(z,f,default=serial,indent=1);f.write('\n')
 print(len(z['local_peaks']));print(*z['local_peaks'][:25],sep='\n')

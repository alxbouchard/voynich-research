import cv2 as cv
import numpy as np
import hashlib,sys,datetime
cv.setNumThreads(1)
import os
fn=os.path.join(os.environ['YALE'],'1006149.jpg')
im=cv.imread(fn)
g=cv.cvtColor(im,cv.COLOR_BGR2GRAY)
W,H=g.shape[1],g.shape[0]
def hsh(f):return hashlib.sha256(open(f,'rb').read()).hexdigest()
if __name__=='__main__':
 print(datetime.datetime.now(datetime.timezone.utc).isoformat(),hsh(fn),hsh(__file__))
 print('Versions',sys.version,cv.__version__,np.__version__,im.shape)
 print('BGR',np.percentile(im,[0,1,2,4,8,16,32,50,75,94,99,100],axis=(0,1)))
 for k in [11,21,41]:
  bg=cv.morphologyEx(g,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(k,k)))
  for t in [25,45,65]:
   mask=((bg>115)&(bg.astype('f')-g>t)).astype('uint8')
   n,l,s,c=cv.connectedComponentsWithStats(mask)
   s=s[1:];x,y,w,h,a=s.T
   good=(w>5)&(h>7)&(w<4*h)&(h<w*5)&(a>40)&(a<.82*w*h)
   b=np.round(2**np.arange(2,9,.25)).astype(int)
   print(k,t,'mask%, n, eligible',round(100*mask.mean(),2),n,good.sum(),'w,h,a pct',np.percentile(s[good,2:],[10,25,50,75,90],axis=0).astype(int).tolist(),'heights',np.histogram(h[good],b)[0].tolist())
 print(b)

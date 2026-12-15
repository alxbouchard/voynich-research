from probe import *
def blur(a,s):
 return cv.GaussianBlur(a,(0,0),s)
gf=blur(g,1.4)
bg=cv.morphologyEx(gf,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(33,33)))
ink=((bg>110)*(bg.astype('f')-gf))
if __name__=='__main__':
 print(datetime.datetime.now(datetime.timezone.utc).isoformat(),hsh(fn),hsh(__file__))
 for t in [20,30,40,50,60]:
  mask=(ink>t).astype('uint8')
  n,l,s,c=cv.connectedComponentsWithStats(mask)
  s=s[1:];x,y,w,h,a=s.T
  good=(w>5)&(h>7)&(w<5*h)&(h<w*5)&(a>40)&(a<.82*w*h)
  b=np.round(2**np.arange(2,9,.25)).astype(int)
  print(t,'mask%, n, eligible',round(100*mask.mean(),2),n,good.sum(),'w,h,a pct',np.percentile(s[good,2:],[10,25,50,75,90],axis=0).astype(int).tolist(),'heights',np.histogram(h[good],b)[0].tolist())
  good2=good&(h>=15)&(h<=80)&(w<=180)
  signal=mask.copy()*0;signal[:]=np.r_[False,good2][l]
  def ac(a):
   z=a.astype('f')
   q=np.fft.irfft(abs(np.fft.rfft(z-z.mean(axis=0),axis=0))**2,axis=0).mean(axis=1)
   q=q/q[0]
   p=np.nonzero((q[12:255]>q[11:254])&(q[12:255]>q[13:256]))[0]+12
   return [(int(i),round(float(q[i]),3)) for i in p[np.argsort(-q[p])[:6]]]
  print('px',signal.sum(),'vertical across text',ac(signal.sum(axis=1,keepdims=True)),'vertical across blocks',ac(signal[:,:2800].reshape(H,14,200).sum(axis=2)),'horizontal',ac(signal.T))
 print(b)

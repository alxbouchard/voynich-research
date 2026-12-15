"""No viewing. Whole page. First trial. Coordinates upper-left, intervals [lo,hi)."""
from probe2 import *
import math,json,os,time,itertools,pathlib,traceback
from pathlib import Path
T=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
out=Path('first_'+T)
out.mkdir()
manifest=dict(time=T,JPEG=hsh(fn),source={str(f):hsh(f) for f in sorted(Path('.').glob('*.py'))},versions=[sys.version,np.__version__,cv.__version__])
def save(name,z):
 (out/(name+'.json')).write_text(json.dumps(z,ensure_ascii=False,indent=1,default=lambda x:x.tolist()))
save('environment',manifest)
for f in sorted(Path('.').glob('*.py')):(out/f).write_bytes(f.read_bytes())
def comp():
 # Remove larger, very dark structures and dust, mildly connect thin strokes.
 m=cv.morphologyEx((ink>22).astype('uint8'),cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(3,3)))
 n,l,s,c=cv.connectedComponentsWithStats(m)
 x,y,w,h,a=s.T
 good=(w>2)&(h>4)&(w<210)&(h<105)&(a>22)&(w<6*h)&(h<7*w)&(a<.9*w*h)
 main=good&(h>=14)&(h<83)&(w>5)&(a>67)
 return l,s,c,good,main
def lines(l,s,c,good,main):
 x,y,w,h,a=s.T
 # Candidate row centers based on component bottom + ink centroid.
 core=main[l].astype('f')
 z=core.sum(axis=1)
 ac=np.fft.irfft(np.abs(np.fft.rfft(z-z.mean()))**2)
 pitch=int(np.argmax(ac[50:108])+50)
 b=np.clip(y+h-11,c[:,1]-7,c[:,1]+15)
 p=(a**.5)*np.minimum(1,37/(h+.1))
 remaining=main.copy()
 slopes=np.linspace(-.065,.065,27)
 def smooth(q):return cv.GaussianBlur(q[:,None],(1,57),sigmaX=9,sigmaY=9)[:,0]
 rows=[]
 for _ in range(90):
  ii=np.where(remaining)[0]
  if len(ii)<6:break
  best=(-1,0,0)
  for sl in slopes:
   r=np.clip(np.round(b[ii]-sl*(c[ii,0]-W/2)).astype(int),0,H-1)
   profile=smooth(np.bincount(r,weights=p[ii],minlength=H))
   j=int(np.argmax(profile));best=max(best,(profile[j],j,sl))
  score,y0,sl=best
  resid=b-(y0+sl*(c[:,0]-W/2))
  ids=np.where(remaining&(np.abs(resid)<pitch*.32))[0]
  if len(ids)<3:break
  remaining[ids]=False
  xc=c[ids,0]; cov=np.unique((xc//100).astype(int)).size
  if len(ids)<6 or np.ptp(xc)<pitch*2.5 or cov<3:continue
  # Reject mixtures of scattered blobs with no sustained horizontal density.
  n_near=np.sum(np.diff(np.sort(xc))<pitch*1.5)
  if n_near<len(ids)*.55:continue
  rows.append(dict(y0=y0,slope=sl,score=round(score,3),n=len(ids),span=[int(x[ids].min()),int((x+w)[ids].max())],ids=ids))
 rows.sort(key=lambda r:r['y0'])
 for k,r in enumerate(rows):r['id']='R%02d'%(k+1)
 # Nearest line assignment, using the same support estimate.
 R=np.array([b-r['y0']-r['slope']*(c[:,0]-W/2) for r in rows])
 assigned=np.argmin(abs(R),axis=0)
 assigned[(np.min(abs(R),axis=0)>pitch*.39)|~good]=-1
 return pitch,rows,assigned
def group_rows(pitch,l,s,c,good,main,rows,assigned):
 groups=[]
 for nr,r in enumerate(rows):
  ids=np.where(assigned==nr)[0]
  if not len(ids):continue
  x,y,w,h,a=s.T
  mask=(assigned[l]==nr).astype('uint8')
  # Exclude tenuous fringes at group boundaries.
  m=np.flatnonzero(mask.sum(axis=0)>1)
  if not len(m):continue
  candidates={}
  for gap in [6,9,12,15,19,24,30]:
   chunks=np.split(m,np.flatnonzero(np.diff(m)>gap)+1)
   for chunk in chunks:
    x0,x1=chunk[0],chunk[-1]+1
    if x1-x0<.67*pitch or x1-x0>5*pitch:continue
    candidates.setdefault((x0,x1),[]).append(gap)
  for (x0,x1),cuts in sorted(candidates.items()):
   Y,X=np.where(mask[:,x0:x1])
   if len(Y)<260:continue
   y0,y1=Y.min(),Y.max()+1
   if y1-y0>pitch*1.55 or y1-y0<pitch*.18:continue
   groups.append(dict(id='B%04d'%(len(groups)+1),row=r['id'],box=[x0,y0,x1,y1],cuts=cuts,area=len(Y),w=x1-x0,h=y1-y0))
 return groups
def descriptor(g,assigned,l,rows):
 x0,y0,x1,y1=g['box'];ri=int(g['row'][1:])-1
 m=(assigned[l[y0:y1,x0:x1]]==ri).astype('f')
 # Preserve ascenders and descenders relative to an estimated core.
 Y,X=np.where(m)
 mid=np.median(Y)
 hist=np.bincount(Y,minlength=m.shape[0]).astype('f')
 center=cv.GaussianBlur(hist[:,None],(1,37),sigmaX=7,sigmaY=7)[:,0].argmax()
 mid=.5*(mid+center)
 a=np.zeros((112,m.shape[1]+16),'f');off=round(67-mid)
 sy=max(0,-off);ey=min(len(m),112-off)
 a[off+sy:off+ey,8:-8]=m[sy:ey]
 v=[]
 for sigma in [2.4,5]:
  j=blur(a,sigma)
  j=cv.resize(j,(72,36),interpolation=cv.INTER_AREA)
  j=j-.7*j.mean(axis=1,keepdims=True)
  v.append((j/(np.linalg.norm(j)+1e-6)).ravel())
 # A height-normalized view as a secondary descriptor.
 j=cv.resize(blur(np.pad(m,4),2.4),(72,28),interpolation=cv.INTER_AREA)
 j=j-.7*j.mean(axis=1,keepdims=True)
 v.append((j/(np.linalg.norm(j)+1e-6)).ravel())
 return np.concatenate(v)/np.sqrt(3.)
def compare(groups,rows,assigned,l,pitch):
 if not groups:return [],[]
 D=np.stack([descriptor(g,assigned,l,rows) for g in groups])
 sim=(D@D.T)
 wh=np.array([[g['w'],g['h']] for g in groups])
 ratio=np.abs(np.log(wh[:,None]/wh[None,:]))
 sim=sim-.23*ratio[:,:,0]-.17*ratio[:,:,1]
 pairs=[];families=[]
 for i,g in enumerate(groups):
  x,y,u,v=g['box']
  for j,h in enumerate(groups):
   if j<=i or h['row']!=g['row'] or h['box'][0]<u:continue
   common=set(h['cuts'])&set(g['cuts'])
   if not common:continue
   score=sim[i,j]
   if score<.15:continue
   width=(g['w']*h['w'])**.5
   rank=(score-.26)*(width/pitch)**.43*(1+.04*len(common))*(1+.08*(h['box'][0]-u<pitch))
   pairs.append(dict(ids=[g['id'],h['id']],row=g['row'],boxes=[g['box'],h['box']],sim=round(score,5),rank=round(rank,5),shared_cuts=sorted(common)))
  for cut in g['cuts']:
   # Greedy complete-link clustering, homogeneous row & boundary convention.
   ids=[i]
   for j in np.argsort(-sim[i]):
    h=groups[j]
    if j==i or h['row']!=g['row'] or cut not in h['cuts'] or sim[i,j]<.49:continue
    if min(sim[j,k] for k in ids)>.42:ids.append(int(j))
   if len(ids)<3:continue
   ids.sort()
   scores=[sim[j,k] for j,k in itertools.combinations(ids,2)]
   width=np.mean(wh[ids,0])
   rank=(np.mean(scores)-.26)*(width/pitch)**.43*(len(ids)-1)**.62
   families.append(dict(ids=[groups[j]['id'] for j in ids],row=g['row'],boxes=[groups[j]['box'] for j in ids],cut=cut,sim_min=round(min(scores),5),sim_avg=round(np.mean(scores),5),rank=round(rank,5)))
 def unique(z):
  return sorted({tuple(q['ids']):q for q in z}.values(),key=lambda a:-a['rank'])
 return unique(pairs),unique(families)
try:
 l,s,c,good,main=comp()
 pitch,rows,assigned=lines(l,s,c,good,main)
 print('PITCH',pitch,'N',len(rows))
 save('rows',rows)
 print([(r['id'],r['y0'],r['n'],r['span']) for r in rows])
 groups=group_rows(pitch,l,s,c,good,main,rows,assigned)
 save('groups',groups)
 pairs,families=compare(groups,rows,assigned,l,pitch)
 save('pairs',pairs);save('families',families)
 print('N',len(groups),len(pairs),len(families))
 print('TOP FAMILIES',json.dumps(families[:10],default=lambda x:x.tolist(),indent=None))
 print('TOP PAIRS',json.dumps(pairs[:12],default=lambda x:x.tolist(),indent=None))
except Exception:
 (out/'error.log').write_text(traceback.format_exc())
 raise
finally:
 checks=''.join('%s  %s\n'%(hsh(f),f.name) for f in sorted(out.glob('*')))
 (out/'SHA256SUMS').write_text(checks)
 print(out,hsh(out/'SHA256SUMS'))

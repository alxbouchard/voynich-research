#!/usr/bin/env python3
"""Localisation aveugle des ressemblances horizontales, essai de transfert.
Voir PROTOCOLE.md pour les hypothèses. Entrée = un JPEG. Sortie = un dossier neuf.
Aucun affichage, aucun téléchargement, aucune transcription. Dépendances numpy, opencv.
"""
import sys,os,time,datetime,hashlib,json,itertools,math,traceback,shutil,argparse
from pathlib import Path
import cv2 as cv
import numpy as np
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
VERSION='transfer-1.1'
SEED=718241
CUTS=(.14,.18,.22,.26,.32)
def digest(p):
 return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def serial(j):
 if isinstance(j,np.ndarray):return j.tolist()
 if isinstance(j,np.generic):return j.item()
 raise TypeError(str(type(j)))
def save(out,path,j):
 (out/path).write_text(json.dumps(j,ensure_ascii=False,allow_nan=False,indent=1,default=serial)+'\n')
def blur(x,s):
 return cv.GaussianBlur(x,(0,0),s)
def odd(x):
 return 2*round(x/2)+1
def detect(g,level=22.):
 H,W=g.shape
 # Local black top-hat on smoothed image. Nominal scale is a fraction of page HEIGHT.
 p0=np.clip(H/49,24,200)
 gf=blur(g,.018*p0)
 sz=odd(.416*p0)
 bg=cv.morphologyEx(gf,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(sz,sz)))
 m=((bg>110)&(cv.subtract(bg,gf)>level)).astype('uint8')
 sz=odd(.026*p0)
 m=cv.morphologyEx(m,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(sz,sz)))
 del gf,bg
 n,L,s,c=cv.connectedComponentsWithStats(m)
 x,y,w,h,a=s.T
 keep=(w>.037*p0)&(h>.05*p0)&(w<3.6*p0)&(h<1.45*p0)&(a>.004*p0*p0)&(w<7*h)&(h<8*w)&(a<.94*w*h)
 main=keep&(h>.17*p0)&(h<1.15*p0)&(w>.064*p0)&(a>.011*p0*p0)
 # Estimate pitch from unlabelled scan by autocorrelation of eligible ink.
 z=main[L].sum(axis=1).astype('f')
 z=z-z.mean()
 ac=np.fft.irfft(np.abs(np.fft.rfft(z))**2,n=H)
 ac=ac/max(1e-12,ac[0])
 lo,hi=max(2,round(.65*p0)),min(H-2,round(1.42*p0))
 peaks=[(ac[k]-.5*(ac[round(.67*k)]+ac[min(H-1,round(1.33*k))]),k) for k in range(lo,hi) if ac[k]>ac[k-1] and ac[k]>=ac[k+1]]
 relief,pk=max(peaks,default=(0,round(p0)))
 p=int(pk if relief>.035 else round(p0))
 meta=dict(shape=[H,W],initial_pitch=float(p0),pitch=p,autocorr_relief=round(float(relief),5),pitch_source='autocorrelation' if relief>.035 else 'nominal_height',threshold=level,eligible_components=main.sum())
 # Per-component estimate of body center. The clipped lower edge works even for ascenders.
 b=np.clip(y+h-.148*p,c[:,1]-.09*p,c[:,1]+.25*p)
 weights=np.sqrt(a)*np.minimum(1.,.49*p/(h+.1))
 remaining=main.copy()
 slopes=np.linspace(-.08,.08,33)
 rows=[]
 for it in range(min(140,round(2*H/p)+6)):
  ii=np.where(remaining)[0]
  if len(ii)<6:break
  best=(-1,0,0)
  for sl in slopes:
   r=np.clip(np.rint(b[ii]-sl*(c[ii,0]-W/2)).astype(int),0,H-1)
   profile=cv.GaussianBlur(np.bincount(r,weights=weights[ii],minlength=H)[:,None],(1,odd(.75*p)),sigmaX=.116*p,sigmaY=.116*p)[:,0]
   j=int(np.argmax(profile));best=max(best,(float(profile[j]),j,float(sl)))
  score,y0,sl=best
  ids=ii[abs(b[ii]-y0-sl*(c[ii,0]-W/2))<.32*p]
  if len(ids)<3:break
  remaining[ids]=False
  ids=ids[np.argsort(c[ids,0])]
  gaps=np.diff(c[ids,0]);near=np.sum(gaps<1.4*p)
  tight=abs(b[ids]-y0-sl*(c[ids,0]-W/2))<.17*p
  # Isolated points cannot create their own line or move its endpoints.
  pieces=np.split(ids,np.where(gaps>1.8*p)[0]+1)
  runs=[q for q in pieces if len(q)>=3]
  active=np.concatenate(runs) if runs else np.array([],int)
  cov=len(np.unique(np.floor(c[active,0]/p)))
  metric=score*min(1.,len(active)/max(len(ids),1))*min(1.,cov/5)*min(1.,tight.mean()/.64)
  rows.append(dict(y_at_center=y0,slope=round(sl,4),support=round(metric,4),peak=round(score,4),count=len(ids),active=len(active),coverage=cov,segments=[[int(x[q].min()),int((x+w)[q].max())] for q in runs]))
 rows.sort(key=lambda r:r['y_at_center'])
 # Line acceptance depends on its own evidence and stronger lines on that page.
 ref=np.median(sorted([r['support'] for r in rows],reverse=True)[:4]) if rows else 0.
 lim=max(3.4,.38*ref)
 meta['row_min_support']=round(lim,4)
 accepted=[]
 for r in rows:
  r['accepted']=bool(r['support']>=lim and r['active']>=6 and r['coverage']>=4)
  if r['accepted']:
   r['id']='L%02d'%(len(accepted)+1)
   accepted.append(r)
 # Reconsider all components after low-confidence rows are gone.
 labels=np.full(n,-1,int)
 if accepted:
  d=np.stack([b-r['y_at_center']-r['slope']*(c[:,0]-W/2) for r in accepted])
  closest=np.argmin(abs(d),axis=0)
  dd=np.min(abs(d),axis=0)
  for i,r in enumerate(accepted):
   near=np.zeros(n,bool)
   for lo,hi in r['segments']:near|=(c[:,0]>lo-1.45*p)&(c[:,0]<hi+1.45*p)
   k=keep&near&(closest==i)&(dd<=p*.42)
   labels[k]=i
   r['assigned']=k.sum()
 return meta,rows,accepted,L,labels,s
def candidates(meta,rows,L,labels,s):
 p=meta['pitch']; x,y,w,h,a=s.T
 groups=[]; cuts=[round(v*p) for v in CUTS]
 for i,r in enumerate(rows):
  J=np.where(labels==i)[0]
  if not len(J):continue
  lo,hi=y[J].min(),max(y[J]+h[J]);left,right=x[J].min(),max(x[J]+w[J])
  m=(labels[L[lo:hi,left:right]]==i).astype('uint8')
  occupied=np.flatnonzero(m.sum(axis=0)>max(1,round(p*.015)))
  if len(occupied)<2:continue
  # Candidate intervals must be stable foreground runs for at least one prescribed gap.
  candidate={}
  for cut in cuts:
   chunks=np.split(occupied,np.flatnonzero(np.diff(occupied)>cut)+1)
   for j,part in enumerate(chunks):
    x0,x1=part[0],part[-1]+1
    if x1-x0<.68*p or x1-x0>4.6*p:continue
    exterior=[int(x0-chunks[j-1][-1]-1) if j else None,int(chunks[j+1][0]-x1) if j+1<len(chunks) else None]
    q=candidate.setdefault((x0,x1),dict(cuts=[],exterior_px=exterior,max_internal_px=int(max(np.diff(part),default=1)-1)))
    q['cuts'].append(cut)
  for (x0,x1),info in sorted(candidate.items()):
   v=m[:,x0:x1];Y,X=np.nonzero(v)
   if len(Y)<.047*p*p:continue
   y0,y1=Y.min(),Y.max()+1
   if y1-y0>1.57*p or y1-y0<.18*p:continue
   v=v[y0:y1].copy()
   # Report geometry at a scale independent of image dimensions.
   ids=np.where((labels==i)&(x+w>x0+left)&(x<x1+left))[0]
   b=[x0+left,y0+lo,x1+left,y1+lo]
   q=dict(id='G%04d'%(len(groups)+1),line=r['id'],box=b,width=x1-x0,height=y1-y0,area=len(Y),components=len(ids),**info)
   q['confidence_boundary']=round(min((min(z if z is not None else .45*p for z in q['exterior_px'])-q['max_internal_px'])/(.25*p),1),4)
   q['_v']=v
   groups.append(q)
 return groups
def unit(a):
 return a.ravel()/(np.linalg.norm(a)+1e-8)
def describe(q,p):
 m=q['_v'].astype('f')
 Y,X=np.where(m)
 h,w=m.shape
 # Weighted body center. Holes can open or close with a single pale pixel, so are reported separately.
 hist=m.sum(axis=1)
 peak=int(cv.GaussianBlur(hist[:,None],(1,odd(.53*p)),sigmaX=.10*p,sigmaY=.10*p)[:,0].argmax())
 mid=round(float(.56*np.median(Y)+.44*peak))
 q['body_y']=q['box'][1]+mid
 holes=cv.connectedComponentsWithStats((1-np.pad(m,2)).astype('uint8'),connectivity=4)
 q['holes']=[dict(center=[round(ct[0]-2+q['box'][0],1),round(ct[1]-2+q['box'][1],1)],area=int(st[4])) for st,ct in zip(holes[2][2:],holes[3][2:]) if st[4]>.0034*p*p]
 q['bands']=[]
 for i in range(4):
  a,b=round(w*i/4),round(w*(i+1)/4)
  yy,xx=np.where(m[:,a:b])
  if len(yy):q['bands'].append(dict(up=mid-yy.min(),down=yy.max()+1-mid,area=len(yy)))
  else:q['bands'].append(dict(up=0,down=0,area=0))
 # Preserve the vertical scale, normalize horizontal extent, tolerate small distortions.
 hh=round(1.8*p);off=round(1.02*p)-mid;pad=round(.08*p)
 a=np.zeros((hh,w+2*pad),'f')
 u=max(0,-off);v=min(h,hh-off)
 a[off+u:off+v,pad:pad+w]=m[u:v]
 feats=[]
 for sigma,weight in [(.033,.29),(.068,.25)]:
  b=cv.resize(blur(a,sigma*p),(66,42),interpolation=cv.INTER_AREA)
  feats.append(unit(b-.68*b.mean(axis=1,keepdims=True))*math.sqrt(weight))
 b=cv.resize(blur(np.pad(m,max(2,round(.05*p))),.033*p),(66,28),interpolation=cv.INTER_AREA)
 feats.append(unit(b-.68*b.mean(axis=1,keepdims=True))*math.sqrt(.20))
 # Undirected local gradient moments, insensitive to polarity.
 b=blur(a,.022*p)
 dx=cv.Sobel(b,cv.CV_32F,1,0);dy=cv.Sobel(b,cv.CV_32F,0,1)
 mag=np.sqrt(dx*dx+dy*dy)+1.e-5
 orientation=np.stack([(dx*dx-dy*dy)/mag,2*dx*dy/mag],axis=2)
 v=cv.resize(blur(orientation,.043*p),(30,22),interpolation=cv.INTER_AREA)
 feats.append(unit(v)*math.sqrt(.14))
 # Sparse high/low extensions relative to the local center.
 yy=np.arange(hh)[:,None]-round(1.02*p)
 b=blur(a*np.clip((np.abs(yy)-.12*p)/(.18*p),0,1).astype('f'),.061*p)
 v=cv.resize(b,(36,24),interpolation=cv.INTER_AREA)
 feats.append(unit(v)*math.sqrt(.12))
 return np.concatenate(feats).astype('f')
def similarity(groups,p):
 if not groups:return np.zeros((0,0))
 d=np.stack([describe(q,p) for q in groups])
 if not np.isfinite(d).all():raise ValueError('Non-finite descriptors')
 sim=cv.gemm(d,d,1,None,0,flags=cv.GEMM_2_T)
 if not np.isfinite(sim).all():raise ValueError('Non-finite similarities')
 del d
 wh=np.array([[q['width'],q['height']] for q in groups],dtype='f')
 for j,penalty in enumerate([.21,.13]):
  a=np.log(wh[:,j]);sim-=penalty*abs(a[:,None]-a[None,:])
 return sim
def classify(groups,S,p,rows):
 n=len(groups);L=np.array([int(q['line'][1:]) for q in groups])
 w=np.array([q['width'] for q in groups])/p
 stab=np.array([len(q['cuts'])/len(CUTS) for q in groups])
 bound=np.array([q['confidence_boundary'] for q in groups])
 conf=.78+.10*stab+.12*bound
 # Tests are performed on entire groups at one fixed gap at a time.
 # No external labels. Similarity reference uses all comparable pairs independent of their row labels.
 cuts=sorted(set(k for q in groups for k in q['cuts']))
 if n<2:return [],[],None
 cross=[]
 for k in cuts:
  idx=np.array([i for i,q in enumerate(groups) if k in q['cuts']],int)
  a,b=np.triu_indices(len(idx),1);a,b=idx[a],idx[b]
  near=(np.abs(np.log(w[a]/w[b]))<.34)
  cross.extend(S[a[near],b[near]].tolist())
 # Too few cross-line groups make thresholds less stable. Keep a fixed minimum.
 floor=max(.42,float(np.quantile(cross,.925)) if len(cross)>80 else .48)
 strict=max(.52,float(np.quantile(cross,.975)) if len(cross)>80 else .58)
 cal=dict(comparable_pairs_per_cut_summed=len(cross),quantile_levels=[.5,.75,.9,.925,.95,.975,.99,.995,.999],quantile_values=np.round(np.quantile(cross,[.5,.75,.9,.925,.95,.975,.99,.995,.999]),5) if cross else [],floor=floor,strict=strict)
 # Single primary prediction = best same-line anchor pair. Additional instances are secondary.
 A,B=np.triu_indices(n,1);ok=S[A,B]>=floor;A,B=A[ok],B[ok]
 edges=np.maximum(S[A,B]-.29,0)*(w[A]*w[B])**.215*np.sqrt(conf[A]*conf[B])
 fam={};cut_meta=[]
 for k in cuts:
  eligible=np.array([k in q['cuts'] for q in groups],bool)
  ix=np.where(eligible[A]&eligible[B])[0]
  aa,bb=A[ix],B[ix]
  cut_meta.append((k,np.where(eligible)[0],aa,bb,edges[ix]))
  for j in ix[L[aa]==L[bb]]:
   a,b=A[j],B[j]
   if (a,b) not in fam:
    fam[(a,b)]=dict(line=groups[a]['line'],ids=[groups[z]['id'] for z in (a,b)],boxes=[groups[z]['box'] for z in (a,b)],similarity=round(float(S[a,b]),6),score=round(float(edges[j]),7),cuts=[])
   fam[(a,b)]['cuts'].append(k)
 result=sorted(fam.values(),key=lambda r:(-r['score'],r['line'],r['ids']))
 return result,cut_meta,cal
def expand(pred,groups,S,p,cal):
 if not pred:return None
 a,b=[int(u[1:])-1 for u in pred['ids']]
 k=min(pred['cuts'],key=lambda k:(abs(k-.22*p),k))
 strict=cal['strict'];core=[];fringe=[]
 def add(j,q):
  return dict(id=q['id'],line=q['line'],box=q['box'],similarities=[round(float(v),6) for v in [S[a,j],S[b,j]]])
 strong=S[a,b]>=strict
 for j,q in enumerate(groups):
  if k not in q['cuts']:continue
  lo=min(S[a,j],S[b,j])
  if j in (a,b) or (strong and lo>=strict):core.append(add(j,q))
  elif lo>=cal['floor']:fringe.append(add(j,q))
 lines=sorted({v['line'] for v in core})
 counts={r:sum(v['line']==r for v in core) for r in lines}
 ids=[int(v['id'][1:])-1 for v in core]
 sims=[float(S[i,j]) for i,j in itertools.combinations(ids,2)]
 return dict(anchor=pred['ids'],cut=k,anchor_meets_strict=bool(strong),threshold=strict,rule='Each extension must match both anchors at threshold, independently of the others',core=core,n=len(core),line_counts=counts,lines_with_multiple=sum(n>=2 for n in counts.values()),min_pairwise=round(min(sims),6),median_pairwise=round(float(np.median(sims)),6),fringe_excluded=fringe)
def reduced(q):
 return {k:v for k,v in q.items() if not k.startswith('_')}
def run(jpeg,out,level=22.):
 t=time.perf_counter()
 g=cv.imread(str(jpeg),cv.IMREAD_GRAYSCALE | cv.IMREAD_IGNORE_ORIENTATION)
 if g is None:raise ValueError('Échec lecture JPEG')
 meta,rr,rows,L,labels,s=detect(g,level)
 groups=candidates(meta,rows,L,labels,s)
 del L,g
 S=similarity(groups,meta['pitch'])
 fam,cm,cal=classify(groups,S,meta['pitch'],rows)
 save(out,'lines.json',rr);save(out,'groups.json',[reduced(q) for q in groups]);save(out,'ranked.json',fam)
 np.save(out/'similarity.npy',S,allow_pickle=False)
 pred=fam[0] if fam else None
 save(out,'extension.json',expand(pred,groups,S,meta['pitch'],cal))
 first=dict(version=VERSION,jpeg_sha256=digest(jpeg),source_sha256=digest(__file__),coordinates='[x0,y0,x1,y1), origin top left, raw pixels',metadata=meta,lines=len(rows),candidates=len(groups),calibration=cal,first=pred)
 save(out,'first.json',first)
 print(json.dumps(first,ensure_ascii=False,default=serial))
 return time.perf_counter()-t
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('jpeg',type=Path);parser.add_argument('output',type=Path)
 a=parser.parse_args()
 out=a.output
 out.mkdir(parents=True,exist_ok=False)
 shutil.copyfile(__file__,out/'recurrence.py')
 meta=dict(time_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),version=VERSION,jpeg=a.jpeg.name,jpeg_sha256=digest(a.jpeg),numpy=np.__version__,opencv=cv.__version__,python=sys.version)
 try:
  meta['runtime_seconds']=round(run(a.jpeg,out),3)
 except Exception:
  (out/'error.log').write_text(traceback.format_exc())
  raise
 finally:
  save(out,'environment.json',meta)
  (out/'SHA256SUMS').write_text(''.join('%s  %s\n'%(digest(f),f.name) for f in sorted(out.iterdir()) if f.is_file()))
if __name__=='__main__':main()

"""Sensitivity to threshold around 22. Secondary only. Read a single scan; no image output."""
from recurrence import *
import resource
def iou(a,b):
 x,y,u,v=a;X,Y,U,V=b
 A=max(0,min(u,U)-max(x,X))*max(0,min(v,V)-max(y,Y))
 return A/((u-x)*(v-y)+(U-X)*(V-Y)-A)
def eval_one(im,level,ref):
 t=time.perf_counter()
 meta,rr,rows,L,labels,s=detect(im,level)
 groups=candidates(meta,rows,L,labels,s);del L
 S=similarity(groups,meta['pitch'])
 fam,cm,cal=classify(groups,S,meta['pitch'],rows)
 pred=fam[0] if fam else None
 ext=expand(pred,groups,S,meta['pitch'],cal)
 boxes=[v['box'] for v in ext['core']] if ext else []
 shared=[max([iou(r,k) for k in boxes]+[0.]) for r in ref]
 matches=[]
 for r in ref:
  overlap,g=max([(iou(r,q['box']),i) for i,q in enumerate(groups)],default=(0,-1))
  if overlap<.60:matches.append(None)
  else:
   q=groups[g]
   matches.append(dict(id=q['id'],iou=round(overlap,4),line=q['line'],box=q['box'],area=q['area'],bands=q['bands'],components=q['components'],holes=q['holes'],cuts=q['cuts']))
 return dict(threshold=level,pitch=meta['pitch'],lines=len(rows),candidates=len(groups),primary=pred,extension=ext,replicated_at_60pct=sum(x>=.6 for x in shared),extension_iou=np.round(shared,3),best_position_match=matches,duration=round(time.perf_counter()-t,3),maxrss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':
 a=argparse.ArgumentParser()
 a.add_argument('jpeg',type=Path);a.add_argument('prediction_dir',type=Path);a.add_argument('output',type=Path)
 args=a.parse_args()
 orig=json.loads((args.prediction_dir/'first.json').read_text())
 assert digest(args.jpeg)==orig['jpeg_sha256']
 ref=[v['box'] for v in json.loads((args.prediction_dir/'extension.json').read_text())['core']]
 im=cv.imread(str(args.jpeg),cv.IMREAD_GRAYSCALE | cv.IMREAD_IGNORE_ORIENTATION)
 result=[]
 for level in [22,20,24,18,26,16,28,14,30]:
  v=eval_one(im,level,ref)
  result.append(v)
  print(level,v['pitch'],v['lines'],v['candidates'],v['primary']['boxes'] if v['primary'] else None,v['extension']['line_counts'] if v['extension'] else None, v['replicated_at_60pct'], v['extension_iou'],v['duration'],v['maxrss'],flush=True)
 with args.output.open('x') as f:json.dump(dict(code=digest(__file__),transfer=orig['source_sha256'],jpeg=orig['jpeg_sha256'],reference=ref,results=result),f,default=serial,indent=1);f.write('\n')

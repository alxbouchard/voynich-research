"""Diagnostic empirique optionnel sur une sortie de recurrence.py version 1.1."""
import argparse,json,pathlib,itertools,datetime,hashlib,sys,time
import numpy as np
from recurrence import digest,serial,classify,SEED,VERSION
def read(root,f):return json.loads((root/f).read_text())
def shuffled(labels,bins,rep,rng):
 out=np.tile(labels,(rep,1))
 for k in np.unique(bins):
  ii=np.flatnonzero(bins==k)
  out[:,ii]=rng.permuted(out[:,ii],axis=1)
 return out
def atleast(n,R):
 # Number of distinct row identifiers occurring at least twice.
 Y=np.sort(R,axis=1)
 J=Y[:,1:]==Y[:,:-1]
 J[:,1:] &= Y[:,1:-1]!=Y[:,:-2]
 return J.sum(axis=1)>=n
def test(root,rep):
 t0=time.perf_counter()
 obs=read(root,'first.json')
 if obs['version']!=VERSION:raise ValueError('version')
 if obs['source_sha256']!=digest(pathlib.Path(__file__).with_name('recurrence.py')):raise ValueError('changed code')
 fam=read(root,'extension.json');groups=read(root,'groups.json')
 S=np.load(root/'similarity.npy',allow_pickle=False)
 p=obs['metadata']['pitch']
 preds,cm,cal=classify(groups,S,p,[])
 if (preds[0] if preds else None)!=obs['first']:raise ValueError('primary not reproduced')
 if not preds:return {'abstained':True}
 observed=preds[0]['score']
 target=fam['lines_with_multiple']
 strict=cal['strict']
 results=[]
 labels=np.array([int(g['line'][1:]) for g in groups],dtype=np.int16)
 widths=np.array([g['width']/p for g in groups])
 for model in ['unrestricted','width_half_pitch']:
  detail=[]
  for cut,ids,A,B,score in cm:
   rng=np.random.default_rng(SEED+cut+(0 if model=='unrestricted' else 100000))
   mapping=np.full(len(groups),-1,int);mapping[ids]=np.arange(len(ids))
   ranks=np.flatnonzero(np.round(score,7)>=observed-1e-9)
   topA,topB=mapping[A[ranks]],mapping[B[ranks]]
   # Precompute every strong anchor irrespective of observed line membership.
   possible=[]
   for a,b in zip(A,B):
    if S[a,b]<strict:continue
    ext=ids[(S[a,ids]>=strict)&(S[b,ids]>=strict)]
    if len(ext)<2*target:continue
    possible.append((mapping[a],mapping[b],mapping[ext]))
   counts=np.zeros(2,int)
   bins=np.zeros(len(ids),int) if model=='unrestricted' else np.floor(widths[ids]*2).astype(int)
   for offset in range(0,rep,512):
    R=shuffled(labels[ids],bins,min(rep-offset,512),rng)
    counts[0]+=np.any(R[:,topA]==R[:,topB],axis=1).sum()
    found=np.zeros(len(R),bool)
    for a,b,c in possible:
     idx=np.flatnonzero((R[:,a]==R[:,b])&~found)
     if not len(idx):continue
     found[idx]=atleast(target,R[np.ix_(idx,c)])
    counts[1]+=found.sum()
   detail.append(dict(cut=cut,n=len(ids),n_pairs_as_strong=len(ranks),n_possible_families=len(possible),n_permutations=rep,pair_hits=counts[0],pair_fraction=(1+counts[0])/(1+rep),family_hits=counts[1],family_fraction=(1+counts[1])/(1+rep)))
  # For each cut the empirical chance is separate. Dependence among cuts is unknown.
  # The sum capped at 1 is provided as a conservative diagnostic only.
  results.append(dict(model=model,by_cut=detail,union_pair=min(1.,sum(m['pair_fraction'] for m in detail)),union_family=min(1.,sum(m['family_fraction'] for m in detail))))
 return dict(first_sha256=digest(root/'first.json'),code_sha256=digest(__file__),seed=SEED,observed_score=observed,observed_lines_with_multiple=target,chosen_cut=fam['cut'],strong_anchor=fam['anchor_meets_strict'],results=results,runtime=round(time.perf_counter()-t0,4))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('input',type=pathlib.Path);p.add_argument('output',type=pathlib.Path)
 p.add_argument('--rep',type=int,default=19999)
 a=p.parse_args();v=test(a.input,a.rep)
 with a.output.open('x') as f:json.dump(v,f,indent=1,ensure_ascii=False,default=serial);f.write('\n')
 print(json.dumps(v,default=serial))

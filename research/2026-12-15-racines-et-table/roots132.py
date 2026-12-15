"""Compare whole, discovery and additional sets, then blinded classifications."""
from data132 import *
def review():
    v=json.loads((H/'lecteurs.json').read_text())
    names=list(bins())
    ans=defaultdict(dict)
    for k in "ij":
        order=sorted(names,key=lambda s:hashlib.sha256(('roots132'+k+s).encode()).digest())
        for i,(p,b) in enumerate(zip(order,''.join(v[k]),strict=True)):
            assert b in 'NBA?'
            ans[p][k]=b
            ans[p][k+'_at']='%02d-%02d'%(1+i//12,1+i%12)
    return ans

def build():
    votes=review()
    ann=bins()
    cols={}
    for tr in ('IT','ZL'):
        cols[tr]=counts(tr)
    tags={r['page']:r for r in csv.DictReader((H.parent/'2026-12-15-encre-seule/inventory.csv').open())}
    ds=[]
    for r in base():
        p=r['page']
        vote=votes[p]
        r.update(oid=tags[p]['oid'],**vote)
        r['both']=vote['i'] if vote['i']==vote['j'] and vote['i'] in 'BN' else '?'
        for tr in cols:
            nw,den,val,nalpha,nch=cols[tr][p]
            r.update({tr+'_all':nw,tr+'_matched':den,tr+'_ch':val,tr+'_simple':nalpha,tr+'_initial':nch})
        ds.append(r)
    iv.write_csv(OUT/'pages.csv',ds)
    cols=sorted(ann[ds[0]['page']][1])
    for d in ds:
        for f in cols:
            v=ann[d['page']][1][f]
            d[f]=v if v in (0,1) else None
        for k in 'both i j'.split():
            d[k]={'B':1,'N':0}.get(d[k])
    return ds,cols

def rnd(x):return round(float(x),8)
def contrast(ds,feat,tag,modes=('block',),limit=49999):
    subset=[d for d in ds if d[feat]!=None and d['IT_matched'] and d['ZL_matched']]
    idx=np.array([d[feat] for d in subset])
    n=len(idx)
    if min(sum(idx),n-sum(idx))==0: return
    vals={}
    for tr in ['IT','ZL']:
        for field,nu,de in [('slots','ch','matched'),('initial','initial','simple')]:
            vals[tr,field]=np.array([d[tr+'_'+nu]/d[tr+'_'+de] for d in subset])
    sheet=np.array([d['sheet'] for d in subset])
    for mode in modes:
        rng=np.random.default_rng(seed('/'.join([feat,tag,mode])))
        group=np.array([dict(raw='',block=d['stratum'],quire=d['stratum']+d['quire'])[mode] for d in subset])
        if not list(balance(idx,None,group)): continue
        C=coeff(idx,group,limit,rng)
        all_scores=C@np.stack(list(vals.values())).T
        bins=sorted(set(sheet))
        M=rng.choice([-1.,1.],size=(limit,len(bins)))
        for col,((tr,meth),y) in enumerate(vals.items()):
            adj=y.copy()
            for z in set(group):
                adj[group==z]-=y[group==z].mean()
            score=all_scores[0,col]
            p=(np.abs(all_scores[:,col])>=abs(score)-1e-12).mean()
            contributions=np.array([np.sum((C[0]*adj)[sheet==z]) for z in bins])
            assert abs(sum(contributions)-score)<1e-10
            signs=(1+np.count_nonzero(M@contributions<=score+1e-12))/(limit+1)
            omit=[]
            for z in bins:
                take=sheet!=z
                if list(balance(idx[take],None,group[take])):
                    omit.append(coeff(idx[take],group[take],0,None)[0]@y[take])
            yield dict(sample=tag,trait=feat,control=mode,edition=tr,count=meth,yes=int(idx.sum()),no=int(n-idx.sum()),
                       yes_used=int(np.sum((idx==1)&(C[0]!=0))),no_used=int(np.sum((idx==0)&(C[0]!=0))),
                       mean_yes=rnd(y[idx==1].mean()),mean_no=rnd(y[idx==0].mean()),estimate=rnd(score),
                       shuffles=limit,p_two=rnd(p),bonf15_full=rnd(min(1,p*15)) if tag=='full' else '',
                       blocks=len(bins),undefined_omissions=len(bins)-len(omit),negative_p_sheet=rnd(signs),
                       omit_low=rnd(min(omit)),omit_high=rnd(max(omit)))
        del C,M
def main():
    ds,cols=build()
    old=[d for d in ds if d['batch']=='pilot']
    new=[d for d in ds if d['batch']=='extension']
    out={'extension_overlap':{k:sum(d[k] in {r[k] for r in old} for d in new) for k in ['folio','sheet']},
         'review':dict(Counter(str(d['i'])+' / '+str(d['j']) for d in ds)),
         'class':dict(Counter(d['stratum'] for d in new))}
    out['agreement']={}
    for k,j in [('i','j'),('i','root_bulbous'),('j','root_bulbous'),('both','root_bulbous')]:
        q=np.array([(r[k],r[j]) for r in ds if r[k]!=None and r[j]!=None])
        agr=float(np.mean(q[:,0]==q[:,1]))
        exp=float(np.prod(q.mean(axis=0))+np.prod(1-q.mean(axis=0)))
        out['agreement'][k+'-'+j]=dict(n=len(q),agree=int(np.sum(q[:,0]==q[:,1])),kappa=rnd((agr-exp)/(1-exp)),
                                     table={'%d/%d'%(a,b):c for (a,b),c in Counter(map(tuple,q)).items()})
    print(out,flush=True)
    iv.dump(OUT/'agreement.json',out)
    effects=[]
    keys=['root_bulbous','leaf_lobed']
    for name,sub in [('pilot',old),('extension',new),('full',ds)]:
        for f in (cols if name=='full' else keys):
            effects.extend(contrast(sub,f,name,('raw','block','quire') if f in keys else ('raw','block',)))
    for f in ['both','i','j']:
        effects.extend(contrast(ds,f,'blind',('raw','block','quire')))
    for name,sub in [('extra20',[d for d in new if d['IT_matched']>=20]),
                     ('extra_unshared',[d for d in new if d['folio'] not in {r['folio'] for r in old}]),
                     ('full_A1',[d for d in ds if d['stratum']=='1A']),
                     ('extra_A1',[d for d in new if d['stratum']=='1A'])]:
        for f in keys:
            effects.extend(contrast(sub,f,name))
    for tag,subset in [('visible',[d for d in ds if d['root_visible']==1]),
                        ('visible_extra',[d for d in new if d['root_visible']==1]),
                        ('same97',[d for d in ds if d['both']!=None]),
                        ('visible_same',[d for d in ds if d['root_visible']==1 and d['both']!=None])]:
        for f in ('root_bulbous','both'):
            effects.extend(contrast(subset,f,tag))
    iv.write_csv(OUT/'tests.csv',effects)
    key=[e for e in effects if e['trait'] in keys+['both','i','j'] and e['edition']=='IT' and e['count']=='slots']
    iv.write_csv(OUT/'priority.csv',key)
    for row in key:
        print(' '.join(str(row[f]) for f in 'sample trait control yes no estimate p_two negative_p_sheet omit_high'.split()))
if __name__=='__main__':main()

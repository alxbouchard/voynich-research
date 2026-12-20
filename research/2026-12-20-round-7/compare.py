"""Round 7. New blocked comparison of two views. No downloaded code is used."""
from pathlib import Path
from collections import Counter, defaultdict
import argparse, math, re, hashlib, csv, json, unicodedata, zipfile
import numpy as np
from itertools import pairwise

H={
 'metrics_paperv1.csv':'5c69fc545239bc0219064fcb5d7d8945df59e4c7365ac9296902c1d24b73c6a3',
 'metadata.csv':'0a7c0572a62cd51bf6a4057779a3a19e8e87fa66daad107235d0abd1e343c474',
 'gibberish_transcriptions.zip':'a4bfa58af956603ab6607227ad640e01cb695c7b492c6914488bd30f6d0aebbe',
 'voynichese.zip':'07992a9d51ab0b2d8c10554770e0b9405cdcfa952ca4e9542868c146c7a4c5bc',
 'meaningful.zip':'684edcf2a4e6abe08ce85b147c38d0e0dc5d48bd4d56cf81276c1251444342bd'
}
def required(p):
    if hashlib.sha256(p.read_bytes()).hexdigest()!=H[p.name]:raise ValueError(p.name)
def table(p,rows):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def rd(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def groups(k):
    if k.startswith('wordlen_'):return 'length'
    if k.startswith(('wordunique_','wordchange_','worddist_')) or k in ('unique_words','zipf'):return 'lexicon'
    if k.startswith('charbias_words_'):return 'inside'
    if k.startswith(('wordbias_','charbias_')):return 'position'
    if k.startswith(('repeated_','tripled_')) or k=='flipped_pairs':return 'repetition'
    if k.startswith(('chardist_','ngramdist_')) or k in ('unique_chars','unique_ngrams'):return 'inventory'
    if k in ('entropy','compression'):return 'information'
    raise ValueError(k)
def features(words):
    assert len(words)==160
    lens=np.array([len(w) for w in words],dtype=float)
    l,r=lens[:-1],lens[1:]
    rho=np.corrcoef(l,r)[0,1] if np.std(l)*np.std(r)>0 else 0.
    wt=Counter(words)
    ch=Counter(''.join(words))
    bg=Counter(x for w in words for x in pairwise(w))
    first,last=Counter(w[0] for w in words),Counter(w[-1] for w in words)
    def tv(a,b):return sum(abs(a[k]/a.total()-b[k]/b.total())for k in sorted(ch))/2
    return {
    'length.mean':float(np.mean(lens)), 'length.sd':float(np.std(lens)), 'length.rho':float(rho),
    'lexicon.types':len(wt)/160,'lexicon.hapax':sum(t==1 for t in wt.values())/len(wt),'lexicon.max':max(wt.values())/160,
    'inventory.signs':len(ch),'inventory.H':-sum((v/ch.total())*math.log2(v/ch.total()) for v in ch.values()),'inventory.pairs':len(bg)/max(1,bg.total()),
    'position.first_last':tv(first,last),'position.first_all':tv(first,ch),'position.last_all':tv(last,ch),
    'repetition.words':sum(x==y for x,y in pairwise(words))/159,
    'repetition.signs':sum(n for (x,y),n in bg.items() if x==y)/max(1,bg.total()),
    'repetition.first':sum(x[0]==y[0]for x,y in pairwise(words))/159}
def raw(p,doc):
    found={}
    for name in ('meaningful.zip','gibberish_transcriptions.zip','voynichese.zip'):
        with zipfile.ZipFile(p/name) as z:
            assert sum(x.file_size for x in z.infolist())<50000000
            for x in z.infolist():
                k=Path(x.filename).stem
                if k not in doc:continue
                assert k not in found and 0<x.file_size<6000000
                t=unicodedata.normalize('NFC',z.read(x).decode('utf-8-sig').lower())
                words=[''.join(c for c in w if c.isalpha())for w in t.split()]
                words=[w for w in words if w]
                n=len(words)
                doc[k]['usable_tokens']=n
                if n<160:continue
                i=(n-160)//2
                found[k]=features(words[i:i+160])
    return found
def rowmeta(k,cohorts):
    a=k.split(' - ')
    c={'Gibberish':'G','Voynichese':'V','Modern':'N','Historical':'N','Conlangs':'C'}[a[0]]
    lang=cohorts[k] if c=='G' else 'Voynich' if c=='V' else a[1].split(' (')[0]
    if lang=='Anglo-Saxon':lang='English'
    source=(('NT' if ' - NT' in k else a[-1]) if c in ('N','C') else k)
    probe=(lang=='Experimenter'or '(Abbreviated)' in k)
    return dict(document=k,kind=c,block=lang,source=source,role='unknown' if c=='V' else 'probe' if probe else 'reference',usable_tokens='missing')
def rank(train,test):
    # The immutable input matrices must be finite.
    assert np.isfinite(train).all() and np.isfinite(test).all()
    T=np.sort(train,axis=0)
    def r(x):
        return np.array([(np.searchsorted(c,v,'left')+np.searchsorted(c,v,'right'))/(2.*len(c)) for c,v in zip(T.T,x.T)]).T
    return r(train),r(test)
def run(X,doc,task,view,output,use=None,unknown=False):
    # code 0 vs 1. Block exclusions depend on document identities, not scores.
    labels={'A1':{'G':0,'N':1,'C':1},'A2':{'N':0,'C':1}}[task]
    names=['G','K'] if task=='A1' else ['N','C']
    ref=[k for k,m in doc.items() if k in X and m['role']=='reference' and m['kind'] in labels and (use is None or k in use)]
    probes=[k for k,m in doc.items() if k in X and m['role']=='probe' and m['kind'] in labels and (use is None or k in use)]
    targets=[k for k,m in doc.items() if m['kind']=='V' and k in X]
    tests=targets if unknown else ref+probes
    cols=list(X[ref[0]])
    fam=defaultdict(list)
    for j,k in enumerate(cols):fam[groups(k) if '.' not in k else k.split('.')[0]].append(j)
    idx=sorted(fam)
    mf=np.zeros((len(idx),len(cols)))
    for i,f in enumerate(idx):mf[i,fam[f]]=1./len(fam[f])
    def mat(lst):return np.array([[X[k][c] for c in cols] for k in lst],float)
    y=np.array([labels[doc[k]['kind']] for k in ref],dtype=np.int8)
    rng=np.random.default_rng(20712026)
    P=np.vstack([y]+[rng.permutation(y)for _ in range(199 if not unknown else 0)])
    tr=mat(ref)
    blocks=defaultdict(list)
    for k in tests:
        pos=tuple(i for i,r in enumerate(ref)if doc[r]['block']!=doc[k]['block'] and doc[r]['source']!=doc[k]['source'])
        assert len(pos)>0 and all(ref[i]!=k for i in pos)
        blocks[pos].append(k)
    def assign(a):return np.where(np.abs(a)<1e-12,.5,(a>0)*1.)
    allscore=np.zeros((len(P),len(ref)))
    logs={}
    excluded=0
    for pos,keys in blocks.items():
        a,t=rank(tr[list(pos)],mat(keys))
        z=P[:,list(pos)]
        median=[]
        for lab in (0,1):
            # exact training medians for both the real and permuted memberships
            mat3=np.where(z[:,:,None]==lab,a[None,:,:],np.inf)
            m=(z==lab).sum(axis=1)
            assert m.min()>0
            take=np.arange(len(P))
            mat3.sort(axis=1)
            median.append((mat3[take,(m-1)//2]+mat3[take,m//2])/2)
        for j,k in enumerate(keys):
            dist=np.stack([np.abs(t[j][None,:]-q)@mf.T for q in median],axis=1)
            d=dist.mean(axis=2)
            s=assign(d[:,0]-d[:,1])
            if k in ref:allscore[:,ref.index(k)]=s
            loo=(len(idx)*d[0,:,None]-dist[0])/(len(idx)-1)
            margin=d[0,0]-d[0,1]
            row=dict(view=view,task=task,document=k,role=doc[k]['role'],actual=names[labels[doc[k]['kind']]] if k not in targets else '?',train_0=int((z[0]==0).sum()),train_1=int((z[0]==1).sum()),distance_0=float(d[0,0]),distance_1=float(d[0,1]),prediction=names[int(s[0])] if s[0]!=.5 else 'tie',margin_0_minus_1=float(margin))
            row.update({'without_'+name:float(loo[0,i]-loo[1,i]) for i,name in enumerate(idx)})
            logs[k]=row
    table(output/(task+'-'+view+('-unknown.csv' if unknown else '-control.csv')),[logs[k]for k in tests])
    if unknown:return logs
    def recalls(p):
        return np.stack([1-p[...,y==0].mean(axis=-1),p[...,y==1].mean(axis=-1)],axis=-1)
    R=recalls(allscore)
    bal=R.mean(axis=1)
    assert np.allclose(allscore[0],assign(np.array([logs[k]['margin_0_minus_1']for k in ref])))
    rm={i:float(recalls(assign(np.array([logs[k]['without_'+i]for k in ref]))).mean())for i in idx}
    thresh=float(np.quantile(bal[1:],.95))
    check=bool(bal[0]>=.75 and R[0].min()>=.70 and min(rm.values())>=.65 and bal[0]>thresh)
    latina=[]
    for k in probes:
        if '(Abbreviated)' in k:
            pair=k.replace(' (Abbreviated)','')
            assert pair in ref
            assert all(logs[k][c]==logs[pair][c] for c in ('train_0','train_1'))
            latina.append(dict(work=doc[k]['source'],expanded=logs[pair]['prediction'],shortened=logs[k]['prediction']))
            if task=='A1' and logs[pair]['prediction']=='K' and logs[k]['prediction']!='K':check=False
    table(output/(task+'-'+view+'-permutations.csv'),[dict(draw=i,balanced_accuracy=float(v))for i,v in enumerate(bal[1:],1)])
    resp={}
    for lab,g in enumerate(names):
        ks=[k for k in ref if y[ref.index(k)]==lab]
        resp[g]=dict(n=len(ks),correct=sum(logs[k]['prediction']==g for k in ks),ties=sum(logs[k]['prediction']=='tie'for k in ks),recall=float(R[0,lab]),distance95=float(np.quantile([logs[k]['distance_'+str(lab)]for k in ks],.95)))
    return dict(labels=names,counts=resp,balanced=float(bal[0]),family_deletions=rm,permuted95=thresh,permuted_at_least=int((bal[1:]>=bal[0]).sum()),latin=latina,passed=check,columns={i:[cols[j]for j in fam[i]]for i in idx})

def main(data,out):
    for f in H:required(data/f)
    out.mkdir(exist_ok=True,parents=True)
    cohorts={r['text']:r['group']for r in rd(data/'metadata.csv')}
    X={r['text']:{k:float(v)for k,v in r.items()if k!='text'} for r in rd(data/'metrics_paperv1.csv')}
    assert len(X)==117 and all(len(r)==42 for r in X.values())
    doc={k:rowmeta(k,cohorts)for k in X}
    R=raw(data,doc)
    table(out/'documents.csv',list(doc.values()))
    table(out/'blocks160.csv',[dict(document=k,**R[k])for k in doc if k in R and doc[k]['kind']!='V'])
    trials={}
    for t in ('A1','A2'):
        orig=run(X,doc,t,'published',out)
        match=run(X,doc,t,'subset',out,use=set(R))
        rawcheck=run(R,doc,t,'raw160',out)
        clear=bool(orig['passed'] and rawcheck['passed'])
        v=dict(published=orig,subset=match,raw160=rawcheck,eligible_for_transfer=clear,transfer='abstain',scored_targets=0)
        if clear:
            signs=set()
            okay=True
            for nm,M in [('published',X),('raw160',R)]:
                logs=run(M,doc,t,nm,out,unknown=True)
                v['scored_targets']+=len(logs)
                if len(logs)!=5:okay=False
                for k,u in logs.items():
                    signs.add(u['prediction'])
                    if u['prediction']=='tie':okay=False;continue
                    i=v[nm]['labels'].index(u['prediction'])
                    if u['distance_'+str(i)]>v[nm]['counts'][u['prediction']]['distance95']:okay=False
                    if any((x*(2*i-1))<=1e-12 for f,x in u.items()if f.startswith('without_')):okay=False
            if okay and len(signs)==1:v['transfer']=next(iter(signs))
        trials[t]=v
    (out/'decisions.json').write_text(json.dumps(trials,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    for k,a in trials.items():
        for b in ['published','subset','raw160']:
            z=a[b]
            print(k,b,[(lab,x['correct'],x['n'],x['ties'])for lab,x in z['counts'].items()],round(z['balanced'],5),'min deletion',round(min(z['family_deletions'].values()),5),'permutation p95',round(z['permuted95'],4),'gate',z['passed'],z['latin'])
        print(k,a['scored_targets'],'target scores, decision:',a['transfer'])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('inputs',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    main(args.inputs,args.output)

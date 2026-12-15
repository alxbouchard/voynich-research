"""Five columns are parsed first. Mask/recover column 5, excluding entire sheets."""
from data132 import *
def ids(seq):
    names=sorted(set(seq))
    mapping={s:i for i,s in enumerate(names)}
    return np.array([mapping[s] for s in seq],dtype=np.int64),len(names)
def model(x):
    sheet,a,b,c,y=x
    v=y.max()+1
    p={}
    train={}
    zero=np.zeros_like(c)
    for key,ctx,parent in [('prior',zero,None),('pairs',c,'prior'),('triple',c+(c.max()+1)*b,'pairs'),
                           ('row',c+(c.max()+1)*(b+(b.max()+1)*a),'pairs')]:
        # Codes are compressed for large alphabets.
        def leave(z):
            u=np.unique(z,return_inverse=True)[1]
            j=sheet*(u.max()+1)+u
            return np.bincount(u)[u]-np.bincount(j)[j]
        n=leave(ctx)
        k=leave(ctx*v+y)
        back=1/v if parent is None else p[parent]
        p[key]=np.where(n==0,back,(k+10*back)/(n+10))
        train[key]=k
    return p,train['row']==0
def tests():
    # A test row with an unseen context backs off and must not see itself twice.
    X=np.array([[0,0,0,0,1],[0,0,0,0,1],[1,1,0,0,0],[1,1,0,0,1],[2,1,0,1,0]]).T
    P,new=model(X)
    assert abs(P['prior'][0]-6/13)<1e-13 and abs(P['pairs'][0]-(1+60/13)/12)<1e-13
    assert P['row'][0]==P['pairs'][0] and all(new)
    X[1,0]=1
    P,new=model(X)
    assert abs(P['row'][0]-(1+10*P['pairs'][0])/12)<1e-13 and not new[0]
def measures(d,s,gate=False,seed_id=0):
    n=np.bincount(s)
    g=np.bincount(s,weights=d)
    assert all(n>0)
    bar=np.mean(d)
    m=np.mean(g/n)
    positive=int(np.sum(g>0))
    good=bar>=.02 and m>=.02 and positive>=.7*len(g)
    if not gate:return bool(good)
    rng=np.random.default_rng(seed_id)
    p=(1+(rng.choice([-1.,1.],size=(99999,len(n)))@g>=sum(g)-1e-9).sum())/100000
    return dict(n=len(d),gain=round(float(bar),7),balanced=round(float(m),7),sheets=len(g),up=positive,
                flip=float(p),met=bool(good and p<=.01))
def screen():
    out=[]
    for dep in [False,True]:
        for rep in range(100):
            rng=np.random.default_rng(seed('mechanical-'+str(dep)+'-'+str(rep)))
            n=8000
            s=np.arange(n)//400
            a,b,c,y=[rng.integers(i,size=n) for i in [8,2,4,8]]
            y=np.where(rng.random(n)<.7,c,y)
            if dep:y=np.where(rng.random(n)<.4,a,y)
            P,new=model(np.array([s,a,b,c,y]))
            z=np.log2(P['row']/P['pairs'])
            out.append(dict(label='start' if dep else 'separate',index=rep,gain=round(float(z.mean()),7),hit=int(measures(z,s))))
    iv.write_csv(OUT/'masked_screen.csv',out)
    for kind in ['start','separate']:
        q=[r for r in out if r['label']==kind]
        print(kind,sum(r['hit'] for r in q),np.mean([r['gain'] for r in q]))
def corpus(tr):
    meta=metadata()
    out=[]
    for line in text(tr):
        m=iv.LINE.match(line)
        if not m or m[4]!='P0':continue
        loc=m[1]+'.'+m[2]
        v=meta.get(m[1],{})
        if v.get('L') not in ('A','B'):continue
        w,_=iv.split_fields(m[5],tr+'-char')
        for j,t in enumerate(w,1):
            hit=slot.WORD_PATTERN.fullmatch(t) if t else None
            cols=tuple(s or '' for s in hit.groups()) if hit else ()
            out.append(dict(lang=v['L'],sheet=v['Q']+v['B'],loc=loc+'.w'+str(j),nf=len(w),word=t,cols=cols))
    return out
def trial():
    screen_rows=list(csv.DictReader((OUT/'masked_screen.csv').open()))
    cnt=Counter(r['label'] for r in screen_rows if r['hit']=='1')
    assert cnt['start']>=95 and cnt['separate']<=5
    corp={tr:corpus(tr) for tr in ['IT','ZL']}
    result,coverage,folds=[],[],[]
    for tr,allrows in corp.items():
        for lang in ['A','B']:
            block=[z for z in allrows if z['lang']==lang]
            take=[z for z in block if z['cols']]
            q=[ids([r['sheet'] for r in take])[0]]
            for j in (0,1,2,4):
                q.append(ids([z['cols'][j] for z in take])[0])
            s=q[0]
            P,new=model(np.array(q))
            coverage.append(dict(tr=tr,lang=lang,fields=len(block),certain=sum(bool(z['word']) for z in block),
                             matched=len(take),new_combinations=int(sum(new)),rows=len({tuple(x) for x in np.array(q[1:]).T})))
            for base in ('pairs','triple'):
                d=np.log2(P['row']/P[base])
                report=measures(d,s,True,seed(tr+lang+base))
                result.append(dict(tr=tr,lang=lang,against=base,**report,unseen_gain=round(float(np.mean(d[new])),7),
                                   familiar_gain=round(float(np.mean(d[~new])),7)))
                for i,w in enumerate(sorted({r['sheet'] for r in take})):
                    a=d[s==i]
                    folds.append(dict(tr=tr,lang=lang,against=base,sheet=w,n=len(a),gain=round(float(a.mean()),7)))
    for name,rows in [('held',result),('coverage',coverage),('blocks',folds)]:iv.write_csv(OUT/(name+'.csv'),rows)
    z={r['loc']:r for r in corp['ZL']}
    defects=[]
    for r in corp['IT']:
        a=z.get(r['loc'])
        if r['word'] and not r['cols'] and a and (r['nf'],r['word'])==(a['nf'],a['word']):
            defects.append(dict(location=r['loc'],lang=r['lang'],sheet=r['sheet'],form=r['word']))
    print(len(defects),len(set(d['form'] for d in defects)),Counter(d['form'] for d in defects).most_common(8))
    iv.write_csv(OUT/'unsupported.csv',defects)
if __name__=='__main__':
    tests()
    if sys.argv[1:]==['control']:screen()
    elif sys.argv[1:]==['test']:trial()
    else:raise ValueError('control or test')

"""Test for a delayed prefix, including on successive line ends/beginnings."""
from pages139 import *

FIXED={2:((1,3),(2,4)),3:((1,4),(2,5)),4:((0,4),(1,5))}
WIDE={**FIXED,3:((0,3),(1,4),(2,5))}
SEEDS=range(139001,139101)
PAIRS=[('IT','A'),('ZL','A'),('IT','B'),('ZL','B')]


def columns(x,layout,wide=False):
    # Shape (6, n); no string slicing is performed after encoding.
    pre,post,ident=x.T
    positions=layout.starts
    out=[]
    for lag,pairs in (WIDE if wide else FIXED).items():
        rows=[]
        for i,j in pairs:
            a,b=positions+i,positions+j
            before=(pre[a]==pre[b]) & (pre[a]!=0)
            after=(post[a]==post[b]) & (post[a]!=0)
            different=ident[a]!=ident[b]
            rows.append(np.array([before,after,before & different,after & different,different],dtype=np.int8))
        out.append(sum(rows))
    return np.stack(out)


def measurements(counts,n,wide=False):
    assert n>0
    rates=counts/np.array([2,3 if wide else 2,2])[:,None]/n
    b,e=rates[:,0],rates[:,1]
    k=rates[:,4]
    f=np.divide(rates[:,2],k,out=np.zeros_like(k),where=k!=0)
    u=np.divide(rates[:,3],k,out=np.zeros_like(k),where=k!=0)
    return dict(n=int(n),pre2=b[0],pre3=b[1],pre4=b[2],delayed=b[1]-(b[0]+b[2])/2,
                post2=e[0],post3=e[1],post4=e[2],post2vs3=e[0]-e[1],
                post_delayed=e[1]-(e[0]+e[2])/2,pre_diff=f[1]-(f[0]+f[2])/2,post_diff=u[1]-(u[0]+u[2])/2)


def concise(x,layout):
    c=columns(x,layout)
    wrap=c[:,:,layout.wrap].sum(2)
    inside=c.sum(2)-wrap
    a=measurements(inside,(~layout.wrap).sum())
    b=measurements(wrap,layout.wrap.sum())
    return dict(inside=a['delayed'],wrap=b['delayed'],inside_post=a['post2vs3'],wrap_post=b['post2vs3'],
                detected=int(a['delayed']>=.04 and b['delayed']>=.03))


def calibration():
    results=[]
    examples=[]
    controls=[]
    for tr,g in PAIRS:
        layout=Layout(tr,g)
        assert len(layout.windows)>0
        for arm in (['shells','two'] if g=='A' else ['shells','windows','packets','two']):
            group=[]
            for seed in SEEDS:
                v=generate(layout,arm,seed)
                if seed==SEEDS[0]:
                    examples.extend(dict(tr=tr,g=g,arm=arm,seed=seed,loc=loc,position=i+1,w=w or '?') for (loc,i),w in zip(layout.coords[:28],v[:28]))
                x=layout.ids(v)
                y=layout.shuffled(x,np.random.default_rng(seed+7000))
                for source in [x,y]:
                    s=concise(source,layout)
                    group.append(dict(tr=tr,g=g,arm=arm,seed=seed,perm=int(source is y),**s))
            results.extend(group)
            for perm in (0,1):
                z=[r for r in group if r['perm']==perm]
                n=sum(r['detected'] for r in z)
                target=arm!='two' and perm==0
                controls.append(dict(tr=tr,g=g,arm=arm,perm=perm,expected=int(target),hits=n,n=len(z),
                                     passed=int(n>=90 if target else n<=5),
                                     **{k+'_'+label:float(op([r[k] for r in z]))
                                        for k in ('inside','wrap','inside_post','wrap_post')
                                        for label,op in [('low',min),('median',np.median),('high',max)]}))
                print(tr,g,arm,perm,n,flush=True)
    write(OUT/'fabrication.csv',results)
    write(OUT/'morceaux.csv',examples)
    write(OUT/'etalonnage.csv',controls)


def passed():
    with (OUT/'etalonnage.csv').open() as fh: raw=list(csv.DictReader(fh))
    assert len(raw)==24
    return {g:[arm for arm in ('shells','windows','packets') if any(r['g']==g and r['arm']==arm for r in raw)
               and all(r['passed']=='1' for r in raw if r['g']==g and r['arm'] in (arm,'two'))] for g in 'AB'}


def measure(tr,g,layouts,perms,descriptive,tests,leaves):
    layout=layouts[tr]
    x=layout.ids(layout.long)
    joint=set(layout.keys)&set(layouts['ZL' if tr=='IT' else 'IT'].keys)
    agree=np.array([key in joint for key in layout.keys])
    curves={False:columns(x,layout),True:columns(x,layout,True)}
    for wide,c in curves.items():
        for zone,which in [('inside',~layout.wrap),('wrap',layout.wrap)]:
            for scope,subset in [('all',which),('fit',which & ~layout.hold),('test',which & layout.hold),('common',which & agree)]:
                m=measurements(c[:,:,subset].sum(2),subset.sum(),wide)
                descriptive.append(dict(tr=tr,g=g,zone=zone,scope=scope,all_pairs=int(wide),**m))
    counts=curves[False]
    blocks=np.array([k[3] for k in layout.windows])
    for sheet in sorted(set(blocks)):
        for zone,which in [('inside',~layout.wrap),('wrap',layout.wrap)]:
            subset=which & (blocks!=sheet)
            leaves.append(dict(tr=tr,g=g,omit=sheet,zone=zone,**measurements(counts[:,:,subset].sum(2),subset.sum())))
    rng=np.random.default_rng(139901+PAIRS.index((tr,g)))
    shuffled=[]
    for j in range(999):
        y=layout.shuffled(x,rng)
        row=concise(y,layout)
        wide=columns(y,layout,True)
        for zone,which in [('inside',~layout.wrap),('wrap',layout.wrap)]:
            row[zone+'_wide']=measurements(wide[:,:,which].sum(2),which.sum(),True)['delayed']
        shuffled.append(dict(tr=tr,g=g,i=j,**row))
    perms.extend(shuffled)
    result=[]
    for zone,threshold in [('inside',.04),('wrap',.03)]:
        for wide in (0,1):
            key=zone+('_wide' if wide else '')
            raw=np.array([r[key] for r in shuffled])
            observed={r['scope']:r['delayed'] for r in descriptive if r['tr']==tr and r['g']==g and r['zone']==zone and r['all_pairs']==wide}
            x0=observed['all']
            p=(1+int((raw>=x0-1e-14).sum()))/1000
            result.append(dict(tr=tr,g=g,zone=zone,all_pairs=wide,**observed,
                               null_mean=raw.mean(),net=x0-raw.mean(),p=p,
                               passed=int(x0>=threshold and min(observed.values())>0 and p<=.01)))
    tests.extend(result)
    print(tr,g,[(r['zone'],round(r['all'],4),r['p']) for r in result if not r['all_pairs']],flush=True)


def manuscript():
    perms,descriptive,tests,leaves=[],[],[],[]
    gates=passed()
    for g,arms in gates.items():
        if not arms:continue
        layouts={tr:Layout(tr,g) for tr in ('IT','ZL')}
        for tr in layouts:
            measure(tr,g,layouts,perms,descriptive,tests,leaves)
    if tests:
        write(OUT/'retards.csv',descriptive)
        write(OUT/'melanges.csv',perms)
        write(OUT/'bilans.csv',tests)
        write(OUT/'bifeuillets.csv',leaves)
    iv.dump(OUT/'admission.json',dict(eligible=gates,detected=[g for g in 'AB' if gates[g] and all(r['passed'] for r in tests if r['g']==g)]))


if __name__=='__main__':
    if sys.argv[1]=='control':calibration()
    elif sys.argv[1]=='read':manuscript()
    else: raise ValueError('control or read')

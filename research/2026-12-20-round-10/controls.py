"""Held-out positive controls plus artificial crossed and near strokes on real crops."""
import cv2
import numpy as np
from sites import digest, Page, RADIUS as R
from geometry import frame, upper, tallies, state, combine, SHAPE, every_offset

def curve(mask,code,mode):
    """Implant brown or green arcs as strokes on the raw image, prior to detection.
    The arc crosses the mass or passes just beyond the silhouette including jitter.
    """
    seed=int(digest(code.encode())[:8],16)
    rng=np.random.default_rng(seed)
    ys,xs=np.nonzero(mask)
    center=int(np.median(xs))
    x=np.arange(R-66,R+119)
    slope=rng.uniform(-.20,.20)
    height=rng.uniform(-6,6)
    dif=np.rint((x-center)*slope+height*np.sin((x-center)/28)).astype(int)
    gap=ys-dif[xs-x[0]]
    thick=int(rng.integers(4,10))
    tone=[(57,87,111),(72,103,73),(96,123,149),(77,113,138)][seed%4]
    level=int(np.quantile(gap,.39))
    assert mode in ('cross','near')
    if mode=='near':
        level=int(gap.min())-int(rng.integers(15,22))-thick//2
    points=np.column_stack((x,level+dif)).astype(np.int32)
    def paint(arr,m):
        cv2.polylines(arr,[points],False,tone,thick,cv2.LINE_AA)
    exact=np.zeros(SHAPE,np.uint8)
    cv2.polylines(exact,[points],False,1,thick)
    v=every_offset(mask,exact).ravel().tolist()
    if mode=='near':
        assert not max(v)
    else:
        assert v[58]>0
    return paint,min(v),v[58],max(v)

def controls(c):
    site_records=[]
    challenge=[]
    for pg in sorted(c.groups):
        p=Page(c,pg)
        for wid in p.donors:
            choices=p.choices(wid)
            h=p.base[wid][2]
            fr=frame(p,wid)
            self0=tallies(upper(p,wid,h),fr)
            ts=[tallies(upper(p,d,h),fr) for d in choices]
            other=combine(ts)
            ys=p.ink(wid,True)[:,1]
            site_records.append(dict(id=wid,sheet=p.sheet,donors=' '.join(choices),
                own_n=self0['n'],self_nominal=self0['nominal'],self_max=self0['worst'],
                base_error=p.base[wid][1]-int(ys.max()),result=other,
                any_free=int(any(state(t)=='free' for t in ts)),
                all_free=int(other=='free'),any_nominal=int(any(t['nominal']==0 for t in ts))))
        # A separate obstacle challenge uses ordinary low starts as well as high starts.
        interior=sorted(p.ordinary,key=lambda w:digest(('r10/short/'+w).encode()))[:12]
        for wid in p.donors+interior:
            choices=p.choices(wid)
            if not choices:
                continue
            donor=choices[0]
            h=p.base[wid][2]
            mask=upper(p,donor,h)
            f=frame(p,wid)
            start=tallies(mask,f)
            row=dict(id=wid,sheet=p.sheet,donor=donor,source='tall' if wid in p.donors else 'short',
                     clean=state(start),clean_worst=start['worst'])
            for how in ('cross','near'):
                paint,lo,mid,hi=curve(mask,'r10/arc/'+wid,how)
                altered=frame(p,wid,paint)
                t=tallies(mask,altered)
                row.update({how+'_truth_min':lo,how+'_truth':mid,how+'_truth_max':hi,
                            how:state(t),how+'_best':t['best'],how+'_worst':t['worst']})
            challenge.append(row)
    return site_records,challenge

def report(sites,arcs):
    ordinary=[v for v in sites if v['donors']]
    obs=[r for r in arcs if r['clean']=='free']
    def frac(items,k,what):
        return (sum(i[k]==what for i in items),len(items))
    return dict(sheets=len({s['sheet'] for s in ordinary}),panels=len({s['id'].split('.')[0] for s in ordinary}),
        anchors=len(sites),baseline6=sum(abs(a['base_error'])<=6 for a in sites),
        self0=frac(sites,'self_nominal',0),self_max=frac(sites,'self_max',0),
        positive=frac(ordinary,'any_free',1),all_free=frac(ordinary,'all_free',1),
        nominal=frac(ordinary,'any_nominal',1),contacts=frac(ordinary,'result','contact'),
        known_clear=len(obs),challenge_sheets=len({r['sheet'] for r in obs}),
        challenge_tall=frac(obs,'source','tall'),
        challenge_cross_free=frac(obs,'cross','free'),challenge_contact=frac(obs,'cross','contact'),
        challenge_near_free=frac(obs,'near','free'),
        all_cross_free=frac(arcs,'cross','free'),all_cross_contact=frac(arcs,'cross','contact'),
        all_near_equal=(sum(v['clean']==v['near'] for v in arcs),len(arcs)))

def decide(m):
    """No rounded numbers used to gate evaluation."""
    def ratio(name):
        num,den=m[name]
        return num/max(den,1)
    return {
        'real_size':m['positive'][1]>=12 and m['sheets']>=4,
        'height_agreement':m['anchors']>0 and 3*m['baseline6']>=2*m['anchors'],
        'known_positive':ratio('positive')>=.60 and ratio('contacts')<=.10,
        'self_diagnostic':ratio('self0')>=.85,
        'challenge_size':m['known_clear']>=30 and m['challenge_sheets']>=4,
        'crossed':ratio('challenge_cross_free')<=.05 and ratio('all_cross_free')<=.05,
        'contact':ratio('challenge_contact')>=.50,
        'near':ratio('challenge_near_free')>=.90,
    }

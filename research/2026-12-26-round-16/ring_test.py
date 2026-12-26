"""Within a ring, predict the transcription length from the gap between two heads."""
from ring_check import length, LETTERS
from ring_sim import shift, norm
from inputs import OUT, rows, table
from itertools import groupby
import numpy as np, json


def prepare():
    gate=json.loads((OUT/'space_gate.json').read_text())
    if not gate['gate']:raise RuntimeError('Stopped at controls')
    txt={r['locus']:r for r in rows(LETTERS)}
    byring={}
    for key,g in groupby(rows(OUT/'space_slots.csv'),key=lambda x:x['ring']):
        g=list(g)
        for row in g:
            for k in ('ZL','IT'):
                row[k]=length(txt[row['locus']][k]) if int(row['complete']) else ''
            x=2*np.pi*int(row['head_2000'])/2000
            r=float(row['ref_radius'])
            row['relx']=round(r*np.sin(x),7);row['rely']=round(-r*np.cos(x),7)
        byring[key]=g
    table(OUT/'space_measures.csv',[r for g in byring.values() for r in g])
    return byring


def arrays(byring,dx=0,dy=0,trim=False):
    dist={};a={};b={}
    for k,g in byring.items():
        x=np.array([r['relx'] for r in g])-dx
        y=np.array([r['rely'] for r in g])-dy
        ang=np.rad2deg(np.arctan2(x,-y))
        width=(np.roll(ang,-1)-ang)%360
        if not dx and not dy:
            ref=np.array([float(r['width_deg']) for r in g])
            assert np.allclose(width,ref,atol=1e-6)
            width=ref
        keep=slice(1,-1) if trim else slice(None)
        dist[k]=width[keep][None,:]
        for f,out in [('ZL',a),('IT',b)]:
            out[k]=np.array([r[f] or np.nan for r in g])[keep][None,:]
    return dist,a,b


def score_by(d,a,b):
    z,p=shift(d,a,b,0,np.random.default_rng(0))
    return z[0].round(8).tolist()


def adjacent(d,readings):
    total=[0,0,0,0]
    for k,m in d.items():
        w=np.diff(m,axis=-1)
        c=np.diff(readings[k],axis=-1)
        prod=w*c
        for j,s in enumerate((prod>0,prod<0,prod==0,np.isnan(prod))):
            total[j]+=int(np.sum(s))
    return dict(zip(['agree','disagree','ties','missing'],total))


def decide():
    data=prepare()
    d,a,b=arrays(data)
    z,p=shift(d,a,b,99999,np.random.default_rng(162605))
    core=bool(((z>=.22)&(p<=.01)).all())
    checks={}
    for group in ['K1','L1']:
        checks[group]=score_by(*arrays({k:g for k,g in data.items() if g[0]['bifolium']==group}))
    panels=list(dict.fromkeys(g[0]['panel'] for g in data.values()))
    for panel in panels:
        checks['omit_'+panel]=score_by(*arrays({k:g for k,g in data.items() if g[0]['panel']!=panel}))
    checks['omit_ends']=score_by(*arrays(data,trim=True))
    for dx,dy in [(0,50),(0,-50),(50,0),(-50,0)]:
        checks['move_'+str(dx)+'_'+str(dy)]=score_by(*arrays(data,dx,dy))
    adj=[adjacent(d,x) for x in (a,b)]
    stable=all(min(i)>0 for i in checks.values()) and all(v['agree']>v['disagree'] for v in adj)
    strong=json.loads((OUT/'space_actual_calibration.json').read_text())['scenarios'][-1]
    low=bool((z<np.asarray(strong['q05'])).all())
    per=[dict(ring=k,slots=len(g),n=int(np.isfinite(a[k]).sum()),ZL=pair[0],IT=pair[1])
         for k,g in data.items() for pair in [score_by(*arrays({k:g}))]]
    table(OUT/'space_by_ring.csv',per)
    return dict(order=['ZL','IT'],score=z[0].round(8).tolist(),p=p[0].round(8).tolist(),draws=99999,
                core=core,checks=checks,adjacent=adj,stable=stable,all_pass=stable and core,
                below_simulated_strong_q05=low)


if __name__=='__main__':
    r=decide()
    (OUT/'space.json').write_text(json.dumps(r,indent=2)+'\n')
    print(r)

"""Blinded-to-summary selection at manuscript illustration gaps, then one gated analysis."""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import median,mean
import hashlib,sys,json,math
from PIL import Image,ImageDraw
import numpy as np
from geometry import *
from inputs import HERE,OUT,reg,read_ed
from controls import simulate

def require_controls():
    for file in ['ramuz.json','simulation.json','latin.json']:
        if not gate_file(file):raise RuntimeError('Stopped at '+file)
def raw_image(s):
    path=folder()/(s['item']+'.jpg')
    if sha(path)!=s['sha256']:raise ValueError(s['item'])
    im=Image.open(path).convert('RGB')
    if im.size!=(int(s['width']),int(s['height'])):raise ValueError('dimensions')
    return im

def inventory():
    meta=rows(OUT/'images.csv')
    sources={r['item']:r for r in meta if r['source']=='Yale'}
    pages,z=read_ed('ZL3b'); _,it=read_ed('IT2a'); _,w=reg()
    rawrows=[];by=defaultdict(dict); chosen={}
    for k,l in z.items():
        a=l['page'];g=l['cut']
        if a not in sources or not g: continue
        sheet=pages[a]['Q']+pages[a]['B']
        r=dict(page=a,locus=k,sheet=sheet,hand=pages[a].get('H','?'),cut=g,it_cut=it.get(k,{}).get('cut'),
               start=int(l['open']),end=int(l['end']),status='candidate',xl='',xr='',nL='',nR='')
        rawrows.append(r)
        if not r['it_cut']:r['status']='no_IT';continue
        def side(ns):
            v=[]
            for i in ns:
                lab=k+'.w'+str(i)
                if i<1 or i>l['n'] or lab not in w or w[lab]['image']!=a:break
                v.append((lab,w[lab]))
            return v
        left=side((g,g-1));right=side((g+1,g+2))
        if not left or not right:r['status']='missing_box';continue
        xl=left[0][1]['ink'][2];xr=right[0][1]['ink'][0]
        r.update(xl=xl,xr=xr,nL=len(left),nR=len(right))
        if xl>=xr:r['status']='no_gap';continue
        by[a][int(k.split('.')[1])]=r
        chosen[k]=(left,right)
    alltrip=[]
    for page,inds in by.items():
        for n,r in sorted(inds.items()):
            if n-1 not in inds or n+1 not in inds:continue
            seq=[inds[j] for j in (n-1,n,n+1)]
            def reject():
                if any(i['start'] for i in seq[1:]) or any(i['end'] for i in seq[:2]):return 'paragraph'
                if max(i['xl'] for i in seq)>=min(i['xr'] for i in seq):return 'no_shared_x'
                return 'candidate'
            alltrip.append(dict(page=page,central=r['locus'],sheet=r['sheet'],hand=r['hand'],before=seq[0]['locus'],
                                after=seq[2]['locus'],status=reject()))
    return sources,rawrows,alltrip,chosen

def digest(k):return hashlib.sha256(k.encode('ascii')).hexdigest()
def loci(t):return [t['before'],t['central'],t['after']]
def inkboxes(sources,trip,chosen):
    by=defaultdict(set);b=[]
    for t in trip:
        if t['status']=='candidate':by[t['page']].update(loci(t))
    for pg,ls in sorted(by.items()):
        img=np.asarray(raw_image(sources[pg]).convert('L'))
        for k in sorted(ls):
            for letter,words in zip(['L','R'],chosen[k]):
                for j,(label,item) in enumerate(words,1):
                    x0,y0,x1,y1=item['ink']
                    if not (0<=y0<y1<=img.shape[0] and 0<=x0<x1<=img.shape[1]):raise ValueError(label)
                    # Half-open boxes. Inks are samples, not line reference coordinates.
                    yc=float(y0+ink_center(img[y0:y1,x0:x1]))
                    b.append(dict(page=pg,locus=k,side=letter,rank=j,loc=label,trust=item['trust'],x0=x0,y0=y0,
                            x1=x1,y1=y1,center=yc,box=(y0+y1)/2))
    return b

def arrays(boxes,trip,sources):
    by=defaultdict(list)
    for r in boxes:by[(r['locus'],r['side'])].append(r)
    ng=[]; ink=[]; mid=[]; first=[]; pair=[]
    for t in trip:
        if t['status']!='candidate':continue
        B=[[by[(k,side)] for k in loci(t)] for side in ['L','R']]
        if not all(g for s in B for g in s):raise ValueError('missing six measurements')
        def coords(key,n):
            return [[median(float(r[key]) for r in g[:n]) for g in s] for s in B]
        ng.append(t)
        ink.append(coords('center',2));mid.append(coords('box',2));first.append(coords('center',1))
        pair.append(all(len(g)==2 for side in B for g in side))
    H=[int(sources[t['page']]['height']) for t in ng]
    main=triple(ink,H)
    return ng,{'primary':main,'boxes':triple(mid,H),'first':triple(first,H),
               'two':dict(main,keep=main['keep']&np.array(pair)),
               'no_selection_filter':dict(main,keep=main['ordered'])}

def panel(where,src,todo,chosen):
    where.mkdir(parents=True,exist_ok=True)
    for i in range(0,len(todo),4):
        out=Image.new('RGB',(990,4*300),'white');lab=ImageDraw.Draw(out)
        for z,t in enumerate(todo[i:i+4]):
            pg=t['page']; full=raw_image(src[pg])
            rects=[word['ink'] for k in loci(t) for side in chosen[k] for ident,word in side[:1]]
            x0=max(0,min(r[0] for r in rects)-65);y0=max(0,min(r[1] for r in rects)-45)
            x1=min(full.width,max(r[2] for r in rects)+65);y1=min(full.height,max(r[3] for r in rects)+45)
            img=full.crop((x0,y0,x1,y1)); draw=ImageDraw.Draw(img)
            for r in rects:
                draw.rectangle((r[0]-x0-2,r[1]-y0-2,r[2]-x0+1,r[3]-y0+1),outline='#1473d2',width=2)
            img.thumbnail((985,274))
            out.paste(img,((990-img.width)//2,300*z+19));lab.text((8,300*z+1),str(i+z+1)+'   '+t['central'],fill='black')
        out.save(where/('audit%d.jpg'%(i//4+1)),quality=92)

def prep(where):
    require_controls()
    sources,rawrows,trip,chosen=inventory()
    table(OUT/'lines.csv',rawrows);table(OUT/'triplets.csv',trip)
    boxes=inkboxes(sources,trip,chosen);table(OUT/'boxes.csv',boxes)
    ng,T=arrays(boxes,trip,sources)
    main=T['primary']
    valid=[t for t,k in zip(ng,main['keep']) if k]
    audit=sorted(valid,key=lambda t:digest(t['central']))[:20]
    ids=[t['central'] for t in audit]
    validunits=sorted({t['sheet'] for t in valid})
    n=len(valid)
    d=dict(lines=dict(Counter(r['status'] for r in rawrows)),three=dict(Counter(t['status'] for t in trip)),
           boxes=len(boxes),trust=dict(Counter(b['trust'] for b in boxes)),n=n,sheets=len(validunits),
           pages=len({t['page'] for t in valid}),ordered=int(main['ordered'].sum()),
           small_ordered=int((main['ordered']&main['small']).sum()),audit=ids,passed=n>=50 and len(validunits)>=15)
    print(d)
    dump('inventory.json',d)
    if d['passed']:panel(where,sources,audit,chosen)

if __name__=='__main__' and len(sys.argv)==3 and sys.argv[1]=='prep':prep(Path(sys.argv[2]))

def report():
    require_controls()
    if not gate_file('inventory.json'):raise RuntimeError('Insufficient sites')
    QC=rows(HERE/'audit.csv'); order=json.loads((OUT/'inventory.json').read_text())['audit']
    if [i['central'] for i in QC]!=order or sum(r['text_both_sides']==r['figure_all_three']=='1' for r in QC)<18: raise RuntimeError('Visual control')
    src={r['item']:r for r in rows(OUT/'images.csv')}
    ng,T=arrays(rows(OUT/'boxes.csv'),rows(OUT/'triplets.csv'),src)
    full=[]; stats={}
    for name,metrics in T.items():
        b=defaultdict(list)
        for i,row in enumerate(ng):
            line={k:m[i] for k,m in metrics.items()}
            full.append(dict(method=name,central=row['central'],sheet=row['sheet'],**describe(line)))
            if line['keep']:b[row['sheet']].append(float(line['product']))
        stats[name]=result(b)
        if name=='primary':
            if stats[name]['n']<50 or stats[name]['units']<15:raise ValueError('size')
            base={k:mean(v) for k,v in b.items()}
            leave={q:mean(x for k,x in base.items() if k[0]!=q) for q in sorted({k[0] for k in base})}
            sizes=[len(b[k]) for k in sorted(b)]
    ref=simulate(np.random.default_rng(161228),'shared',sizes)[0]
    for name,z in stats.items():print(name,{k:v for k,v in z.items() if k not in ('values','signs','test')})
    z=stats['primary']
    coordinated=z['score']>0 and z['p']<=.01 and min(leave.values())>0 and stats['boxes']['score']>0
    below=z['percentiles_95'][1]<ref['q05_q50_q95'][0]
    print('leave out one quire',leave,'positive ref',ref,'coordination',coordinated,'below reference',below)
    table(OUT/'local.csv',full)
    dump('test.json',dict(tests=stats,drop_one_quire=leave,reference=ref,reference_sizes=sizes,
                             coordinated=coordinated,below_reference=below,primary='primary'))
if __name__=='__main__' and len(sys.argv)==2 and sys.argv[1]=='report':report()

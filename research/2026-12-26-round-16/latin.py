"""Measurement QC at Latin inside-word gaps. Cards are for local inspection only."""
from pathlib import Path
from collections import Counter, defaultdict
import sys, numpy as np
from PIL import Image,ImageDraw
from inputs import HERE,BOOKS,rows,table,sha,OUT
from geometry import folder,dump,ink_center

def positives():
    imgs={r['item']:r for r in rows(OUT/'images.csv')}
    points=[]
    for corpus,prefix in [('oxford','apul'),('londres','bl')]:
        for r in rows(BOOKS/(corpus+'-pairs.csv')):
            if r['match']!='complete' or r['a_kind']!='I' or r['b_kind']!='I':continue
            name=prefix+'-%04d'%int(r['scan'])
            k=imgs[name];yc=round((int(r['a_y'])+int(r['b_y']))/2)
            points.append(dict(number=len(points)+1,book=corpus,item=name,folio=k['folio'],xmax=int(k['width']),
                         left=r['a_left'],right=r['a_right'],y=yc,sha256=k['sha256']))
    if len(points)!=78:raise ValueError('registry changed')
    return points

def plate(i):
    p=folder()/(i['item']+'.jpg')
    if sha(p)!=i['sha256']:raise ValueError(p.name)
    return Image.open(p).convert('RGB')
def cards(where):
    pts=positives();where.mkdir(exist_ok=True)
    for start in range(0,len(pts),8):
        items=pts[start:start+8]
        result=Image.new('RGB',(max(i['xmax'] for i in items),136*len(items)),'white')
        draw=ImageDraw.Draw(result)
        for k,i in enumerate(items):
            y=k*136; w=i['xmax']
            result.paste(plate(i).crop((0,i['y']-50,w,i['y']+50)),(0,y+21))
            label='%02d   %s   %s | %s   y %d'%(i['number'],i['item'],i['left'],i['right'],i['y'])
            draw.text((4,y+1),label,fill='black')
            for x in range(0,w,10):
                y1=8 if x%50==0 else 3
                for a,b in [(21,1),(121,-1)]:draw.line((x,y+a,x,y+a+b*y1),fill=(31,102,216))
                if x%50==0:draw.text((x,y+121),str(x),fill=(26,75,170))
            for off in [-40,-20,0,20,40]:
                draw.line((0,y+71+off,12,y+71+off),fill=(240,38,12))
                draw.text((14,y+65+off),str(off),fill=(240,38,12))
                draw.line((w-10,y+71+off,w-1,y+71+off),fill=(240,38,12))
        result.save(where/('latin%02d.png'%(1+start//8)))
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='cards':cards(Path(sys.argv[2]))
def read_latin():
    marks=rows(HERE/'marks.csv')
    catalog=positives(); scores=[]
    if len(marks)!=len(catalog):raise ValueError('marks')
    for raw,k in zip(marks,catalog):
        r={name:int(n) for name,n in raw.items()}; pitch=r['pitch']
        if r['number']!=k['number']:raise ValueError('sequence')
        v=np.array(plate(k).convert('L'))
        # Read independent x-windows. 0.8 pitch, centred on the fragment marked on the card.
        vals=[]; fixed=[]
        for a,b,d in [('x1','x2','dyL'),('x3','x4','dyR')]:
            if not 0<r[a]<r[b]<=v.shape[1]:raise ValueError('rectangle')
            radius=int(pitch*.40)
            for cy,results in [(k['y']+r[d],vals),(k['y'],fixed)]:
                y0=cy-radius
                results.append(float(y0+ink_center(v[y0:cy+radius+1,r[a]:r[b]])))
        l,rt=vals
        good=abs(l-rt)<min(abs(l-rt-pitch),abs(l-rt+pitch))
        base=abs(fixed[0]-fixed[1])<pitch/2
        scores.append(dict(number=k['number'],book=k['book'],item=k['item'],folio=k['folio'],
                           ref_y=k['y'],pitch=pitch,left_y=l,right_y=rt,identified=int(good),fixed_window=int(base)))
    table(OUT/'latin.csv',scores)
    report={}; ok=True
    for book in ['oxford','londres']:
        block=[d for d in scores if d['book']==book]
        n=len(block);wins=sum(d['identified'] for d in block);ok &= wins/n>=.80
        report[book]=dict(n=n,pages=len({d['item'] for d in block}),identified=wins,
                           fixed_window=sum(d['fixed_window'] for d in block))
    print(report)
    dump('latin.json',dict(controls=report,passed=ok))

if __name__=='__main__' and len(sys.argv)==1:read_latin()

"""Build an optional local HTML view, without modifying the photographs.
Use local files under the custody of their reader. No network at build or use.
"""
import base64, csv, hashlib, io, json, math, os, sys
from pathlib import Path
from PIL import Image
from inputs import rows, OUT, sha, HERE
from ring_view import polar, CENTERS

NAMES={'f71r':'Bélier clair','f71v':'Taureau clair','f72r1':'Taureau sombre',
       'f72r3':'Cancer','f72v3':'Lion','f72v2':'Vierge','f73r':'Scorpion','f73v':'Sagittaire'}

# Manual pointers into unaltered native photographs. Diagrams can occur twice.
YALE=[
 [(0,.503,.465,900,'f70v2')],
 [(1,.54,.44,845,'f70v1'),(2,.48,.43,780,'f71r')],
 [(3,.143,.45,690,'f71v'),(3,.365,.46,690,'f72r1')],
 [(3,.577,.46,690,'f72r2')],
 [(3,.792,.485,690,'f72r3')],
 [(4,2210/5976,1750/3794,770,'f72v3')],
 [(4,.76,.43,875,'f72v2')],
 [(5,.52,.49,860,'f72v1')],
 [(6,.46,.485,765,'f73r')],
 [(7,.49,.445,785,'f73v')]]
HD=[(181,196),(179,164),(173,116),(180,182),(178,169),(185,140),
    (172,153),(185,144),(175,176),(188,205)]

def uri(im,maxsize,q=89):
    im.thumbnail(maxsize,Image.Resampling.LANCZOS)
    s=io.BytesIO()
    im.save(s,format='JPEG',quality=q,optimize=True)
    return 'data:image/jpeg;base64,'+base64.b64encode(s.getvalue()).decode('ascii')

def fixed(root,row):
    p=root/(row['item']+'.jpg')
    if not p.is_file() or sha(p)!=row['sha256']:raise ValueError(row['item'])
    i=Image.open(p)
    assert i.size==(int(row['width']),int(row['height']))
    return i

def evidence(book,hdir):
    hd={r['item']:r for r in rows(OUT/'libraries.csv')}
    codes=rows(HERE/'heidelberg.csv')
    imgs=[]
    for j,(group,(x,y)) in enumerate(zip(YALE,HD,strict=True)):
        a=hd['h%d'%(j+9)]
        assert codes[j+1]['item']==a['item']
        im=fixed(hdir,a)
        u,v=round(x*im.height/408),round(y*im.height/408)
        t=dict(ha=uri(im.crop((u-153,v-153,u+153,v+153)),(306,306)),
               h=a['folio'],id=a['item'],hr=a['url'],ym=[])
        for k,fx,fy,l,panel in group:
            im=fixed(book,src[k]);cx,cy=round(im.width*fx),round(im.height*fy)
            t['ym'].append(dict(pic=uri(im.crop((cx-l//2,cy-l//2,cx+l//2,cy+l//2)),(470,470)),
                                panel=panel,link=src[k]['url']))
        imgs.append(t)
    return imgs

def rings(book):
    data=rows(OUT/'space_measures.csv')
    checks={r['locus']:int(r['delta']) for r in rows(OUT/'space_checks.csv')}
    tiles={}; wheels={};g=[]
    for v in rows(OUT/'space_by_ring.csv'):
        tag=v['ring'];sub=[s for s in data if s['ring']==tag]
        p=sub[0]['panel'];k,cx,cy=CENTERS[p];oid=src[k]['url'].split('/')[5]
        if p not in wheels:
            im=fixed(book,src[k])
            radius=min(cx,cy,im.width-cx,im.height-cy,max(int(s['ref_radius']) for s in data if s['panel']==p)+360)
            wheels[p]=dict(pic=uri(im.crop((cx-radius,cy-radius,cx+radius,cy+radius)),(850,850)),
                           radius=radius,oid=oid,half=[cx,cy],name=NAMES[p])
        r=int(sub[0]['ref_radius'])
        inner=tag in ('f71r-4','f71v-2','f72r1-4','f72r3-3','f72v3-2','f72v2-2','f73r-3','f73v-3')
        lo=300 if p[:3]=='f73' or p.startswith('f72v') else 211
        hi=151
        w=round(r*math.pi*2)
        img=polar(p,r-lo,r+hi,w,hi+lo)
        tiles[tag]=uri(img,(w,hi+lo),91)
        pts=[dict(i=s['locus'],x=int(s['head_2000']),u=bool(int(s['uncertain'])),
                  deg=float(s['width_deg']),z=int(s['ZL']) if s['ZL'] else None,
                  t=int(s['IT']) if s['IT'] else None,box=checks.get(s['locus'])) for s in sub]
        g.append(dict(tag=tag,p=p,inner=inner,r=r,b=sub[0]['bifolium'],origin=hi,
                      z=float(v['ZL']),t=float(v['IT']),pts=pts))
    return dict(g=g,wheels=wheels,tiles=tiles)

if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('build_explorer.py HD_DIRECTORY NEW_FILE.html')
    src=rows(OUT/'zodiac.csv')
    book=Path(os.environ['R16_IMAGES'])
    packet=rings(book)
    packet['gallery']=evidence(book,Path(sys.argv[1]))
    packet['aggregate']=json.loads((OUT/'space.json').read_text())
    text=(HERE/'explorer.template.html').read_text()
    assert text.count('__ROUND16_DATA__')==1
    text=text.replace('__ROUND16_DATA__',json.dumps(packet,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
    with Path(sys.argv[2]).open('x',encoding='utf8') as f:f.write(text)
    print('15 rings, 10 comparisons,',len(text),'characters')

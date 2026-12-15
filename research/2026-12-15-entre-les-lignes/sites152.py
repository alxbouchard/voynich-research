"""Directional evidence from internal spacing, with masked review and separate exposure arrays."""
import sys,math
from pathlib import Path
HOME=Path(__file__).resolve().parent
sys.path.insert(0,str(HOME.parent/'2026-12-15-blanc-au-dessus'))
import sites146 as common
from sites146 import (csv,os,hashlib,io,zipfile,re,median,defaultdict,Counter,
                  checked,corpus,IMSHA,MAPSHA,YALE,tab,sha,box,word,mid)
common.OUT=HOME/'resultats'
save,read=common.save,common.read
import numpy as np
from PIL import Image,ImageDraw

def part(line):
    q=line.sheet[0]
    if (q in 'ABCDEFG' and line.section=='H') or (q=='T' and line.section=='S' and line.page!='f115r') or (
          q=='M' and line.section=='B' and line.sheet!='M4'):
        return line.section

def valid(l,row,i):
    return i in row and l.words[i-1] and word(row[i])==l.words[i-1] and box(row[i])[2]>box(row[i])[0]
def blocks(l,row):
    b=[]
    for i in range(1,len(l.words)+1):
        if not valid(l,row,i):continue
        x,_,X,_=box(row[i])
        if b and i-1==b[-1][-1][0] and -18<=x-b[-1][-1][2]<=77 and x+X>b[-1][-1][1]+b[-1][-1][2]:
            b[-1].append((i,x,X))
        else:b.append([(i,x,X)])
    return b
def coverage(b,x):
    for g in b:
        if g[0][1]<=x-95 and g[-1][2]>=x+95:
            return [(a[2],b[1]) for a,b in zip(g,g[1:]) if a[2]<b[1] and a[2]<x+92 and b[1]>x-92]

def pack(p):
    return ' '.join(f'{x}..{X}' for x,X in p)
def unpack(s):
    return [tuple(map(int,item.split('..'))) for item in s.split()]
def presence(p,x,w=10):
    return sum(max(0,min(x+w,X)-max(x-w,a)) for a,X in p)/(2*w)
def precise(p,x):
    return presence(p,x)-(presence(p,x-45)+presence(p,x+45))/2
def segment(r,d):
    return unpack(r[d])
def build():
    ls=corpus.read_ivt('ZL-char')[0]
    it={l.loc:l for l in corpus.read_ivt('IT-char')[0]}
    pgs={l.page for l in ls if part(l)}
    inv={r['url']:r for r in csv.DictReader(io.StringIO(checked(HOME.parent/'2026-12-15-encre-seule/inventory.csv',IMSHA).decode()))}
    rows=defaultdict(dict)
    letters=defaultdict(list)
    images={}
    with zipfile.ZipFile(io.BytesIO(checked(YALE/'allen-glyph-map.zip',MAPSHA))) as z:
        for r in tab(z,'pages'):
            if r['image'] not in pgs:continue
            v=inv[r['iiif_image']]
            assert r['image']==v['page'] and all(v[k]==r[k] for k in ('sha256','height','width'))
            images[v['page']]=v
        for r in tab(z,'words'):
            if r['page'] not in pgs:continue
            assert r['page']==r['image'] and int(r['word']) not in rows[r['locus']]
            rows[r['locus']][int(r['word'])]=r
        for r in tab(z,'letters'):
            if r['image'] in pgs:letters[r['word_id']].append(r)
    assert pgs==set(images)
    def admit(t):
        u,m,b=t
        if len({(l.page,l.group,l.hand,l.section) for l in t})!=1:return 'different_page_or_stratum'
        k=[int(l.loc.split('.')[1]) for l in t]
        if not k[0]+2==k[1]+1==k[2]:return 'nonconsecutive'
        if any(l.role!='L' or l.opener for l in t):return 'paragraph'
        if any(l.breaks for l in t):return 'drawing'
        r=[rows[l.loc] for l in t]
        if min(map(len,r))<4:return 'few'
        if any(not 30<=mid(z)-mid(y)<=130 for y,z in zip(r,r[1:])):return 'spacing'
        return 'in'
    def agree(t):
        return int(all(l.loc in it and all(l.words) and l.words==it[l.loc].words and
                not it[l.loc].breaks and it[l.loc].role=='L' for l in t))
    flow=[]
    used=[]
    audit=[]
    excluded=Counter()
    for tri in zip(ls,ls[1:],ls[2:]):
        u,m,b=tri
        if not part(m):continue
        state=admit(tri)
        meta=dict(sheet=m.sheet,page=m.page,section=m.section,group=m.group,hand=m.hand,loc=m.loc)
        flow.append(dict(**meta,state=state))
        if state!='in':continue
        top,ctr,bot=[rows[l.loc] for l in tri]
        ub,bb=blocks(u,top),blocks(b,bot)
        sure=agree(tri)
        for i,w in enumerate(m.words[1:-1],2):
            if not w:continue
            n=sum(c in 'ktpf' for c in w)
            if n==1 and not re.search(r'c[ktpf]h',w):target='high'
            elif n==0 and 'o' in w:target='o'
            else:continue
            if not valid(m,ctr,i):
                excluded[target,'unmapped']+=1
                continue
            uid=ctr[i]['word_id']
            items=sorted(letters[uid],key=lambda k:int(k['letter']))
            if ''.join(a['eva'] for a in items).replace('+','')!=w:
                excluded[target,'reading']+=1
                continue
            options=[a for a in items if a['eva'] in (list('ktpf') if target=='high' else ['o'])]
            if not options or (target=='high' and len(options)!=1):
                excluded[target,'unit']+=1
                continue
            e=options[0]
            if not int(e['pixels'] or 0) or not all(e[k] for k in ['x0','x1','y0','y1']):
                excluded[target,'empty']+=1
                continue
            x,y,X,Y=map(int,(e[k] for k in ['x0','y0','x1','y1']))
            if x>=X or y>=Y:
                excluded[target,'empty']+=1
                continue
            cx=(x+X)/2
            a,d=coverage(ub,cx),coverage(bb,cx)
            if a is None or d is None:
                excluded[target,'flanks']+=1
                continue
            assert uid==f'{m.loc}.w{i}'
            site=dict(**meta,kind=target,id=uid,letter=e['eva'],token=w,x=cx,y=(y+Y)/2,
                 trust=e['trust'],same3=sure,above=u.loc,below=b.loc,top=pack(a),bottom=pack(d))
            assert all(0<=presence(j,cx+dx)<=1 for dx in range(-81,82,3) for j in (a,d))
            used.append(site)
            excluded[target,'in']+=1
    assert len(set(r['id'] for r in used))==len(used)
    save('lines',flow)
    save('sites',used)
    save('flow',[dict(kind=k,stage=e,n=v) for (k,e),v in sorted(excluded.items())])
    print('lines', Counter(t['state'] for t in flow),'sites',excluded)
    print('by section',Counter((r['kind'],r['section']) for r in used))
    print('pages',len({r['page'] for r in used if r['kind']=='high'}),'sheets',len({r['sheet'] for r in used if r['kind']=='high'}))
    save('pages',[images[p] for p in sorted({t['page'] for t in used})])
    return used,images

def select(records,images):
    high=sorted([r for r in records if r['kind']=='high'],key=lambda t:sha('152place'+t['id']))
    used=set()
    qa=[]
    for i in range(8):
        for d,yes in [('top',1),('bottom',1),('top',0),('bottom',0)]:
            for t in high:
                if t['loc'] in used:continue
                x=t['x']
                p=segment(t,d)
                if (presence(p,x)>=.8 if yes else presence(p,x,20)==0):
                    used.add(t['loc'])
                    qa.append(dict(id=t['id'],direction=d,expected=yes,x=x,y=t['y'],page=t['page']))
                    break
    assert len(qa)==32
    result=[]
    for i,t in enumerate(sorted(qa,key=lambda r:sha('review152'+r['id'])),1):
        page=images[t['page']]
        x,y=round(t['x']),round(t['y'])
        l=max(0,x-197)
        j=max(0,y-175)
        w=min(394,int(page['width'])-l)
        h=min(350,int(page['height'])-j)
        rect=f'{l},{j},{w},{h}'
        result.append(dict(tag=f'z{i:02d}',**t,rect=rect,
                 url=page['url'].replace('full/full/',rect+'/full/')))
    save('targets',result)
    return result

def panels(rows,images):
    folder=Path(os.environ['BOARDS'])
    folder.mkdir(parents=True,exist_ok=True)
    for i,t in enumerate(rows):
        if i%4==0:
            base=Image.new('RGB',(844,782),'#172732')
            d=ImageDraw.Draw(base)
        p=images[t['page']]
        im=Image.open(io.BytesIO(checked(YALE/(p['oid']+'.jpg'),p['sha256'])))
        l,j,w,h=map(int,t['rect'].split(','))
        u,v=13+(i%2)*422,28+(i%4//2)*391
        base.paste(im.crop((l,j,l+w,j+h)),(u,v))
        a=t['x']-l+u
        b=t['y']-j+v
        d.text((u,v-24),t['tag']+'   '+t['direction'],fill='white',font_size=17)
        # Short marks outside the ink only.
        d.line((a,v-11,a,v+14),fill='#00cbea',width=3)
        d.line((a,v+h-15,a,v+h+8),fill='#00cbea',width=3)
        d.line((u-5,b,u+15,b),fill='#dc347f',width=3)
        d.line((u+w-15,b,u+w+5,b),fill='#dc347f',width=3)
        if i%4==3:base.save(folder/f'panel{i//4+1}.png')
if __name__=='__main__':
    records,images=build()
    panels(select(records,images),images)

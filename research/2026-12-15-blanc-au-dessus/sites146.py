"""Geometry and visual checks. No letter class or height is exported here."""
from pathlib import Path
from collections import defaultdict,Counter
from statistics import median
import csv,hashlib,io,os,re,sys,zipfile
if not __debug__:raise RuntimeError('Use Python without -O')
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
DEFAULT=HERE.parent/'2026-12-12-initiales-masquees/src'
MAPSHA='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
IMSHA='eeb16b8bf0b1edeab018469abb98310292208702e0a2a5e12e985facf0cf39f5'
YALE=Path(os.environ.get('YALE','.'))
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def checked(p,h):
    b=p.read_bytes()
    assert hashlib.sha256(b).hexdigest()==h,p
    return b
checked(DEFAULT/'corpus.py','8fa29f2d4c022b0937a698dfa29c65c58ebbd65f37de77599d957f0e60d13988')
sys.path.insert(0,str(DEFAULT))
import corpus
def save(name,rows):
    rows=list(rows)
    OUT.mkdir(exist_ok=True)
    with (OUT/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        t=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        t.writeheader()
        t.writerows(rows)
def read(name):
    with (OUT/(name+'.csv')).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def tab(z,name):
    with z.open('glyph-map/'+name+'.tsv') as f:
        yield from csv.DictReader(io.TextIOWrapper(f,encoding='utf8'),delimiter='\t')
def box(a):return tuple(int(a['ink_'+k]) for k in ['x0','y0','x1','y1'])
def xstart(row):return box(row[1])[0]
def mid(row):return median((box(b)[1]+box(b)[3])/2 for b in row.values())
def word(a):return a['reading'].replace(' ','').replace('+','')
def side(x,end):return 1 if x-end>=60 else -1 if x-end<=-60 else 0
def assemble():
    lines=corpus.read_ivt('ZL-char')[0]
    pgs={l.page for l in lines if l.sheet.startswith('T')}
    raw=corpus.read_pin(corpus.IVT/'ZL3b-n.txt').decode('latin1')
    ends={a[1] for r in raw.splitlines() if (a:=re.match(r'<([^,]+),.P0>\s+.*<\$>',r))}
    inv={r['url']:r for r in csv.DictReader(io.StringIO(checked(HERE.parent/'2026-12-15-encre-seule/inventory.csv',IMSHA).decode()))}
    bypage={}
    words=defaultdict(dict)
    chars=defaultdict(list)
    with zipfile.ZipFile(io.BytesIO(checked(YALE/'allen-glyph-map.zip',MAPSHA))) as z:
        for r in tab(z,'pages'):
            if r['image'] not in pgs:continue
            v=inv[r['iiif_image']]
            assert r['image']==v['page'] and all(v[k]==r[k] for k in ('sha256','height','width'))
            bypage[v['page']]=v
        for r in tab(z,'words'):
            if r['page'] not in pgs:continue
            assert r['page']==r['image'] and int(r['word']) not in words[r['locus']]
            words[r['locus']][int(r['word'])]=r
        for q in tab(z,'letters'):
            if q['image'] in pgs:chars[q['word_id']].append(q)
    assert pgs==set(bypage)
    def ok(u,v,up,lo):
        if v.page=='f115r':return 'mixed_page'
        if not (u.page==v.page and v.hand==u.hand=='3' and v.section==u.section=='S' and u.group==v.group=='B'):return 'metadata'
        if v.breaks or u.breaks:return 'gaps'
        if u.loc not in ends or int(v.loc.split('.')[1])-int(u.loc.split('.')[1])!=1:return 'intervening_or_unclosed'
        if len(up)<3 or len(lo)<5 or 1 not in up or 1 not in lo or max(up)!=len(u.words):return 'missing_boxes'
        z=up[max(up)]
        if box(z)[2]!=max(box(b)[2] for b in up.values()):return 'not_rightmost'
        if not u.words[-1] or u.words[-1]!=word(z):return 'uncertain_endpoint'
        if abs(xstart(up)-xstart(lo))>120 or not 32<=mid(lo)-mid(up)<=120:return 'line_geometry'
        return 'in'
    records=[]
    picked=[]
    letters={}
    sites=[]
    unavailable=Counter()
    for u,v in zip(lines,lines[1:]):
        if v.page not in pgs or v.role!='P' or v.opener:continue
        up,lo=words[u.loc],words[v.loc]
        state=ok(u,v,up,lo)
        item=dict(sheet=v.sheet,page=v.page,loc=v.loc,above=u.loc,status=state)
        records.append(item)
        if state=='in':picked.append((u,v,up,lo,item))
    assert len(records)==262
    perpage=Counter(v.page for _,v,_,_,_ in picked)
    positions=[]
    for u,v,up,lo,item in picked:
        if perpage[v.page]<4:
            item['status']='small_page'
            continue
        endpoint=box(up[max(up)])[2]
        positions.append(dict(**item,start=xstart(lo),end=endpoint,top_y=mid(up),this_y=mid(lo),
          end_word_id=up[max(up)]['word_id'],end_trust=up[max(up)]['trust']))
        for j,w in enumerate(v.words,1):
            if j==1 or not w or sum(c in 'kptf' for c in w)!=1 or re.search('c[kptf]h',w):continue
            if j not in lo or word(lo[j])!=w:
                unavailable['missing_word']+=1
                continue
            uid=lo[j]['word_id']
            pieces=sorted(chars[uid],key=lambda q:int(q['letter']))
            assert uid==f'{v.loc}.w{j}'
            if ''.join(q['eva'] for q in pieces).replace('+','')!=w:
                unavailable['reading']+=1
                continue
            hit=[e for e in pieces if e['eva'] in list('kptf')]
            if len(hit)!=1:
                unavailable['letter']+=1
                continue
            q=hit[0]
            if not q['pixels'] or int(q['pixels'])<=0 or any(not q[k] for k in ['x0','y0','x1','y1']):
                unavailable['empty']+=1
                continue
            x,y,X,Y=[int(q[k]) for k in ['x0','y0','x1','y1']]
            if x>=X or y>=Y:
                unavailable['empty']+=1
                continue
            mx=(x+X)/2
            if mx<xstart(lo)+80:
                unavailable['left']+=1
                continue
            assert uid not in letters
            sites.append(dict(sheet=v.sheet,page=v.page,loc=v.loc,word_id=uid,x=mx,trust=q['trust']))
            letters[uid]=(q,w)
    pages=[bypage[p] for p in sorted({v['page'] for v in positions})]
    return records,positions,sites,letters,pages,unavailable

def qa(lines,sites,pages):
    index={r['loc']:r for r in lines}
    images={q['page']:q for q in pages}
    used=set()
    wanted=[]
    priority=sorted(sites,key=lambda r:sha('146'+r['word_id']))
    for j in range(32):
        sign=(-1,1)[j%2]
        b=next(r for r in priority if r['loc'] not in used and side(r['x'],index[r['loc']]['end'])==sign)
        used.add(b['loc'])
        wanted.append(b)
    result=[]
    for j,b in enumerate(sorted(wanted,key=lambda r:sha('view146'+r['word_id'])),1):
        q=index[b['loc']]
        v=images[b['page']]
        x0=max(0,int(b['x'])-355)
        x1=min(int(v['width']),int(b['x'])+355)
        y0=max(0,int(q['top_y'])-137)
        y1=min(int(v['height']),int(q['this_y'])+100)
        chunk=f'{x0},{y0},{x1-x0},{y1-y0}'
        url=v['url'].replace('/full/full/','/'+chunk+'/full/')
        result.append(dict(tag=f'v{j:02d}',**b,oid=v['oid'],cx=b['x']-x0,cy=q['this_y']-y0,rect=chunk,url=url))
    return result

def create():
    records,lines,sites,letters,pages,missing=assemble()
    selected=qa(lines,sites,pages)
    save('inclusion',records)
    save('lines',lines)
    save('sites',sites)
    save('pages',pages)
    save('checkpoints',selected)
    save('coverage',[dict(pages=len(pages),lines=len(lines),sites=len(sites),lost=sum(missing.values()),**dict(sorted(missing.items())))])
    print('Lines',Counter(r['status'] for r in records))
    print(read('coverage'),Counter(r['trust'] for r in sites))
    print('Pages',Counter(r['page'] for r in lines))
if __name__=='__main__':create()

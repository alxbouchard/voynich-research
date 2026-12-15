"""Extract only the prescribed boxes from the scans. No model fitting here."""
from shapes144 import *
from dataclasses import dataclass
import io,os,re,zipfile,gzip,json
from functools import lru_cache

BASE=Path(os.environ['YALE'])
ZLSHA='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
IMSHA='eeb16b8bf0b1edeab018469abb98310292208702e0a2a5e12e985facf0cf39f5'
MAPSHA='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
CASES=set('a. d. e. o. o< q< l> r> y>'.split())
MODES=('box','mask')
TARGET='f115r'
FOLDS=list(zip('M1 M2 M3 M4 M5'.split(),'T1 T3 T4 T5 T6'.split()))

def meta():
    txt=checked(HERE.parents[1]/'voynich_20261028/data/ZL3b-n.txt',ZLSHA).decode('latin1')
    sheets={}
    data={}
    for i,line in enumerate(txt.splitlines(),1):
        m=re.match(r'<(f\w+)>',line)
        if m:
            h=dict(re.findall(r'\$(\w)=(.)',line))
            if h.get('H') in ('2','3','@') and h.get('L')=='B' and (h['Q'] in 'MT' or h['I']=='H'):
                sheets[m[1]]=h['Q']+h['B'],h['H']
                data[m[1]]={}
        m=re.match(r'<(f\w+)\.(\d+),.P0>',line)
        if m and m[1] in sheets:
            p=m[1]
            loc=p+'.'+m[2]
            assert loc not in data[p]
            data[p][loc]=(len(data[p])+1,i,'<%>' in line)
    assert len(sheets)==69 and len(data[TARGET])==45
    assert {p for p,(s,h) in sheets.items() if s=='T2'}=={'f104r','f104v','f115r','f115v'}
    assert all(int(k.split('.')[1])==a for k,(a,i,b) in data[TARGET].items())
    assert [data[TARGET][TARGET+'.'+n][1] for n in ('12','13','18','19')]==[8294,8297,8302,8305]
    assert {s for s,h in sheets.values() if s[0] in 'MT'}=={s for a,b in FOLDS for s in [a,b]}|{'T2'}
    return sheets,data

def tab(z,name):
    with z.open('glyph-map/'+name+'.tsv') as f:
        yield from csv.DictReader(io.TextIOWrapper(f,encoding='utf8'),delimiter='\t')

def registry(z):
    records=checked(HERE.parent/'2026-12-15-encre-seule/inventory.csv',IMSHA).decode()
    idx={r['url']:r for r in csv.DictReader(io.StringIO(records))}
    out={}
    for r in tab(z,'pages'):
        doc=idx[r['iiif_image']]
        assert all(doc[k]==r[k] for k in ('sha256','width','height'))
        out[r['image']]=doc
    return out

@lru_cache(maxsize=2)
def page(oid,sha,w,h):
    blob=checked(BASE/(oid+'.jpg'),sha)
    g=cv2.imdecode(np.frombuffer(blob,np.uint8),cv2.IMREAD_GRAYSCALE)
    assert g.shape==(int(h),int(w))
    return g

def load_masks(z,p):
    with np.load(io.BytesIO(z.read('glyph-map/masks/'+p+'.npz')),allow_pickle=False) as data:
        tags=list(map(str,data['words']))
        wid=data['word']
        assert np.all(np.diff(wid)>=0)
        limits=np.searchsorted(wid,np.arange(len(tags)+1))
        letter=data['letter']
        x=data['x']
        y=data['y']
        index={t:(a,b) for t,a,b in zip(tags,limits,limits[1:])}
        def lookup(t,j,bounds,amount):
            off,end=index[t]
            field=slice(off,end)
            use=letter[field]==j
            xx=x[field][use]
            yy=y[field][use]
            assert len(xx)==amount
            l,u,r,d=bounds
            assert (xx.min(),yy.min(),xx.max()+1,yy.max()+1)==bounds
            grid=np.full((d-u,r-l),255,np.uint8)
            grid[yy-u,xx-l]=0
            return grid
        return lookup

def eligibility(ls,j):
    prev=ls[j-1] if j else '^'
    post=ls[j+1] if j+1<len(ls) else '$'
    if prev in ('k','n','f') or post in ('k','n','f') or len(ls)<2:return None
    case=ls[j]+('<' if j==0 else '>' if j==len(ls)-1 else '.')
    if case not in CASES:return None
    return case,prev,post

@dataclass
class Item:
    name:str
    context:tuple
    rank:int
    shade:float
    box:object
    mask:object

def extract(part):
    sheets,loc=meta()
    wanted=[p for p,(s,h) in sheets.items() if
                (part=='cross' and s[0] in 'MT' and s!='T2')
                or (part=='herbal' and s[0] not in 'MT')
                or (part=='target' and s=='T2')]
    assert len(wanted)=={'cross':39,'herbal':26,'target':4}[part]
    with zipfile.ZipFile(io.BytesIO(checked(BASE/'allen-glyph-map.zip',MAPSHA))) as z:
        reg=registry(z)
        byword={r['word_id']:r for r in tab(z,'words') if r['page'] in wanted and r['locus'] in loc[r['page']]}
        lets=defaultdict(list)
        for item in tab(z,'letters'):
            tw=byword.get(item['word_id'])
            if not tw:continue
            assert tw['image']==item['image']
            lets[tw['page']].append(item)
        result={}
        log=[]
        inventory=[]
        for p in wanted:
            sheet,h=sheets[p]
            masks=None if part=='target' else load_masks(z,p)
            samples=[]
            cnt=Counter()
            for row in lets[p]:
                tag=row['word_id']
                word=byword[tag]
                rank,line,start=loc[p][word['locus']]
                idx=int(row['letter'])-1
                seq=word['reading'].split()
                assert seq[idx]==row['eva']
                e=eligibility(seq,idx)
                if not e:continue
                name,prev,post=e
                r=reg[row['image']]
                bounds=tuple(int(row[t]) for t in ('x0','y0','x1','y1'))
                x0,y0,x1,y1=bounds
                x=y=None
                ink=bg=dark=None
                if min(x1-x0,y1-y0)<10 or max(x1-x0,y1-y0)>100:
                    cnt['size']+=1
                else:
                    frame=page(r['oid'],r['sha256'],r['width'],r['height'])
                    patch=frame[y0:y1,x0:x1]
                    assert patch.shape==(y1-y0,x1-x0)
                    ink=contrast(patch)
                    v=np.sort(patch.ravel())
                    bg,dark=int(v[len(v)*9//10]),int(v[len(v)//10])
                    assert bg-dark==ink
                    if part!='target':
                        x=shape(patch)
                        y=shape(masks(tag,idx,bounds,int(row['pixels'])))
                        samples.append(Item(name,(prev,post),rank,ink,x,y))
                cnt['all']+=1
                cnt['box']+=x is not None
                cnt['mask']+=y is not None
                rec=dict(page=p,rank=rank,zl_line=line,start=int(start),word=tag,letter=idx+1,
                       case=name,prev=prev,following=post,trust=row['trust'],oid=r['oid'],
                       x0=x0,y0=y0,x1=x1,y1=y1,contrast='' if ink is None else int(ink))
                if part=='target':
                    rec.update(light='' if bg is None else bg,dark='' if dark is None else dark)
                else:
                    rec.update(box=int(x is not None),mask=int(y is not None))
                log.append(rec)
            result[p]=samples
            inventory.append(dict(page=p,sheet=sheet,hand=h,lines=len(loc[p]),eligible=cnt['all'],
                              size=cnt['size'],box=cnt['box'] if part!='target' else '',mask=cnt['mask'] if part!='target' else ''))
            del masks
        write(part+'_boxes',log)
        write(part+'_pages',inventory)
        page.cache_clear()
    if part=='target':assert all(not a for a in result.values())
    return result

def byclass(items,mode,low=0,high=1000):
    classes=defaultdict(list)
    for i in items:
        v=getattr(i,mode)
        if low<i.rank<=high and v is not None:classes[i.name].append(v)
    return classes
def references(data,mode,omit=()):
    lookup,_=meta()
    buf=defaultdict(list)
    for p,items in data.items():
        k=lookup[p][0]
        assert k[0] in 'MT' and k!='T2'
        if k not in omit:buf[k].extend(items)
    assert len(buf)==10-len(omit)
    refs=[reference([byclass(v,mode) for k,v in sorted(buf.items()) if k[0]==q]) for q in 'MT']
    ax=axis(*refs)
    assert set(ax)==CASES
    return ax
def segments(items,mode,ax):
    return [projected(byclass(items,mode,u,v),ax) for u,v in [(0,12),(12,18),(18,30)]]

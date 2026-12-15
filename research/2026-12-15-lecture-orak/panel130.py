"""Prepare masked central-sign panels. Never use the class masks for the image content."""
from pathlib import Path
from collections import defaultdict,Counter
import re,csv,json,gzip,zipfile,io,hashlib,os,math,sys,random
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
YALE=Path(os.environ.get('YALE','.'))
ATA=Path(os.environ.get('ATA','.'))
SRC=HERE.parent/'2026-12-12-unites-de-lecture/references/allen-2026-11-22'
IV=HERE.parents[1]/'voynich_20261028/data'
def digest(s):
    return hashlib.sha256(s).hexdigest()

def put(name,rows):
    OUT.mkdir(exist_ok=True)
    with (OUT/name).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def inventory():
    pages,words=json.load(gzip.open(SRC/'register.json.gz'))
    z=YALE/'allen-glyph-map.zip'
    byword=defaultdict(list)
    if z.is_file():
        with zipfile.ZipFile(z) as f:
            data=f.read('glyph-map/letters.tsv')
        assert digest(data)=='a1db678831f4b914f764a9a83b30e5a00a065928ac5bc58449596dcd8dc8fe23'
        for r in csv.DictReader(io.StringIO(data.decode()),delimiter='\t'):
            byword[r['word_id']].append(r)
    else:
        raise FileNotFoundError(z)
    return pages,words,byword

def candidate_pool(pages,words,boxes):
    src=[(IV/f).read_text(encoding='latin1') for f in ('IT2a-n.txt','ZL3b-n.txt')]
    rows=[]
    for key,v in sorted(words.items()):
        loc,j=key.rsplit('.w',1)
        match=re.search('o[rs]a',v['eva'])
        if not match or v['image'] in {'f33v','f67r','f68r'}:
            continue
        pat=r'^<'+re.escape(loc)+r',.P0> +(.+)'
        iz=[re.search(pat,raw,re.M) for raw in src]
        if not all(iz):
            continue
        fields=[re.sub(r'<[^>]*?>','.',line[1]).strip('.').split('.') for line in iz]
        if not all(len(b)>=int(j) and b[int(j)-1]==v['eva'] for b in fields):
            continue
        rc=boxes[key]
        # Only horizontal prose with explicit numbered pages outside the large foldouts.
        if v['image'] in {'f116v','f57v','f67v','f68v','f69r','f69v+f70r','f70v-part',
                           'f70v-part-2','f71v+f72r','f72v-part','f72v-part-2','f73r'}:
            continue
        if ''.join(t['eva'] for t in rc)!=v['eva'] or any(not t['x0'] for t in rc):
            continue
        t=rc[match.start()+1]
        x,y,p,q=[int(t[n]) for n in ('x0','y0','x1','y1')]
        if not (10<=p-x<=66 and 16<=q-y<=86 and int(rc[match.start()]['x0'])<x<int(rc[match.start()+2]['x0'])):
            continue
        rows.append((key,v['image'],(x+p)/2,(y+q)/2,max(68,q-y+14),0,t['eva'],'reference',v['eva']))
    return rows

def readpanel():
    pages,words,boxes=inventory()
    cases=candidate_pool(pages,words,boxes)
    print('eligible',Counter(x[6] for x in cases))
    cases.sort(key=lambda r:digest(('blind130|'+r[0]).encode()))
    n=min(18,min(sum(v[6]==j for v in cases) for j in 'rs'))
    selected=[s for j in 'rs' for s in [v for v in cases if v[6]==j][:n]]
    # Use centers on the original Yale image. Rotation in degrees clockwise.
    selected.extend([
        ('f67r1.12.w1.3','f67r',2032,2160,75,155,'s','wheel','sosaiir'),
        ('f67r1.12.w1.7','f67r',1921,2113,75,155,'r','wheel','sosaiir'),
        ('f67r1.13.w2.3','f67r',1683,2336,75,120,'r','wheel','dar'),
        ('f67r1.17.w2.1','f67r',614,1899,75,0,'s','wheel','sal'),
        ('f67r1.18.w2.1','f67r',686,1543,75,-26,'s','wheel','sar'),
        ('f67r1.18.w2.3','f67r',742,1572,75,-26,'r','wheel','sar'),
        ('f67r1.15.w1.5','f67r',959,2547,75,54,'s','target','sheosam'),
        ('f68r2.2.w8.2','f68r',4265,562,68,0,'r','transfer','oram'),
        ('f33v.11.w4.2','f33v',1024.5,1479,68,0,'r','transfer','oram')])
    cfg=[]
    ids=[]
    for q,seed in enumerate((13061215,13073907)):
        r=list(range(len(selected)))
        random.Random(seed).shuffle(r)
        ids.append({a:j+1 for j,a in enumerate(r)})
    for i,(loc,name,x,y,size,angle,letter,task,w) in enumerate(selected):
        page=pages[name]
        image=page['url'].split('/')[5]+'.jpg'
        assert digest((YALE/image).read_bytes())==page['sha256'],name
        cfg.append(dict(id1=ids[0][i],id2=ids[1][i],loc=loc,task=task,eva=w,center=letter,
                        x=x,y=y,size=size,cw=angle,image=image,source=page['url'],sha256=page['sha256']))
    rows=sorted(cfg,key=lambda z:z['id1'])
    put('panel.csv',rows)
    files(rows)
    print('panel',len(rows))

def files(rows):
    for j in (1,2):
        order=sorted(rows,key=lambda z:int(z['id'+str(j)]))
        with (ATA/f'plan{j}.tsv').open('w') as f:
            for v in order:
                assert digest((YALE/v['image']).read_bytes())==v['sha256']
                print(YALE/v['image'],v['x'],v['y'],v['size'],v['cw'],sep='\t',file=f)

if __name__=='__main__':
    if '--existing' in sys.argv:
        files(list(csv.DictReader((OUT/'panel.csv').read_text().splitlines())))
    else:
        readpanel()

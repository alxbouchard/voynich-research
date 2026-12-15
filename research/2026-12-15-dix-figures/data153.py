"""Inputs for the ten-to-ten test. Character alternatives precede segmentation."""
import csv,hashlib,itertools,json,os,random,re,string,sys,unicodedata
from collections import Counter,defaultdict
from pathlib import Path
if not __debug__:raise RuntimeError('Use Python with assertions')
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
PINS={'ZL3b':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
      'IT2a':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'}
GROUPS={'ckh':'K','cth':'T','cph':'P','cfh':'F','ch':'C','sh':'S'}
HOLD=(1,6)  # zero based
OTHER=tuple(i for i in range(10) if i not in HOLD)
ROWS=tuple(range(10))
MODEL=('stream','word')
UNITS=('eva','groups')
MODES=tuple(itertools.product(PINS,MODEL,UNITS,('LR','RL'),('straight','reverse')))
AZ=string.ascii_lowercase

def checked(p,h):
    b=p.read_bytes()
    assert hashlib.sha256(b).hexdigest()==h,p
    return b

def write(name,rows):
    OUT.mkdir(exist_ok=True)
    rows=list(rows)
    with (OUT/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def read(name):
    with (OUT/(name+'.csv')).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))

def records(e):
    p=HERE.parents[1]/'voynich_20261028/data'/(e+'-n.txt')
    for no,line in enumerate(checked(p,PINS[e]).decode('latin1').splitlines(),1):
        m=re.fullmatch(r'<(f\d+[rv])\.(\d+),.(\w\w)>\s+(\S+)',line)
        if not m:continue
        f,n,t,raw=m.groups()
        yield dict(edition=e,page=f,n=int(n),role=t,source_line=no,reading=raw)

def raw(e):
    a,b,u,v=[],[],[],[]
    for r in records(e):
        p,t,n=r['page'],r['role'],r['n']
        if p=='f75v' and t=='Ln':a.append(r)
        if p=='f75v' and t=='L0':u.append(r)
        if p=='f76r':
            b.append(r)
            if t=='L0':v.append(r)
    assert [r['n'] for r in a]==list(range(18,38))
    assert [r['n'] for r in b]==list(range(1,57))
    assert [r['n'] for r in u]==[2,4,6,8,9,11]
    assert [r['n'] for r in v]==[4,7,10,14,18,22,27,31,37]
    assert [r['n'] for r in b if r['reading'].endswith('<$>')]==[38,43,50,56]
    return a,b,u,v

def clean(s):
    return re.sub(r'@\d+;','?',s.removeprefix('<%>').removesuffix('<$>'))

def labels(e):
    a=raw(e)[0]
    b=[re.sub('[.,]','',r['reading']) for r in a]
    assert all(re.fullmatch('[a-z]+',v) for v in b)
    return list(zip(b[::2],b[1::2],strict=True))

def isolate(e):
    a,b,u,v=raw(e)
    packs=[[]]
    for r in b[:38]:
        if r['role']=='L0':packs.append([])
        else:
            assert r['role']=='P0'
            packs[-1].append(r)
    assert [len(x) for x in packs]==[3,2,2,3,3,3,4,3,5,1]
    return packs

def text_options(word):
    atoms=re.findall(r'\[[a-z?]:[a-z?]\]|[a-z?]',word)
    assert ''.join(atoms)==word and atoms,word
    return [tuple(sorted(set(AZ if '?' in a else a.strip('[]').replace(':','')))) for a in atoms]

def expand(word):
    return [''.join(t) for t in itertools.product(*text_options(word))]

def words(rows):
    for r in rows:
        for chunk in clean(r['reading']).split('.'):
            # All possible contiguous subruns between optional boundaries.
            v=chunk.split(',')
            for i in range(len(v)):
                for j in range(i+1,len(v)+1):
                    yield from expand(''.join(v[i:j]))

def glue(rows):
    return ''.join(re.sub(r'[.,]','',clean(r['reading'])) for r in rows)

def grouped(s,k):
    if k=='eva':return s
    assert k=='groups'
    return re.sub('c[kptf]h|ch|sh',lambda m:GROUPS[m[0]],s)

def sources(e,k,direction):
    return [tuple(grouped(t,k)[::1 if direction=='straight' else -1] for t in pair) for pair in labels(e)]

def targets(rows,model,k):
    options=expand(glue(rows)) if model=='stream' else words(rows)
    return sorted({grouped(s,k) for s in options})

def prepare(mode,idx):
    e,m,k,axis,d=mode
    p=isolate(e)
    if axis=='RL':p=p[::-1]
    return sources(e,k,d),{i:targets(p[i],m,k) for i in idx}

def metadata(mode):
    return dict(zip(('edition','model','units','order','letters'),mode,strict=True))

def inventory():
    allrows=[]
    blocks=[]
    lids=[]
    for e in PINS:
        a,b,u,v=raw(e)
        allrows+=sorted(a+b+u,key=lambda r:r['source_line'])
        for i,p in enumerate(isolate(e)):
            blocks.append(dict(edition=e,block=i+1,after=v[i-1]['reading'] if i else '',
                               start=p[0]['n'],end=p[-1]['n'],lines=len(p),
                               characters=len(text_options(glue(p)))))
        for i,(x,y) in enumerate(labels(e)):
            lids.append(dict(edition=e,rank=i+1,top=a[2*i]['reading'],bottom=a[2*i+1]['reading'],
                            top_flat=x,bottom_flat=y,held=int(i in HOLD)))
    assert labels('ZL3b')==labels('IT2a')
    for k in UNITS:
        q=sources('IT2a',k,'straight')
        abc=lambda idx:set(''.join(''.join(q[i]) for i in idx))
        assert abc(HOLD)<=abc(OTHER)
    write('sources',allrows)
    write('blocks',blocks)
    write('labels',lids)
    print('inventory',len(allrows),len(blocks),len(lids))

if __name__=='__main__':inventory()

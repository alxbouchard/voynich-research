"""Sources and classes declared before comparing any supports."""
import csv, hashlib, json, re
from collections import Counter, defaultdict
from pathlib import Path
from functools import lru_cache

if not __debug__:
    raise RuntimeError('Assertions required')
HERE = Path(__file__).resolve().parent
OUT = HERE / 'resultats'
IVT = HERE.parents[1] / 'voynich_20261028/data'
RINGS = HERE.parent / '2026-11-17-oteos-anneaux-zodiaque/ANNEAUX.json'
PINS = {
    'notices.csv':'8a7af27f926a6321631fa8cb8343759c94dcf8d4bc5f712dee64f0b0978b7ea8',
    'sources.csv':'d87833430e69ed534f44e8c10313dfed789b86668f5aa3c9f4b19a50708af92a',
    'ANNEAUX.json':'31830255508ae69b0d231afeb239001fa77c020e475d93fd122bc35b3a85951c',
    'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
    'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
}
EDITIONS = ('IT','ZL')
MODES = ('literal','branches','k3','k4')
BOOKS = ('IT','ZL','both')
TABLES = ('AT','D','A','T')


def checked(path):
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest()==PINS[path.name]
    return data


def read(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def save(name, rows, keys=None):
    rows=list(rows)
    OUT.mkdir(exist_ok=True)
    with (OUT/(name+'.csv')).open('w', encoding='utf8', newline='') as f:
        w=csv.DictWriter(f, fieldnames=keys or list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


for fn in ('notices.csv','sources.csv'):
    checked(HERE/fn)
NOTICES = read(HERE/'notices.csv')
SIGNS = tuple(r['id'] for r in NOTICES if r['panels'])
assert SIGNS == tuple('AR TA GE CA LE VI LI SC SA PI'.split())
PAGES = {p:r['id'] for r in NOTICES for p in r['panels'].split()}
assert len(PAGES)==12
BITS = {s:1<<i for i,s in enumerate(SIGNS)}


def names(mask):
    return ' '.join(s for s in SIGNS if mask & BITS[s])


def schema():
    groups = defaultdict(list)
    for r in NOTICES:
        for code,key in [('D','domicile'),('A','attribution'),('T','temperament')]:
            if r['panels'] and r[key]:
                groups[code+'_'+r[key]].append(r['id'])
    return {label:sum(BITS[s] for s in ss) for label,ss in sorted(groups.items()) if len(ss)>1}


SUPPORTS = schema()
assert {code:names(mask) for code,mask in SUPPORTS.items()} == {
    'D_mars':'AR SC','D_venus':'TA LI','D_mercurius':'GE VI','D_jupiter':'SA PI',
    'A_luna':'AR CA SC','A_venus':'TA LI','A_mercurius':'GE SA',
    'T_fle':'CA LE SC PI','T_mel':'TA GE VI'}


def roles(table):
    return {r:m for r,m in SUPPORTS.items() if r[0] in table}


def rings():
    ref = json.loads(checked(RINGS))
    data = {}
    for ed,fn in zip(EDITIONS, ('IT2a-n.txt','ZL3b-n.txt')):
        lines=checked(IVT/fn).decode('latin1').splitlines()
        part={}
        for n,line in enumerate(lines,1):
            head=re.match(r'<(f\w+)>\s*(.*)',line)
            if head:
                page=head[1]
                if page in PAGES:
                    assert '$I=Z' in head[2] and '$H=4' in head[2]
            m=re.fullmatch(r'<(f\w+)\.(\d+),@Cc>\s*(.*)',line)
            if not m or m[1] not in PAGES:
                continue
            assert page==m[1]
            loc=page+'.'+m[2]
            clean=re.sub(r'<![^>]*>','',m[3]).strip()
            assert loc not in part and ref[ed][loc]['texte']==clean
            raw=clean.split('.')
            assert '' not in raw
            part[loc]=(PAGES[page],n,tuple(raw))
        assert set(part)==set(ref[ed]) and len(part)==36
        data[ed]=part
    assert tuple(data['IT'])==tuple(data['ZL'])
    return data


@lru_cache(None)
def forms(raw, mode):
    if mode=='literal':
        return (raw,) if re.fullmatch('[a-z]+',raw) else ()
    assert mode in MODES
    raw=re.sub(r'\{([a-z]+)\}',r'\1',raw)
    if not re.fullmatch('[a-z]+(,[a-z]+)*',raw):
        return ()
    p=raw.split(',')
    if mode=='branches':
        return tuple(sorted({''.join(p[i:j]) for i in range(len(p)) for j in range(i+1,len(p)+1)}))
    width=int(mode[1])
    w=''.join(p)
    return tuple(sorted({w[i:i+width] for i in range(len(w)-width+1)}))


def index(part,mode):
    hits=defaultdict(list)
    unclear=defaultdict(list)
    for loc,(s,n,fields) in part.items():
        for j,raw in enumerate(fields,1):
            key=loc+'/'+str(j)
            for v in forms(raw,mode):
                hits[s,v].append(key)
            if not forms(raw,'literal'):
                unclear[s].append(key)
    m=defaultdict(int)
    for s,w in hits:
        m[w]|=BITS[s]
    return dict(m),hits,unclear


def merged(a,b):
    return {z:a[z]&b[z] for z in sorted(a.keys()&b.keys()) if a[z]&b[z]}


def corpus(mode,data):
    indexed={ed:index(data[ed],mode) for ed in EDITIONS}
    masks={ed:r[0] for ed,r in indexed.items()}
    masks['both']=merged(masks['IT'],masks['ZL'])
    return masks,indexed


def books(book):
    return EDITIONS if book=='both' else (book,)

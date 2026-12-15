"""Local data and transformations. No network, optimizer or third-party code execution."""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
from collections import Counter,defaultdict
import csv,json,math,hashlib,os,random,itertools,sys,zipfile,re,unicodedata
if not __debug__:
    raise RuntimeError('Run with assertions enabled')
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
REF=Path(os.environ['KNAPP'])
CD=Path(os.environ['PLACE_91'])
sys.path.insert(0,str(HERE.parent/'2026-12-12-initiales-masquees/src'))
import corpus as iv
COMMIT='3400038e63a4ce1f84e470e0969b9e9b8abfcdeb'
BOOKS={'Czech 1613':'ces1613','Latin Vulgate':'latVUC','German 1912':'deu1912',
       'English KJV':'eng-kjv','Hebrew MT (no marks)':'hebwlc'}
PINS={'latVUC':'e9414a60cc1787669c5a299482da4917905546951d4cdce55b0553222e67285b',
      'ces1613':'4e2fa0a9035e33f535a38d93501d292e4b300c78521e1b7abff52cbaaa811b19',
      'deu1912':'c31d8377cc93abb94a178d99cea7b5851f33e4616396aa9f7d07f209bfb649b3',
      'eng-kjv':'8db5f956138a848a811f4e62b8f30ab3ef71c8d136559f919ac9ec5346b1b441',
      'hebwlc':'c672ff5b556aab92ed299b3fa41d80d34c4ad828d770c01a10ee84a5cec1418c',
      'round15':'c4c3aeea8d88f6424990d3b91152adf8e4b62b1436d4a5240ede26b2773ecd22'}


def write(f,rows):
    assert rows
    path=OUT/f
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf8',newline='') as out:
        dest=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        dest.writeheader()
        dest.writerows(rows)


def dump(f,x):
    path=OUT/f
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(x,sort_keys=True,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def read(f):
    with (OUT/f).open(encoding='utf8',newline='') as inp:
        return list(csv.DictReader(inp))


def source(tag):
    if tag=='round15':
        f=REF/'round15.json'
        if not f.exists():
            f=REF/'round15.json.txt'
    else:
        f=(CD if tag=='latVUC' else REF)/(tag+'_vpl.zip')
    assert iv.digest(f.read_bytes())==PINS[tag],tag
    return f


def tables():
    obj=json.loads(source('round15').read_bytes())
    assert len(obj['results'])==25
    for record in obj['results']:
        g=record['genome']
        assert not g['keep_first'] and g['end'] in '1234'
        marks={x:g['split'][x] for x,a in g['acts'].items() if a=='split'}
        aliases={g['merge'][x] for x,a in g['acts'].items() if a=='merge'}
        assert len(marks)<=9 and len(set(marks)&aliases)<=3
        assert not (set(g['acts'])|set(g['alt'].values())|aliases)&set('1234')
        assert not set(marks)&set(g['alt'].values())
    return obj


@lru_cache(None)
def words(tag,start=None):
    with zipfile.ZipFile(source(tag)) as z:
        text=z.read(tag+'_vpl.txt').decode('utf-8-sig')
    if start:
        j=text.index('\n'+start+' 1:1 ')
        text=text[j+1:]
    text=re.sub(r'^\S+ \d+:\d+\s*','',text,flags=re.M)
    text=''.join(ch for ch in unicodedata.normalize('NFD',text)
                 if unicodedata.category(ch)!='Mn').lower()
    return [w for w in re.findall(r'\w+',text) if not w.isdigit()]


def apply_rules(seq,g,seed):
    """Independent implementation of Knapp and Zora's forward rule format."""
    assert len(seq)%8==0 and not g['keep_first']
    rng=random.Random(seed)
    def letter(c):
        a=g['acts'].get(c,'keep')
        assert c not in '1234' and a in {'keep','drop','merge','split','vary'}
        if a=='drop':
            return ''
        if a=='merge':
            return g['merge'][c]
        if a=='split':
            return c+g['split'][c]
        if a=='vary' and rng.random()>=.5:
            return g['alt'][c]
        return c
    out=[]
    for i in range(0,len(seq),8):
        row=[''.join(letter(c) for c in w) for w in seq[i:i+8]]
        row[0]=(g['start'] or '')+row[0]
        row[-1]+=g['end']
        out.append(row)
    return out


def controls(with_rows=False):
    for r in tables()['results']:
        tag=BOOKS[r['text']]
        for offset in ((80000,160000,176000,240000) if tag=='hebwlc' else (80000,160000,240000)):
            sample=words(tag)[offset:offset+8000]
            assert len(sample)==8000
            salt=f'122-{r["seed"]}-{offset}'
            rows=apply_rules(sample,r['genome'],salt)
            rng=random.Random(salt+'/hide')
            letters=sorted(set(''.join(''.join(row) for row in rows)))
            sub=dict(zip(letters,rng.sample('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz',len(letters))))
            obfuscated=[[''.join(sub[c] for c in w) for w in row] for row in rows]
            interior=[w for row in obfuscated for w in row[1:7] if w]
            marks={sub[c] for c in letters if c in '1234'}&set(''.join(interior))
            edges={(w[i-1],x) for w in interior for i,x in enumerate(w) if x in marks}
            assert len(edges)<=9 and len({b for b,m in edges})==len(edges)
            tails=[row[-1][-1] for row in obfuscated]
            assert set(tails)=={sub[r['genome']['end']]}
            label=dict(book=tag,seed=r['seed'],offset=offset)
            if with_rows:
                yield label,obfuscated,tails[0],rng
            else:
                yield label,interior,marks,edges,tails,rng

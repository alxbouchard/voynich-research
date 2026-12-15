"""Pin the witnesses and represent one opening per notice or illustrated face."""
from pathlib import Path
from collections import Counter,defaultdict
from dataclasses import dataclass
import os,sys,hashlib,json,csv,re,html,unicodedata,random,itertools,math

assert __debug__
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
WORK=Path(os.environ.get('CIRCA','.'))
sys.path.insert(0,str(HERE.parent/'2026-12-12-initiales-masquees/src'))
import corpus as iv

PINS={
'tac.html':'f14fc02aca971e641acc2bc0b57e4ae96d57eb1634e386670cb2633e4baccfcb',
'fr.txt':'d67318e24cc8c463f6dda8bb006c24a2b6aed6462756b9b69f7222072d749c6c',
'corpus.json':'c251598bbab3f9f93de40a72d4e039c17f52ce079dd95e86c7322f9a2283893b',
'dorveaux.csv':'414dce10a877115ac3fa1470b8f3be76bedfb767462defcfc8d524f7fa292b82'}
write=iv.write_csv
dump=iv.dump
SIZE=12
SEED=12961215


def source(p):
    b=p.read_bytes()
    assert hashlib.sha256(b).hexdigest()==PINS[p.name],p
    return b.decode('utf8')


def digest(a):
    return hashlib.sha256(json.dumps(a,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def load(p):
    return json.loads(p.read_text())


def read(p):
    return list(csv.DictReader(p.read_text().splitlines()))


@dataclass(frozen=True)
class Unit:
    item:str
    words:tuple
    block:str=''
    group:str=''
    hand:str=''
    locations:tuple=()
    gaps:tuple=()
    page:str=''


def tac():
    # The HTML envelope includes per-request data. Pin the entire main body.
    raw=(WORK/'tac.html').read_text(encoding='utf8')
    s=raw[raw.index('<main'):raw.index('</main>')]
    assert hashlib.sha256(s.encode('utf8')).hexdigest()=='5273c8060d8555075cd188ccafe7b93bd4ff662fb21575540e5e268c07124421'
    a=re.split(r'<p class="mb-6">\[([0-9]{3}[rv])\]</p>',s)[1:]
    seq=[]
    labels=Counter(a[::2])
    n=Counter()
    for k,v in zip(a[::2],a[1::2],strict=True):
        par=re.findall(r'<p style="text-align:justify;width:640px;text-indent:50px">(.*?)</p>',v,re.S)
        assert par
        s=html.unescape(re.sub(r'<[^>]*>','',re.sub('<sup.*?</sup>','',' '.join(par),flags=re.S)))
        s=re.sub(r'^\s*\.[xivlc]+\.\s+','',s,flags=re.I)
        n[k]+=1
        item=k+('.'+str(n[k]) if labels[k]>1 else '')
        seq.append(Unit(item,tuple(re.findall('[a-z]+|[0-9]+',s.lower()))[:24],page=k))
    assert len(seq)==204 and seq[116].item=='060v' and len({a.item for a in seq})==204
    return seq


def french_windows():
    s=source(WORK/'fr.txt')
    t=list(csv.DictReader(source(HERE/'dorveaux.csv').splitlines()))
    assert len(t)==227
    starts=[]
    for r in t[1:]:
        m=re.search(r'(?<!\d)'+r['paragraphe']+r'\b[,.]?\s*',s[40700:363550])
        starts.append((40700+m.start(),40700+m.end()))
    assert all(k<q for (j,k),(q,p) in zip(starts,starts[1:]))
    seq=[]
    for m,r in enumerate(t[1:]):
        if r['lacune_visible']=='début':
            continue
        nr=int(r['paragraphe'])
        beg=starts[m][1]
        end=starts[m+1][0] if m+1<len(starts) else s.index('GLOSSA r R E',beg)
        x=s[beg:end]
        # Stop before a following numbered paragraph, note, or detected title.
        x=re.split(r'(?<!\S)(?:'+str(nr+1)+r'|1)\.\s+|(?<!\S)[A-ZÀ-Þ][A-ZÀ-Þ \[\]]{2,}\s*$',x)[0]
        x=re.sub(r'\((?:Fol[^)]*|Foi\.[^)]*|sic)\)\.?',' ',x)
        x=re.sub(r'(?<=\w)-\s+(?=[a-zà-ÿ])','',x)
        x=x.replace('œ','oe').replace('Œ','OE').replace('æ','ae').replace('Æ','AE')
        x=''.join(a for a in unicodedata.normalize('NFD',x.lower()) if not unicodedata.combining(a))
        x=x.translate(str.maketrans('','','[]'))
        ws=tuple(re.findall('[a-z]+',x))[:24]
        seq.append(Unit(str(nr),ws,page=r['vue_iiif']))
    assert len(seq)==222
    return seq


def macer():
    x=json.loads(source(HERE.parent/'2026-11-18-opcheor-paralleles/latin/corpus.json'))
    assert len(x)==77
    return [Unit(str(i),tuple(words[:24])) for i,words in enumerate(x.values(),1)]


def standards():
    return dict(tac=tac(),circa=french_windows(),macer=macer())


def manuscript(tr,policy):
    pages=defaultdict(list)
    for line in iv.read_ivt(tr+'-char',policy=policy)[0]:
        if line.section=='H':
            pages[line.page].append(line)
    seq=[]
    for name,lines in pages.items():
        a=lines[0]
        assert a.role=='P' and a.opener and {r.sheet for r in lines}=={a.sheet}
        ws=[]
        loc=[]
        gaps=[]
        for r in lines:
            gaps.extend(len(ws)+g for g in r.breaks if len(ws)+g<24)
            loc.extend(f'{r.loc}/{i+1}' for i in range(len(r.words)))
            ws.extend(r.words)
        seq.append(Unit(name,tuple(ws[:24]),a.sheet,a.group,a.hand,tuple(loc[:24]),tuple(gaps),name))
    assert len(seq)==127 and min(len(r.words) for r in seq)==24
    return seq


def parts(seq):
    a=[r for r in seq if r.group=='A' and r.hand=='1']
    tr=[r for r in a if r.block[0] in 'ABC']
    te=[r for r in a if r.block[0] not in 'ABC']
    b=[r for r in seq if r.group=='B' and r.hand=='2']
    assert a==tr+te and {r.block for r in tr}.isdisjoint(r.block for r in te)
    assert [len(x) for x in [tr,te,a,b,seq]]==[45,50,95,20,127]
    return {'fit':tr,'check':te,'main':a,'hand2':b,'all':seq}


def provenance(name,seq,cut):
    for i,r in enumerate(seq):
        yield dict(source=name,item=r.item,page=r.page,sheet=r.block,hand=r.hand,group=r.group,
                portion=('fit' if i<cut else 'check') if not r.block or r.hand=='1' else 'other',
                length=len(r.words[:12]),next_length=len(r.words[12:]),missing=r.words[:12].count(None),
                gaps=' '.join(map(str,r.gaps)),sha256=digest(r.words),
                loci=' '.join(r.locations),first=' '.join(x or '?' for x in r.words[:12]) if r.block else '')


if __name__=='__main__':
    for key,seq in standards().items():
        print(key,len(seq),Counter(len(x.words) for x in seq))
        print([(r.item,r.words[:8]) for r in seq if len(r.words)<12][:15])
        print([r for r in seq if r.item=='1077'][:1])

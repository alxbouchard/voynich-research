"""Common complete P0 rows, deterministic segmentation, shared with the verifier."""
from preuve140 import *
sys.path.insert(0,str(BASE.parent/'2026-12-12-initiales-masquees/src'))
import corpus as iv
pin=BASE.parent/'2026-12-12-initiales-masquees/resultats/01-inventaire/split.json'
assert dig(pin.read_bytes())=='95ca26b3da049277cfca7414cc985ad8c755b6e26a99fd1f0bf9ec4b5c9b5f12'
assert dig(Path(iv.__file__).read_bytes())=='8fa29f2d4c022b0937a698dfa29c65c58ebbd65f37de77599d957f0e60d13988'
SPLIT={s:k for k,v in json.loads(pin.read_bytes()).items() if k in ('fit','test') for s in v}
OMIT={'A2','E3','M1','T6'}


def rows():
    zs={l.loc:l for l in iv.read_ivt('ZL-char')[0] if l.sheet not in OMIT}
    return [l for l in iv.read_ivt('IT-char')[0] if l.sheet not in OMIT and l.loc in zs and all(l.words)
            and all(getattr(l,k)==getattr(zs[l.loc],k) for k in ('words','breaks','hand','group','sheet'))]


def dissect(lines):
    usage=defaultdict(set)
    for l in lines:
        for w in l.words:usage[w].add(l.folio)
    bank=[]
    for l in lines:
        for mask in [False,True]:
            pos=0
            for j in range(len(l.words)+1):
                done=j==len(l.words)
                invalid=not done and (len(l.words[j])<2 or (mask and len(usage[l.words[j]])<2))
                if done or j in l.breaks or invalid:
                    if j-pos>=2:
                        bank.append(dict(loc=l.loc,page=l.page,folio=l.folio,sheet=l.sheet,hand=l.hand,g=l.group,
                                         fold=SPLIT[l.sheet],recurrent=int(mask),start=pos+1,end=j,
                                         text=' '.join(l.words[pos:j])))
                    pos=j+int(invalid)
    return bank


def scopes(bank):
    for mask in [0,1]:
        available=[r for r in bank if r['recurrent']==mask]
        for k in [None,'g','fold','page']:
            for v in sorted({r[k] for r in available} if k else {'all'}):
                rows=[q for q in available if k is None or q[k]==v]
                yield ('repeat' if mask else 'full')+'-'+v,rows


def texts(group):
    return [r['text'].split() for r in group]


def endpoints(lines):
    seen=[]
    for l in lines:
        for j,(x,y) in enumerate(zip(l.words,l.words[1:]),1):
            if j in l.breaks:continue
            if x.endswith('kain') or y.startswith('chckh'):
                seen.append(dict(loc=l.loc,leftpos=j,group=l.group,fold=SPLIT[l.sheet],page=l.page,
                                 left=x,right=y,kain=int(x.endswith('kain')),ch=int(y.startswith('ch')),
                                 chckh=int(y.startswith('chckh'))))
    return seen


def independent_edges(segments):
    # Each distinct immediate character pair needs at least one indivisible template.
    return len({(l[-1],r[0]) for row in segments for l,r in zip(row,row[1:])})


def tally(tag,rows,obj):
    group=texts(rows)
    c,active=bounds(group,obj)
    edge_floor=independent_edges(group)
    assert edge_floor<=c['upper']
    return dict(name=tag,recurrent=rows[0]['recurrent'],
                varieties=''.join(sorted({r['g'] for r in rows})),faces=len({r['page'] for r in rows}),
                sheets=len({r['sheet'] for r in rows}),edge_floor=edge_floor,**c)


def verify_cases():
    lines=rows()
    assert len(lines)==937
    bank=dissect(lines)
    assert read(OUT/'segments.csv')==[{k:str(v) for k,v in r.items()} for r in bank]
    assert read(OUT/'attaches.csv')==[{k:str(v) for k,v in r.items()} for r in endpoints(lines)]
    logs=[]
    stored=restore('preuves/faces')
    topics=[]
    for tag,group in scopes(bank):
        if tag.split('-')[1].startswith('f') and tag.split('-')[1]!='fit':
            wc=stored[tag]
        else:
            wc=restore('preuves/'+tag)
        logs.append(tally(tag,group,wc))
        topics.append(tag)
    assert len(topics)==len(set(topics))
    assert read(OUT/'bornes.csv')==[{k:str(v) for k,v in r.items()} for r in logs]
    print(len(logs),'certified instances')


if __name__=='__main__':verify_cases()

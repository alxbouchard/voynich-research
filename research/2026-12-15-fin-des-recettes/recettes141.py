"""Boundaries, readings and held-out marker fit. Inputs are the repo's public IVTFF copies."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations, permutations, product
from math import comb
import random, csv, hashlib, sys, re, json
from fractions import Fraction

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
OUT=BASE/'resultats'
RESEARCH=BASE.parent
REF=RESEARCH/'2026-11-18-paires-ingredients/notices/paragraphes.json'
SRC=RESEARCH/'2026-12-12-initiales-masquees'
sys.path.insert(0,str(SRC/'src'))
import corpus as iv
if not __debug__:raise RuntimeError("Assertions required")


def checked(path,pin):
    raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==pin
    return raw

checked(Path(iv.__file__),'8fa29f2d4c022b0937a698dfa29c65c58ebbd65f37de77599d957f0e60d13988')
SEEN=json.loads(checked(REF,'9069339d82bb3c480d7053b3eaaccda9f12c89dc0b3b03a64ef855d086397b02'))
SPLIT=json.loads(checked(SRC/'resultats/01-inventaire/split.json','95ca26b3da049277cfca7414cc985ad8c755b6e26a99fd1f0bf9ec4b5c9b5f12'))
G={s:g for g in ('fit','test') for s in SPLIT[g]}
assert {s for s in G if s.startswith('T') and G[s]=='test'}=={'T1','T5'}


def write(name,rows):
    rows=list(rows)
    OUT.mkdir(exist_ok=True)
    with (OUT/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        o=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        o.writeheader()
        o.writerows(rows)


def read(name):
    with (OUT/(name+'.csv')).open(newline='',encoding='utf8') as f:return list(csv.DictReader(f))


def parse_version(x):
    data={}
    book=[]
    current=[]
    valid=False
    for n,line in enumerate(iv.read_pin(iv.IVT/iv.FNS[x]).decode('latin1').splitlines(),1):
        page=iv.PAGE.match(line)
        if page:
            assert not current
            attrs=dict(iv.META.findall(line))
            valid=attrs.get('I')=='S' and attrs.get('Q')=='T'
            if valid:
                sheet='T'+attrs['B']
                hand=re.search(r'\$H=(.)',line)[1]
        elif valid and line.startswith('<f'):
            loc,body=line[1:].split('>',1)
            body=body.strip()
            assert loc not in data and loc.split(',')[1][1]=='P'
            if '@H=' in body:hand=iv.HAND.search(body)[1]
            assert not current if body.startswith('<%>') else current
            current.append(loc)
            data[loc]=(body,n,sheet,hand)
            if body.endswith('<$>'):
                book.append(current)
                current=[]
    assert not current and book==SEEN['H' if x=='IT' else 'ZL']
    return book,data


def words(block,x,mode,store):
    return tuple(iv.split_fields(store[x][s][0],x+'-char',mode)[0] for s in block)


def setting():
    books,store={},{}
    for x in ('IT','ZL'):books[x],store[x]=parse_version(x)
    aligned=[p for p in books['IT'] if p in books['ZL']]
    assert aligned==SEEN['accord'] and len(aligned)==261 and sum(map(len,aligned))==972
    for p in aligned:
        assert all(store['IT'][l][2:]==store['ZL'][l][2:] for l in p)
        assert len(p)>=2
    return aligned,store


def certain(it,zl,x):
    return it if x=='IT' or (x=='both' and it==zl) else zl if x=='ZL' else None


def samples():
    pq,store=setting()
    versions=defaultdict(list)
    for p in pq:
        _,_,s,_=store['IT'][p[-1]]
        last=[(line[-1] if line else None) for line in words(p,'IT','strict',store)[-3:]]
        other=[(line[-1] if line else None) for line in words(p,'ZL','strict',store)[-3:]]
        for x in ['IT','ZL','both']:
            a=tuple(certain(i,j,x) for i,j in zip(last,other))
            if a[-1] and a[-2]:
                versions[x].append((p[-1],s,a[-1],a[-2],a[-3] if len(a)>=3 else None))
    return versions


def features(w):
    return [('word',w)]+[('end',w[-n:]) for n in range(1,min(len(w),4)+1)]


def choose(pairs):
    gain=Counter()
    for _,s,a,b,_ in pairs:
        assert G[s]=='fit'
        gain.update(features(a))
        gain.subtract(features(b))
    winner=min(gain,key=lambda x:(-gain[x],x[0]!='word',-len(x[1]),x[1]))
    return winner if gain[winner]>0 else ('none','')


def hit(x,feature):
    kind,m=feature
    if kind=='word':return int(m==x)
    return int(kind=='end' and x.endswith(m))


def score(pairs,feature):
    a=sum(hit(x[2],feature) for x in pairs)
    b=sum(hit(x[3],feature) for x in pairs)
    triple=[x for x in pairs if x[4]]
    net=sum(hit(x[2],feature)-2*hit(x[3],feature)+hit(x[4],feature) for x in triple)
    res=dict(n=len(pairs),last=a,previous=b,only_last=sum(hit(x[2],feature) and not hit(x[3],feature) for x in pairs),
             only_previous=sum(hit(x[3],feature) and not hit(x[2],feature) for x in pairs),
             gain=a-b,rate=round((a-b)/len(pairs),6),triples=len(triple),
             third_last=sum(hit(x[4],feature) for x in triple),
             second_last=sum(hit(x[3],feature) for x in triple),
             true_last=sum(hit(x[2],feature) for x in triple),gap=net,
             gap_rate=round(net/len(triple),6) if triple else '')
    return res


def passed(pairs,feature):
    test=[r for r in pairs if G[r[1]]=='test']
    rates=score(test,feature)
    return int(10*rates['gain']>=rates['n'] and rates['triples']>0 and 20*rates['gap']>=rates['triples']
               and all(score([r for r in test if r[1]==s],feature)['gain']>0 for s in ('T1','T5')))


def fake(pairs,j,arm):
    rng=random.Random(1415000+j)
    sheets=sorted(set(r[1] for r in pairs))
    keys=[]
    while len(keys)<len(sheets):
        w=''.join(rng.choices('acdefghiklmnopqrsty',k=3))
        if w not in keys:keys.append(w)
    target=('end' if arm=='suffix' else 'word',keys[0])
    rows=[]
    for si,s in enumerate(sheets):
        active=[r for r in pairs if r[1]==s]
        implant=set(rng.sample(range(len(active)),(len(active)+2)//4))
        for j,(loc,b,a,p,c) in enumerate(active):
            tail=[a,p]+([c] if c else [])
            rng.shuffle(tail)
            side=rng.randrange(2)
            if arm!='plain' and j in implant:
                if arm=='suffix':tail[0]+=keys[0]
                elif arm=='shifting':tail[0]=keys[si]
                elif arm=='mixed':tail[side]=keys[0]
                elif arm=='word':tail[0]=keys[0]
                else:raise ValueError(arm)
            rows.append((loc,b,tail[0],tail[1],tail[2] if c else None))
    return rows,target


def controls():
    result=[]
    for x,pairs in samples().items():
        for j in range(100):
            for arm in ('word','suffix','mixed','plain','shifting'):
                new,target=fake(pairs,j,arm)
                f=choose([v for v in new if G[v[1]]=='fit'])
                check=passed(new,f)
                result.append(dict(version=x,trial=j,arm=arm,mark=target[1] if arm!='plain' else '',
                                   selected=f[1],kind=f[0],pass_rule=check,
                                   recovered=int(f==target and check) if arm in ('word','suffix') else ''))
    return result


def gate(logs):
    report=[]
    for x in ('IT','ZL','both'):
        for arm in ('word','suffix','mixed','plain','shifting'):
            r=[v for v in logs if v['version']==x and v['arm']==arm]
            assert len(r)==100
            selected=sum(int(v['pass_rule']) for v in r)
            count=sum(int(v['recovered']) for v in r) if arm in ('word','suffix') else ''
            ok=count>=90 if count!='' else selected<=5
            report.append(dict(version=x,arm=arm,passed=selected,recovered=count,gate=int(ok)))
    return report


if __name__=='__main__':
    trial=controls()
    write('implantations',trial)
    report=gate(trial)
    write('etalonnage',report)
    for log in report:print(*log.values())

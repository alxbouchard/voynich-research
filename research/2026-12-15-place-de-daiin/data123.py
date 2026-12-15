"""Pinned panels and deletion tasks. No answer-dependent feature construction."""
from pathlib import Path
import os,sys,re,json,html,random,zipfile
from collections import Counter
from dataclasses import dataclass
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'resultats'
sys.path.insert(0,str(ROOT.parent/'2026-12-12-initiales-masquees/src'))
sys.path.insert(0,str(ROOT.parent/'2026-12-08-message-ou-generateur'))
import corpus as iv
from commun import normaliser

if not __debug__:
    raise RuntimeError("Run without -O")


@dataclass(frozen=True)
class Choice:
    line:iv.Line
    slots:tuple[int,...]
    start:int
    stop:int
    reduced:tuple
    answer:int


def prepare(lines,target):
    records=[]
    counts=Counter(lines=len(lines))
    for l in lines:
        seq=l.words
        n=len(seq)
        counts['fields']+=n
        m=seq.count(target)
        counts['tokens']+=m
        if m==0:
            counts['absent']+=1
            continue
        if m>1:
            counts['multiple']+=1
            counts['tokens_in_multiple']+=m
            continue
        i=seq.index(target)
        a,b=i,i+1
        while a>0 and l.pair(a-1):
            a-=1
        while b<n and l.pair(b-1):
            b+=1
        if i==a or i==b-1:
            counts['edge']+=1
            continue
        slots=tuple(j for j in range(a+1,b-1) if 3*j//n==3*i//n)
        assert i in slots
        if len(slots)==1:
            counts['trivial']+=1
            continue
        counts['eligible']+=1
        red=seq[:i]+seq[i+1:]
        assert all(red[j-1] and red[j] for j in slots)
        records.append(Choice(l,slots,a,b,red,slots.index(i)))
    assert counts['tokens']==sum(counts[t] for t in ('tokens_in_multiple','edge','trivial','eligible'))
    assert counts['lines']==sum(counts[t] for t in ('absent','multiple','edge','trivial','eligible'))
    assert len({l.loc for l in lines})==len(lines)
    return records,dict(counts)


def verify_deletion(r,t):
    for i,j in enumerate(r.slots):
        rebuilt=r.reduced[:j]+(t,)+r.reduced[j:]
        assert (rebuilt==r.line.words)==(i==r.answer)
        new=iv.Line(r.line.loc,r.line.sheet,r.line.page,r.line.group,r.line.hand,r.line.section,
                    r.line.role,r.line.opener,rebuilt,r.line.breaks)
        newlist,_=prepare([new],t)
        u=newlist[0]
        assert (u.reduced,u.start,u.stop,u.slots,u.answer)==(r.reduced,r.start,r.stop,r.slots,i)


def fold(sheet):
    return int(iv.digest(('place123|'+sheet).encode())[:8],16)%5


def latin():
    folder=Path(os.environ['VOYNICH_REFS'])
    def load(p,h):
        raw=p.read_bytes()
        assert iv.digest(raw)==h
        return raw
    def para(x):
        k=x.tag.split('}')[-1]
        if k in ('note','head','sic','del','figure'):
            return ''
        if k=='foreign':
            return ' '
        return (x.text or '')+''.join(para(y)+(y.tail or '') for y in x)
    def clean(text):
        return [w for w in map(normaliser,text.split()) if w]
    c=load(folder/'celsus.xml','a4a5194ba38a7efd5192d20f2a7b696f4fa64105010eb629aa7c35255a935145')
    body=ET.fromstring(c).find('.//{*}body')
    c=clean(' '.join(para(p) for p in body.findall('.//{*}p')))
    h=load(folder/'coquina-a.html','03ee06d988fc73f37ce93183ef128d8786f6f5506e5c4e7ea255ec18e9df3e5e')
    h=re.sub(r'<span class="pagina"[^>]*>.*?</span>'," ",h.decode("utf-8-sig").splitlines()[266])
    ps=re.findall(r'<p>(.*?)</p>',h)
    k=[w for p in ps for w in clean(html.unescape(re.sub(r'<[^>]+>','',p)))]
    assert (len(c),len(ps),len(k))==(101674,171,8661)
    vul=Path(os.environ['PLACE_91'])/'latVUC_vpl.zip'
    load(vul,'e9414a60cc1787669c5a299482da4917905546951d4cdce55b0553222e67285b')
    with zipfile.ZipFile(vul) as z:
        v=z.read('latVUC_vpl.txt').decode('utf-8-sig')
    v=clean(re.sub(r'^\S+ \d+:\d+\s*','',v,flags=re.M))
    return {'Celse':c[:36000],'Coquina':k,'Vulgate':v[:36000]}


def panels():
    z=iv.read_ivt('ZL-char')[0]
    it=iv.read_ivt('IT-char')[0]
    lookup={l.loc:l for l in it}
    match={l.loc for l in z if l.loc in lookup and
           (l.words,l.breaks)==(lookup[l.loc].words,lookup[l.loc].breaks)}
    for name,seq in latin().items():
        ls=[]
        p=0
        for j,l in enumerate(z):
            if p+len(l.words)>len(seq):
                break
            nxt=p+len(l.words)
            sheet=f'{name}:{j//80}'
            ls.append(iv.Line(f'{name}-{p+1}',sheet,sheet,'-','-','-','-',False,tuple(seq[p:nxt])))
            p=nxt
        yield name,ls,'et',set()
    raw=iv.read_pin(iv.ROOT/'voynich_phase6/data/timm_generated_text.txt').decode()
    rows=[tuple(r.split()) for r in raw.splitlines() if r.strip() and not r.startswith('#')]
    ls=[iv.Line(f't-{i+1}',f't{i//29}',f't{i//29}','-','-','-','-',False,w) for i,w in enumerate(rows)]
    yield 'Timm',ls,'daiin',set()
    yield 'ZL',z,'daiin',match
    yield 'IT',it,'daiin',match


def panelset():
    for name,ls,t,match in panels():
        records,count=prepare(ls,t)
        for r in records:
            verify_deletion(r,t)
        skip={r.line.loc for r in records}
        if t=='et':
            ids=sorted(random.Random(123540).sample(range(len(records)),190))
            records=[records[i] for i in ids]
        background=[l for l in ls if l.loc not in skip]
        count['selected']=len(records)
        count['folds']=dict(Counter(str(fold(r.line.sheet)) for r in records))
        count['sheets']=len({r.line.sheet for r in records})
        count['same']=sum(r.line.loc in match for r in records)
        count['sizes']=dict(Counter(str(len(r.slots)) for r in records))
        assert len(count['folds'])==5
        yield name,t,match,background,records,count


if __name__=='__main__':
    for name,*_,count in panelset():
        print(name,count)

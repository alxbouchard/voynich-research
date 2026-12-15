"""Prepare a reference independent of the new Hebrew targets, and word-order-blind inputs."""
import sys,os,json,csv,hashlib,math,itertools,random,collections
from pathlib import Path

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'2026-12-15-la-lettre-double'))
import bound126 as prev
from bound126 import h,UDHR,rk,bare,flat,spell,fp,books,getbook
import numpy as np

OUT=ROOT/'resultats'
FIT=6889
N=17496
TARGET='aked menora ralbag ramban semag baale yashar'.split()
PILOT=['abud','ran']
ALPHA=h.ALPHA
assert len(ALPHA)==22 and __debug__
BASE='ABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890'
AUX=Path(os.environ['WORK_127'])
AUX.mkdir(exist_ok=True,parents=True)


def seed(*parts):
    return int.from_bytes(hashlib.sha256(('127|'+'|'.join(map(str,parts))).encode()).digest()[:4],'big')


def digest(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()


def read_file(r):
    file=UDHR/r['file']
    assert digest(file)==r['sha256']
    js=h.load(file)
    assert js['actualLanguage']=='he' and js['title']==r['title'] and js['versionTitle']==r['version']
    text=js['text']
    if r['work'] in ['aked','ramban','yashar']:
        text=text['']
    return [h.normal(w,22) for s in flat(text) for w in bare(s)]


def raw_ref():
    for k,ws in books():
        if k!='kuz_ar':
            yield k, spell(ws,22)
    for k,sha in prev.INPUTS.items():
        if k.endswith('_ar'):
            continue
        f=UDHR/(k+'.json')
        assert digest(f)==sha
        yield k,[h.normal(w,22) for s in flat(h.load(f)['text']) for w in bare(s)]


def windows(ws,n=5):
    if len(ws)<n:
        return
    for i in range(len(ws)-n+1):
        yield tuple(ws[i:i+n])


def trim_overlap(ws,held):
    erase=set()
    hits=0
    for i,w in enumerate(windows(ws)):
        if w in held:
            erase.update(range(i,i+5))
            hits+=1
    seq=[w if i not in erase else '' for i,w in enumerate(ws)]
    assert not any(g in held for g in windows(seq))
    return seq,hits,len(erase)


def check_records():
    pages,_,_,_=rk.get('B')
    seen=[]
    cuts=set()
    for p,ws in pages.items():
        cuts.add(len(seen))
        for w in ws:
            if '*' in w:
                cuts.add(len(seen))
                continue
            seen.append(w)
        if p=='f84v':
            assert len(seen)==FIT
    assert len(seen)==N and FIT in cuts
    cuts.discard(N)
    return seen,cuts


def write_temporary(path,ws):
    path.write_text('\n'.join(ws)+'\n',encoding='utf8')
    return fp(ws)


def material():
    catalog=h.read(ROOT/'editions.csv')
    new=[]
    held=set()
    targets={}
    for r in catalog:
        k=r['work']
        ws=read_file(r)
        assert set(''.join(ws))<=set(ALPHA)
        part=ws[:N]
        if k=='chasid':
            assert len(part)==67
        else:
            assert len(part)==N
            targets[k]=write_temporary(AUX/(k+'.words'),part)
            held.update(windows(part))
        new.append(dict(work=k,role='development' if k in PILOT else 'test' if k in TARGET else 'too_short',
                        available=len(ws),used=0 if k=='chasid' else N,sha_words=fp(part)))
    assert set(targets)==set(PILOT+TARGET)
    h.write(OUT/'sample.csv',new)
    refs=[]
    table=[]
    for k,ws in raw_ref():
        assert set(''.join(ws))<=set(ALPHA)
        words,matches,removed=trim_overlap(ws,held)
        table.append(dict(work=k,words=len(ws),matching_five=matches,deleted=removed,
                         left=len(words)-removed,sha_before=fp(ws),sha_after=fp(words)))
        refs+=words+['']
    assert len(table)==14
    attr=write_temporary(AUX/'reference.words',refs)
    h.write(OUT/'reference.csv',table)
    val,cuts=check_records()
    out=dict(reference=attr,targets=targets,breaks=sorted(cuts),clear=fp(val),types5=len(held))
    h.dump(OUT/'layout.json',out)
    print(len(refs),sum(r['deleted'] for r in table),len(held),len(cuts),flush=True)


def layout():
    return h.load(OUT/'layout.json')


def load_words(name):
    t=layout()
    ws=(AUX/(name+'.words')).read_text(encoding='utf8').splitlines()
    assert fp(ws)==(t['reference'] if name=='reference' else t['targets'][name])
    return ws


def conceal(ws,tag,mode='equal',letters=ALPHA):
    # Choice of letters is independent of their text frequency.
    assert len(letters)==22 and len(ws)==N
    rng=random.Random(seed('hide',tag,mode))
    chars=list(letters)
    if mode!='once':
        chars+=rng.sample(chars,12)
    rng.shuffle(chars)
    key=dict(zip(BASE,chars))
    alph={a:[s for s in key if key[s]==a] for a in letters}
    chars_late=[a for a in letters if len(alph[a])==2][:3]
    ct=[]
    for i,w in enumerate(ws):
        ready=[]
        for a in w:
            poss=alph[a]
            if len(poss)==1:
                s=poss[0]
            elif mode=='late' and a in chars_late:
                s=poss[1] if i>=FIT and rng.random()<.014 else poss[0]
            elif mode=='unequal':
                s=poss[0] if rng.random()<.8 else poss[1]
            else:
                s=rng.choice(poss)
            ready.append(s)
        rng.shuffle(ready)
        ct.append(''.join(ready))
    assert all(sorted(w)==sorted(key[t] for t in y) for w,y in zip(ws,ct,strict=True))
    return ct,key


def bag(w):
    return ''.join(sorted(w))


if __name__=='__main__':
    material()

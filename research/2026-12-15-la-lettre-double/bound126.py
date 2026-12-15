"""Independent witnesses and length-preserving double-sign constraints."""
import sys
from pathlib import Path
DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(DIR.parent/'2026-12-15-profils-de-repetition'))
from transfer125 import *
from fractions import Fraction as F
from functools import lru_cache
OUT=DIR/'resultats'
K=4000
SIZES=[27,22]
SIGNS='ABCDEFGHIJKLMNOPQRSTUVWXYZ123456789'
assert len(SIGNS)==35
INPUTS={
 "guide_he": "d89236b734387a40a5d16743a28632c2bb4da4b15e2b73b38f352622bd03c994",
 "guide_ar": "601847e4aff5525db16e3199b245efc12d64d3a886231f9134754bf535858762",
 "orchot": "e5a23b31298b4395ff4e6f7ccd4ca92c80e876f04f532e90a447582905b4fa39",
 "deot_heart": "6bfa725dc0a03871e2db2679155c4bc4f1e05edccce8ee3e2dc56cb0588fc45c",
 "foods": "c8778b6fa46aad39d2693d64529e824971443e3a0e7ea43f50d637ab25742345",
 "species": "fb6e7bb99301a3786bb31f5793668b39595121eeba157e23252c7cfe47dc2e46",
 "sabbath": "1c60c7edd4936001913468b58e183df8ea741154c9aa86618325d205c37e707b",
 "emunot": "0089367d19edd9ac5a7e717e2aa39e9040db003c289b795596fa5b65c9871e9e",
 "legal": "997ecccdd2eae1ad393f1ccede42602d4eee7537938e50fc299e9ca50004992f"
}
URLS={
 "guide_he": "https://storage.googleapis.com/sefaria-export/json/Jewish%20Thought/Rishonim/Guide%20for%20the%20Perplexed/Hebrew/Moreh%20Nevuchim%2C%20translated%20by%20Ibn%20Tibon.json",
 "guide_ar": "https://storage.googleapis.com/sefaria-export/json/Jewish%20Thought/Rishonim/Guide%20for%20the%20Perplexed/Hebrew/Judeo%20Arabic%2C%20Paris%2C%201856%20%5Bjrb%5D.json",
 "orchot": "https://storage.googleapis.com/sefaria-export/json/Musar/Rishonim/Orchot%20Tzadikim/Hebrew/Torat%20Emet%20357.json",
 "deot_heart": "https://storage.googleapis.com/sefaria-export/json/Jewish%20Thought/Rishonim/Duties%20of%20the%20Heart/Duties%20of%20the%20Heart/Hebrew/Chovat%20Halevavot%2C%20Warsaw%201875.json",
 "foods": "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Kedushah/Mishneh%20Torah%2C%20Forbidden%20Foods/Hebrew/Torat%20Emet%20363.json",
 "species": "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Zeraim/Mishneh%20Torah%2C%20Diverse%20Species/Hebrew/Torat%20Emet%20363.json",
 "sabbath": "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Zemanim/Mishneh%20Torah%2C%20Sabbath/Hebrew/Torat%20Emet%20363.json",
 "emunot": "https://storage.googleapis.com/sefaria-export/json/Jewish%20Thought/Rishonim/HaEmunot%20veHaDeot/Hebrew/Emunot%20we-Deot%3B%20Leipzig%2C%201864..json",
 "legal": "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Taharah/Mishneh%20Torah%2C%20Defilement%20by%20Leprosy/Hebrew/Torat%20Emet%20363.json"
}
MASK_SEED=126101


def public_inputs():
    records=[]
    for k,pin in INPUTS.items():
        path=UDHR/(k+'.json')
        assert rk.digest_bytes(path)==pin
        s=h.load(path)
        assert s['actualLanguage']==('jrb' if k=='guide_ar' else 'he')
        words=[w for fragment in flat(s['text']) for w in bare(fragment)]
        records.append(dict(id=k,file=path.name,sha256=pin,language=s['actualLanguage'],work=s['title'],
                    version=s['versionTitle'],license=s.get('license',''),source=s.get('versionSource',''),
                    url=URLS[k],n=len(words),sha_words=fp(words)))
        yield k,words
    h.write(OUT/'sources.csv',records)


def parts(words):
    yield 0,words
    for i in range(len(words)//K):
        yield i+1,words[i*K:(i+1)*K]


def spell(ws,n):
    return [h.normal(w,n) for w in ws]


def counts(ws):
    return Counter(s for w in ws for s,v in Counter(w).items() if v>=2 and s!='*')


def highest(c):
    k=max(c.values(),default=0)
    return (sorted(a for a,n in c.items() if n==k) or ['-'])[0],k


def raw(work,unit,index,ws):
    c=counts(ws)
    s,count=highest(c)
    assert count<=len(ws)
    return dict(work=work,unit=unit,block=index,n=len(ws),sign=s,count=count,
                ties=' '.join(sorted(a for a in c if c[a]==count)),M=round(count/len(ws),9),sha256=fp(ws))


def bylength(ws):
    n=Counter(map(len,ws))
    hits=defaultdict(Counter)
    for w in ws:
        if len(w) in LENS:
            for s in set(w):
                if s!='*' and w.count(s)>=2:
                    hits[s][len(w)]+=1
    return n,hits


def train():
    table=[]
    maxima={}
    limits={}
    best=F(0)
    who=[]
    for k,ws in books():
        if k=='kuz_ar':
            continue
        for n in SIZES:
            for ix,sub in parts(spell(ws,n)):
                r=raw(k,n,ix,sub)
                table.append(r)
                m=F(r['count'],r['n'])
                if m>best:
                    best=m
                    who=[]
                if m==best:
                    who.append((k,n,ix,r['sign']))
                lens,hits=bylength(sub)
                for a,per in hits.items():
                    for l,num in per.items():
                        if lens[l]<100:
                            continue
                        key=(n,a,l)
                        v=F(num,lens[l])
                        if maxima.get(key,F(0))<v:
                            maxima[key]=v
                            limits[key]=dict(size=n,letter=a,length=l,words_with_repeat=num,total=lens[l],work=k,block=ix)
    assert len({r['work'] for r in table})==6
    for n in SIZES:
        alphabet=h.ALPHA+(h.FINAL if n==27 else '')
        for letter in alphabet:
            for l in LENS:
                key=(n,letter,l)
                if key not in limits:
                    limits[key]=dict(size=n,letter=letter,length=l,words_with_repeat=0,total=1,work='',block='')
    h.write(OUT/'learn.csv',table)
    h.write(OUT/'length_limits.csv',[limits[k] for k in sorted(limits)])
    h.dump(OUT/'ceiling.json',dict(numerator=best.numerator,denominator=best.denominator,value=float(best),
                                 attained=who,blocks_per_size=sum(r['unit']==27 and r['block']>0 for r in table)))
    print('ceiling',best,float(best),who,'rows',len(table))


@cache
def frozen():
    p=h.load(OUT/'ceiling.json')
    b=F(p['numerator'],p['denominator'])
    d=defaultdict(dict)
    for r in h.read(OUT/'length_limits.csv'):
        d[(int(r['size']),r['letter'])][int(r['length'])]=F(int(r['words_with_repeat']),int(r['total']))
    assert len(d)==49 and all(set(v)==set(LENS) for v in d.values())
    return b,d


def excess(amount,total,f):
    return max(0,amount-total*f.numerator//f.denominator)


def byletter(ws,signal):
    lens,hits=bylength(ws)
    candidates=[]
    for (n,letter),v in frozen()[1].items():
        gap=[excess(hits[signal][k],lens[k],v[k]) for k in LENS]
        candidates.append(dict(size=n,letter=letter,gap=sum(gap),**{'excess'+str(k):x for k,x in zip(LENS,gap)}))
    best=min(z['gap'] for z in candidates)
    return candidates,dict(gap_by_length=best,best=' '.join(f"{r['size']}:{r['letter']}" for r in candidates if r['gap']==best),
         **{'length'+str(k):lens[k] for k in LENS},**{'hits'+str(k):hits[signal][k] for k in LENS})


def assess(k,n,i,ws,extra=None):
    r=raw(k,n,i,ws)
    a,v=byletter(ws,r['sign'])
    r.update(gap=excess(r['count'],r['n'],frozen()[0]),**v)
    if extra is not None:
        extra.extend(dict(work=k,unit=n,block=i,**z) for z in a)
    return r


if __name__=='__main__':
    train()

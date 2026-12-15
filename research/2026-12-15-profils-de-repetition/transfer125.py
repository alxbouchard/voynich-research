"""Challenge the modern legal-text neighbourhood with historical witnesses and simulations."""
from versions125 import *
import unicodedata as ud
import html
sys.path.insert(0,str(HERE.parent/'2026-12-15-place-de-daiin'))
from data123 import latin
from simulate import sim_data,generator_module
PINS={
 'kuz_heb':'44772dffa4fd9de9f702ecf03b13bba6aae08d6e3524abe136ad09b76096013a',
 'torat':'58a7f09a81cb415ab9b51ec6d3adb7d32d2d22ffa4eeac115d37de9b249e1619',
 'ikkarim':'cc8f3f3c39b459de554fa7a0c8528f21e3c51b79ac298b61c920e182844e0fcc',
 'sefer':'1789532638ccecfd52044d0f9999b50d785b8426a900dc5733534f105eb09ddc',
 'kuz_ar':'c3dda830cce8cb66c098dd19e6ec89c27196e0ca79992eb60fffba85d3ba2527',
}
ADDRESSES={
 "torat": "https://storage.googleapis.com/sefaria-export/json/Halakhah/Rishonim/Torat%20HaAdam/Hebrew/Mossad%20Harav%20Kook%2C%20Jerusalem%201963.json",
 "kuz_heb": "https://storage.googleapis.com/sefaria-export/json/Jewish%20Thought/Rishonim/Kuzari/Hebrew/Sefer%20haKuzari%20-%20Project%20Ben-Yehuda.json",
 "kuz_ar": "https://storage.googleapis.com/sefaria-export/json/Jewish%20Thought/Rishonim/Kuzari/Hebrew/Kitab%20al%20Khazari%20%5Bjrb%5D.json",
 "sefer": "https://storage.googleapis.com/sefaria-export/json/Halakhah/Sifrei%20Mitzvot/Sefer%20HaChinukh/Hebrew/Sefer%20HaChinukh%20--%20Torat%20Emet.json",
 "ikkarim": "https://storage.googleapis.com/sefaria-export/json/Jewish%20Thought/Rishonim/Sefer%20HaIkkarim/Hebrew/Sefer%20Ha-%27ikkarim.json"
}
N=1275
REPS=1000


def flat(a):
    if isinstance(a,str):
        yield a
    else:
        assert isinstance(a,(dict,list))
        for v in (a.values() if isinstance(a,dict) else a):
            yield from flat(v)


def bare(s):
    s=html.unescape(re.sub(r'<[^>]*>',' ',s))
    s=''.join(c for c in ud.normalize('NFD',s) if not ud.category(c).startswith('M'))
    s=re.sub(r"""(?<=[א-ת])["'׳״](?=[א-ת])""",'',s)
    return re.findall('[א-ת]+',s)


def getbook(k):
    f=UDHR/(k+'.json')
    assert rk.digest_bytes(f)==PINS[k]
    j=h.load(f)
    assert j['actualLanguage']==('jrb' if k=='kuz_ar' else 'he')
    body=j['text']
    if k=='sefer':
        body=body['']
    if k=='ikkarim':
        body=[body[f'Maamar {i}'][''] for i in range(1,5)]
    return [w for s in flat(body) for w in bare(s)]


def books():
    for k in PINS:
        yield k,getbook(k)
    yield 'WLC',[w for verses in h.wlc().values() for words in verses.values() for w in words]
    yield 'MT',[w for words in h.maimonides(True).values() for w in words]


def simulated():
    raw=iv.read_pin(iv.ROOT/'voynich_phase6/data/timm_generated_text.txt').decode()
    yield 'Timm',[w for l in raw.splitlines() if l.strip() and not l.startswith('#') for w in l.split()]
    data,hold,*_=iv.load_corpus(h.CD)
    lines=data['ZL']
    train=[l for l in lines if l.sheet not in hold]
    test=[l for l in lines if l.sheet in hold]
    gen=generator_module()
    for seed in range(125400,125430):
        a,b,_=sim_data(train,test,seed,gen)
        idx={l.loc:l for l in a+b}
        assert {l.page for l in lines if l.page in PAGES}==set(PAGES)
        yield 'copy'+str(seed),[iv.printable(w,'ZL') for l in lines if l.page in PAGES
                                for w in idx[l.loc].words if w]


def panels():
    for k,ws in books():
        for n in [27,22]:
            yield k,str(n),[h.normal(w,n) for w in ws]
    for k,ws in latin().items():
        yield k,'latin',ws
    idx=rk.get('B')[0]
    for k,pgs in [('RK',PAGES),('RK20',PAGES[:20]),('RK23',PAGES[20:])]:
        yield k,'cur',[w for p in pgs for w in idx[p]]
    for k,ws in simulated():
        yield k,'eva',ws
        yield k,'cur',[w for w in map(convert,ws) if '*' not in w]


def sources():
    rows=[]
    for k,url in ADDRESSES.items():
        f=UDHR/(k+'.json')
        assert rk.digest_bytes(f)==PINS[k]
        j=h.load(f)
        rows.append(dict(file=f.name,bytes=f.stat().st_size,sha256=PINS[k],book=j['title'],
                         edition=j['versionTitle'],language=j['actualLanguage'],license=j.get('license',''),
                         origin=j.get('versionSource',''),Sefaria_export=url))
    h.write(OUT/'books.csv',rows)


def transfer(refs,N,prefix=''):
    if not prefix:
        sources()
    queries=[]
    rows=[]
    names=[r.name for r in refs]
    j=names.index('heb')
    assert refs[j].n==N
    rr=matrices([refs[j]],refs)
    candidates=sorted((r.name,float(rr['pattern'][0,i])) for i,r in enumerate(refs) if i!=j)
    closest=min(candidates,key=lambda t:t[1])
    threshold=closest[1]
    print('nearest to heb',closest,flush=True)
    h.write(OUT/(prefix+'neighbours.csv'),[dict(id=k,distance=show(x)) for k,x in sorted(candidates,key=lambda t:t[1])])
    def add(k,kind,unit,index,ws):
        q=info(k,ws)
        queries.append(q)
        rows.append(dict(work=k,reading=kind,unit=unit,index=index,**description(q)))
    for k,kind,ws in panels():
        add(k,kind,'complete',0,ws)
        for ix in range(len(ws)//N):
            add(k,kind,'block',ix+1,ws[ix*N:(ix+1)*N])
        if k=='RK':
            rng=random.Random(SEED+1)
            for i in range(REPS):
                add(k,kind,'draw',i+1,rng.sample(ws,N))
    d=matrices(queries,refs)
    for i,row in enumerate(rows):
        for name in ('pattern','length','equal','unigram'):
            ds=d[name][i]
            r=ranks(ds)
            top=np.where(r==1)[0]
            row.update({name:show(ds[j]),name+'_rank':int(r[j]) or '',
                        name+'_first':' '.join(names[x] for x in top)})
        row['under']=int(d['pattern'][i,j]<threshold)
        row['both']=int(row['under'] and row['pattern_first']=='heb')
    h.write(OUT/(prefix+'transfer.csv'),rows)
    agg=defaultdict(list)
    for r in rows:
        agg[('copies' if r['work'].startswith('copy') else r['work'],r['reading'],r['unit'])].append(r)
    totals=[]
    for (k,a,b),rs in agg.items():
        vals=[r['pattern'] for r in rs]
        out=dict(work=k,reading=a,unit=b,n=len(rs),distance_min=min(vals),
                 distance_median=show(np.median(vals)),distance_max=max(vals),
                 rank_best=min(r['pattern_rank'] for r in rs),rank_worst=max(r['pattern_rank'] for r in rs),
                 top=sum(r['pattern_first']=='heb' for r in rs),
                 under=sum(r['under'] for r in rs),both=sum(r['both'] for r in rs),
                 length_top=sum(r['length_first']=='heb' for r in rs),
                 equal_top=sum(r['equal_first']=='heb' for r in rs),
                 frequency_top=sum(r['unigram_first']=='heb' for r in rs))
        totals.append(out)
        if b!='block':
            print(k,a,b,out['n'],round(out['distance_median'],5),out['rank_best'],out['rank_worst'],
                  out['top'],out['under'],out['both'])
    h.write(OUT/(prefix+'transfer_totals.csv'),totals)


if __name__=='__main__':
    transfer(refset(),N)

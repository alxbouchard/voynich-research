"""Derive line lengths from five pinned IVTFF editions. No fitted decisions."""
from __future__ import annotations
from dataclasses import dataclass
from collections import defaultdict, Counter
from pathlib import Path
import csv,hashlib,io,os,re,zipfile

if not __debug__:
    raise RuntimeError('Assertions must be enabled')
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=HERE/'resultats'
EDITIONS=('ZL3b','IT2a','GC2a','CD2a','FG2a')
EVA=EDITIONS[:2]
UNITS=('ZL','IT','ZL_compact','IT_compact','GC','CD','ZL_dots','IT_dots','ZL_both')
PROFILE=(3,2,2,3,3,3,4,3,5)
MARKS=(4,7,10,14,18,22,27,31,37)
PINS={'ZL3b':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
      'IT2a':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
      'GC2a':'b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f',
      'CD2a':'edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5',
      'FG2a':'a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06'}

def validate(path,h):
    with path.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==h,path

def write(name,rows):
    rows=list(rows)
    OUT.mkdir(exist_ok=True)
    with (OUT/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def read(name):
    with (OUT/(name+'.csv')).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

@dataclass(frozen=True)
class Locus:
    page:str
    n:str
    role:str
    raw:str
    source:int
    @property
    def loc(self): return self.page+'.'+self.n

def parse(e):
    base=ROOT/'voynich_20261028/data' if e in EVA else Path(os.environ[
        'VOYNICH_REFS' if e=='GC2a' else 'VOYNICH_MORE'])
    path=base/(e+'-n.txt')
    validate(path,PINS[e])
    pages=defaultdict(list)
    metadata={}
    for i,line in enumerate(path.read_text(encoding='latin1').splitlines(),1):
        page=re.match(r'^<(f\w+)>\s+<!',line)
        if page:metadata[page[1]]=dict(re.findall(r'\$(.)=(.)',line))
        m=re.fullmatch(r'<(f\w+)\.(\w+),.(\w\w)>\s+(.+?)\s*',line)
        if m:pages[m[1]].append(Locus(*m.groups(),i))
        elif line.startswith('<f') and (re.search(r',.L0>',line) or
               re.match(r'^<f(?:7[5-9]|8[0-4]|10[3-8]|11[1-6])[rv]\.',line)):
            raise ValueError((e,i,line))
    return metadata,pages

def decode(raw):
    s=re.sub(r'<[^>]*>','',raw)
    s=re.sub(r'@\d+;','?',s).translate(str.maketrans('','',"{}'"))
    alts=re.findall(r'\[([^\]]*)\]',s)
    change=sum(len({len(x.replace('.','').replace(',','')) for x in a.split(':')})>1
               for a in alts)
    first=re.sub(r'\[([^\]:]*):[^\]]*\]',r'\1',s)
    assert not any(c in first for c in '[]<>@;'),(raw,first)
    return first,len(alts),change

def flat(s):return s.replace('.','').replace(',','')
def compact(s):return re.sub('c[kptf]h|ch|sh','X',s)
def words(s,either=False):return len([w for w in re.split(r'[.,]' if either else r'\.',s) if w])

def all_marks(pages):
    """Count P0 rows after each L0, stopping at another type or paragraph edge."""
    for e in EVA:
        for p,ls in pages[e].items():
            for i,r in enumerate(ls):
                if r.role!='L0':continue
                run=0
                for n in ls[i+1:]:
                    if n.role!='P0' or '<%>' in n.raw:break
                    run+=1
                    if '<$>' in n.raw:break
                yield dict(edition=e,locus=r.loc,source=r.source,
                           before=ls[i-1].role if i else '',
                           after=ls[i+1].role if i+1<len(ls) else '',
                           uninterrupted_P0_rows_after=run)

def ink():
    path=Path(os.environ['YALE'])/'allen-glyph-map.zip'
    validate(path,'d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e')
    by=defaultdict(dict)
    with zipfile.ZipFile(path) as z,z.open('glyph-map/words.tsv') as f:
        for r in csv.DictReader(io.TextIOWrapper(f,encoding='utf8'),delimiter='\t'):
            if r['locus'].startswith('f76r.'):
                w=int(r['word'])
                assert w not in by[r['locus']]
                by[r['locus']][w]=r
    return by

def primary(pages):
    sequence={}
    for e in EDITIONS:
        rows=pages[e]['f76r'][:38]
        assert [int(r.n) for r in rows]==list(range(1,39))
        assert [int(r.n) for r in rows if r.role=='L0']==list(MARKS)
        assert all(r.role in ('P0','L0') for r in rows)
        sequence[e]=[r for r in rows if r.role=='P0']
    ith=ink()
    rec=[]
    b=1
    for i,rs in enumerate(zip(*sequence.values(),strict=True),1):
        n=int(rs[0].n)
        assert all(int(r.n)==n for r in rs)
        if n-1 in MARKS:b+=1
        ds=[decode(r.raw) for r in rs]
        z,t,g,c,f=[s for s,_,_ in ds]
        a,d=flat(z),flat(t)
        values=(len(a),len(d),len(compact(a)),len(compact(d)),len(flat(g)),len(flat(c)),
                words(z),words(t),words(z,True))
        by=ith[rs[0].loc]
        assert max(by,default=0)<=words(z)
        l=by.get(1,{}).get('ink_x0','')
        h=by.get(words(z),{}).get('ink_x1','')
        rec.append(dict(row=i,locus=rs[0].loc,block=b,**dict(zip(UNITS,values,strict=True)),
                        FG_out=len(flat(f)),alt_sites=sum(x[1] for x in ds),
                        alt_length_sites=sum(x[2] for x in ds),ZL_question=a.count('?'),
                        IT_question=d.count('?'),left=l,right=h,
                        span_px=int(h)-int(l) if l and h else '',
                        **{e+'_file_line':r.source for e,r in zip(EDITIONS,rs,strict=True)}))
    assert len(rec)==29 and b==10
    path=HERE.parent/'2026-12-15-dix-figures/resultats/blocks.csv'
    validate(path,'45c02a1febb81da176c4813a0e15067448137908d2c9b2bb0443db4f6771b99c')
    with path.open(newline='') as f:
        blocks=list(csv.DictReader(f))
    sums=[]
    for j,length in enumerate(PROFILE+(1,),1):
        r=[x for x in rec if x['block']==j]
        assert len(r)==length
        q={unit:sum(x[unit] for x in r) for unit in UNITS+('FG_out',)}
        for e in EVA:
            base=next(x for x in blocks if int(x['block'])==j and x['edition']==e)
            assert (int(base['characters']),int(base['lines']))==(q[e[:2]],length)
        ok=[x['span_px'] for x in r if x['span_px']!='']
        sums.append(dict(block=j,lines=length,**q,complete_spans=len(ok),
                         full_span_sum=sum(ok) if len(ok)==len(r) else ''))
    with (HERE/'endpoints.csv').open(newline='') as f:
        extra={(r['locus'],r['side']):int(r['approx_x']) for r in csv.DictReader(f)}
    validate(Path(os.environ['YALE'])/'1006210.jpg',
             '39d264ab4e6fbb9cad1de45b7efedb6f4b9cb497cb587214926fcbaf6590ec68')
    for item in sums:
        r=[x for x in rec if x['block']==item['block']]
        for x in r:
            for side in ('left','right'):
                x[side+'_supplement']=extra.pop((x['locus'],side)) if x[side]=='' else ''
            x['span_estimate']=(int(x['right'] or x['right_supplement'])-
                                int(x['left'] or x['left_supplement']))
        item['span_estimate_sum']=sum(x['span_estimate'] for x in r)
        item['manual_endpoints']=sum(x[s]=='' for x in r for s in ('left','right'))
    assert not extra
    write('page',rec)
    write('blocks',sums)
    print('f76r:',len(rec),'rows,',sum(x['span_px']!='' for x in rec),'complete endpoint pairs')

def sections(rows):
    """All paragraph spans that open or close explicitly, and orphan P0 runs."""
    work=[]
    for x in rows:
        if '<%>' in x.raw and work:
            yield work
            work=[]
        if work or '<%>' in x.raw or x.role=='P0':work.append(x)
        if '<$>' in x.raw and work:
            yield work
            work=[]
    if work:yield work

def survey(meta,pages):
    review=[]
    measured=[]
    for p,m in meta['ZL3b'].items():
        q=m.get('Q')
        if not ((q=='M' and m['B'] in '345') or
                (q=='T' and m.get('H')=='3' and p!='f115r')):continue
        if p not in pages['IT2a']:
            assert p=='f116v' and not any(r.role=='P0' for r in pages['ZL3b'][p])
            continue
        assert all(meta['IT2a'][p].get(k)==m.get(k) for k in 'QBH')
        spans={e:{tuple(r.n for r in s):s for s in sections(pages[e][p])} for e in EVA}
        keys=sorted(set().union(*spans.values()),key=lambda a:tuple(map(int,a)))
        for key in keys:
            both=[spans[e].get(key,[]) for e in EVA]
            issues=[]
            if not all(both):issues.append('span_mismatch')
            if len(key)<7:issues.append('short')
            if [int(n) for n in key]!=list(range(int(key[0]),int(key[-1])+1)):issues.append('gap')
            if any(x and ('<%>' not in x[0].raw or '<$>' not in x[-1].raw)
                   for x in both):issues.append('not_closed')
            if any(r.role!='P0' for x in both for r in x):issues.append('interruption')
            if any('<->' in r.raw for x in both for r in x):issues.append('intrusion')
            pid=f'{p}.{key[0]}-{key[-1]}'
            k=(len(key)-1)//3
            ref=dict(quire=q,sheet=q+m['B'],page=p,paragraph=pid)
            review.append(dict(**ref,ZL=int(bool(both[0])),IT=int(bool(both[1])),
                               loci=' '.join(key),lines=len(key),status='+'.join(issues) or 'keep',
                               triples=k if not issues else ''))
            if issues:continue
            for i,rs in enumerate(zip(*both,strict=True)):
                vals={}
                for r,e in zip(rs,EVA,strict=True):
                    s,alts,change=decode(r.raw)
                    s=flat(s)
                    assert s and re.fullmatch(r'[a-zA-Z?]+',s),r
                    t=e[:2]
                    vals.update({t:len(s),t+'_alts':alts,t+'_length_alts':change,
                                 t+'_unknown':s.count('?'),t+'_file_line':r.source})
                measured.append(dict(**ref,locus=rs[0].loc,
                    usage='end' if i==len(key)-1 else 'tail' if i>=3*k else 'in',
                    triple=i//3+1 if i<3*k else '',position=i%3+1 if i<3*k else '',**vals))
    write('screen',review)
    write('rows',measured)
    print('Retained paragraphs by quire and complete triplets:',
          Counter((r['quire'],r['triples']) for r in review if r['status']=='keep'))

def main():
    pages,meta={},{}
    for e in EDITIONS:
        meta[e],pages[e]=parse(e)
    write('marks',all_marks(pages))
    primary(pages)
    survey(meta,pages)

if __name__=='__main__':main()

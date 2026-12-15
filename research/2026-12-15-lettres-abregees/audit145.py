"""Literal exception concordance and separate optional-readings supplement. No decoding."""
from decisions145 import BASE,checked,write
import csv,io,re,os
from collections import Counter
from itertools import product
from pathlib import Path
PINS={'ZL':('ZL3b-n','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
      'IT':('IT2a-n','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')}
INV='eeb16b8bf0b1edeab018469abb98310292208702e0a2a5e12e985facf0cf39f5'
rawrow=re.compile(r'<([^,>]+),.(P0|Lz)>\s+(.*)')
def strip(s):return re.sub(r'<![^>]*>','',s)
def hits(s):return re.findall('[pf]e',s)
def branches(s):
    if '[' not in s:return set()
    bits=re.split(r'\[([^\]]*)\]',s)
    assert all('[' not in b and ']' not in b for b in bits)
    values=set()
    for z in product(*(b.split(':') if j%2 else [b] for j,b in enumerate(bits))):
        values.update(hits(''.join(z)))
    return values-set(hits(s))
def parse(name):
    f,pin=PINS[name]
    rows={}
    for i,line in enumerate(checked(BASE.parents[1]/'voynich_20261028/data'/(f+'.txt'),pin).decode('latin-1').splitlines(),1):
        m=rawrow.fullmatch(line)
        if m is None:continue
        k,t,src=m.groups()
        assert k not in rows and not src.endswith('/')
        s=strip(src)
        rows[k]=dict(line=i,kind=t,raw=src,literal=' '.join(hits(s)),alternative=' '.join(sorted(branches(s))))
    return rows
def run():
    assert hits(strip('pe.efe.p<->e.f,e.cphe.fche.p.e.p[ch:ee]d.<!pe>fe'))==['pe','fe','fe']
    assert branches('f[ee:ch]o.[o:y]p[ch:ee]d.f[sh:se]y.cphe')=={'fe','pe'}
    inv={v['oid']:v for v in csv.DictReader(io.StringIO(checked(BASE.parent/'2026-12-15-encre-seule/inventory.csv',INV).decode()))}
    with (BASE/'regions.csv').open(encoding='utf8') as h:roi=list(csv.DictReader(h))
    data={k:parse(k) for k in PINS}
    lit,alt=set(),set()
    result,counts=[],[]
    for src,tab in data.items():
        all_p={k:r for k,r in tab.items() if r['kind']=='P0'}
        a=Counter()
        b=Counter()
        for k,r in all_p.items():
            if r['literal']:lit.add(k)
            if r['alternative']:alt.add(k)
            a.update(r['literal'].split())
            b.update(r['alternative'].split())
        counts.append(dict(source=src,p0_lines=len(all_p),pe=a['pe'],fe=a['fe'],
           pe_additional_loci=b['pe'],fe_additional_loci=b['fe']))
    assert len(lit)==10 and len(alt)==3 and len(alt-lit)==2
    extra={'f75v.1','f71v.10','f72r2.5','f72r2.8'}
    pages=set()
    assert len(roi)==len({r['locus'] for r in roi}) and {r['locus'] for r in roi}==lit|alt|extra
    for r in roi:
        k,oid=r['locus'],r['oid']
        image=inv[oid]
        x,y,w,h=(int(r[j]) for j in 'xywh')
        assert 0<=x<x+w<=int(image['width']) and 0<=y<y+h<=int(image['height'])
        if os.environ.get('YALE') and oid not in pages:
            root=os.environ.get('CAL105',os.environ['YALE']) if oid=='1006203' else os.environ['YALE']
            checked(Path(root)/(oid+'.jpg'),image['sha256'])
        pages.add(oid)
        rect=f'{x},{y},{w},{h}'
        url=image['url'].replace('/full/full/','/'+rect+'/full/')
        assert rect in url
        rec=dict(locus=k,category='literal' if k in lit else 'option_only' if k in alt else 'example',
            **{src+'_'+j:v for src,tab in data.items() for j,v in tab[k].items()},oid=oid,region=rect,
            url=url,original_sha256=image['sha256'])
        result.append(rec)
    assert [r['locus'] for r in result if r['ZL_literal'] and r['IT_literal']]==['f103r.2']
    write('exceptions',result)
    write('counts',counts)
    print(counts,'rectangles',len(result),'originals',len(pages),'image hashes checked:',bool(os.environ.get('YALE')))
if __name__=='__main__':run()

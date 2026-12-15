"""Open the first lines only after the survey. Produce a collation map with notes."""
from margins148 import *
import re

FILE=HERE.parents[1]/'voynich_phase15'/'data'
def locus():
    editions={}
    for name,checksum in [('ZL3b-n','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),('IT2a-n','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')]:
        b=(FILE/(name+'.txt')).read_bytes()
        assert digest(b)==checksum
        editions[name]={s.split(',')[0][1:]:s for s in b.decode('utf8').splitlines() if s.startswith('<') and ',' in s.split('>')[0]}
    chosen=['fRos.134','fRos.136','f99v.44','f103r.53','f108v.53','f58r.1','f87r.1','f100r.1','f100r.12','f103r.1','f111r.1']
    rows=[]
    for address in chosen:
        for ed,m in editions.items():
            s=m.get(address,'')
            if not s and ed=='IT2a-n' and address.startswith('fRos.'):
                assert not [k for k in m if k.startswith('fRos.')]
            else:assert s
            rows.append(dict(locus=address,source=ed,present=int(bool(s)),reading=s))
    save('readings',rows)

def gather():
    yy=read(OUT/'yale.csv')
    pages={r['tag']:r for r in yy}
    leaves={int(re.search(r'f(\d+)v',r['page'])[1]) for r in yy if 'v' in r['page']}
    assert leaves==set(range(1,117))-{12,59,60,61,62,63,64,74,91,92,97,98,109,110}
    marks=[r for r in read(HERE/'versos.csv') if int(r['mark'])]
    census=read(HERE/'collation.csv')
    assert [int(r['number']) for r in census]==list(range(1,21))
    expected={int(v['number']):v['id'] for v in census if v['id']}
    checked={int(v['mark']):v['tag'] for v in marks}
    assert len(expected)==17 and len(checked)==len(marks)
    assert all(expected.get(j)==t for j,t in checked.items()) and len(checked)>=15
    details=read(OUT/'details.csv')
    result=[]
    for v in census:
        n=int(v['number'])
        tag=v['id']
        d=next((z for z in details if z['tag']==tag),{})
        if tag:assert d and tag==checked[n]
        result.append(dict(**v,seen=int(bool(tag)),photo=d.get('url',''),catalogue=f'https://www.voynich.nu/q{n:02d}/index.html' if n not in (16,18) else 'https://www.voynich.nu/descr.html'))
    save('gatherings',result)
    print(len(marks),'of',len(expected),'numbers in',len(leaves),'verso folios.',sum(r['bridge']=='1' for r in census),'nominal transitions.')

def look():
    src={r['page']:r for r in read(SRC)}
    rows=[]
    for page in ['f9r','f17r','f25r','f33r','f41r','f49r','f57r','f67r','f69r','f71r','f73r','f85r-part','f87r','f103r','f58r','f100r','f111r','f75r','f93r','f99r']:
        r=src[page]
        with picture(r) as im:
            rect=f'0,0,{im.width},{int(im.height*.30)}'
            url=r['url'].replace('/full/full/','/'+rect+'/full/')
            tile=im.crop((0,0,im.width,int(im.height*.30)))
            tile.thumbnail((1450,342),Image.Resampling.LANCZOS)
            tile.save(P/(page+'.png'))
            rows.append(dict(page=page,oid=r['oid'],rect=rect,url=url,source=r['url'],sha256=r['sha256']))
    save('tops',rows)
if __name__=='__main__':
    locus()
    look()
    gather()

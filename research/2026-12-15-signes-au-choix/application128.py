"""Frozen readings. The ten samples are dependent and share one correction."""
from compare128 import *
from graphs128 import *


def inputs():
    b=rk.get('B')[0]
    src=rk.get('all')[0]
    for tag,items in [('RK43',list(b.items())),('RK20',list(b.items())[:20]),
                      ('RK23',list(b.items())[20:]),('RK225',list(src.items()))]:
        yield tag,{p:[w for w in ws if '*' not in w] for p,ws in items}
    pinned={r['query']:r['sha256'] for r in h.read(prev.HERE/'resultats/queries.csv')}
    for tr,sub,kind,policy,pg in prev.subsets():
        if tr not in ('IT_unit','ZL_unit') or (sub,kind,policy)!=('43','all','strict'):
            continue
        assert fp([w for ws in pg.values() for w in ws if w])==pinned[tr+'/43/all/strict']
        yield tr+'_43',{p:[w for w in ws if w] for p,ws in pg.items()}
    iv=prev.iv
    for ed in ('IT','ZL'):
        source=iv.read_pin(iv.IVT/iv.FNS[ed])
        for chars in (False,True):
            code=ed+'-char' if chars else ed
            pg=defaultdict(list)
            for line in source.decode('latin1').splitlines():
                m=iv.LINE.match(line)
                if not m or m[4]!='P0':
                    continue
                pg[m[1]].extend(w for w in iv.split_fields(m[5],code,'strict')[0] if w)
            yield ed+('_char_P0' if chars else '_unit_P0'),dict(pg)


def main():
    assert h.load(OUT/'validation.json')['passed']
    pg_rows=[]
    edges=[]
    sums=[]
    for tag,pages in inputs():
        for p,ws in pages.items():
            pg_rows.append(dict(sample=tag,page=p,words=len(ws),positions=sum(map(len,ws)),sha256=fp(ws)))
        mass,rows=analyse(list(pages.values()),tag,True)
        edges+=rows
        for mode in KINDS:
            r=dict(sample=tag,mode=mode,pages=len(pages),words=sum(map(len,pages.values())),**bounds(mass,rows,mode))
            sums.append(r)
            print(tag,mode,*(r[k] for k in ('signs','distinct','min_groups','minimum_for_two','share')),flush=True)
    assert len(sums)==40
    h.write(OUT/'witnesses.csv',sums)
    h.write(OUT/'pairs.csv',edges)
    h.write(OUT/'pages.csv',pg_rows)


if __name__=='__main__':
    main()

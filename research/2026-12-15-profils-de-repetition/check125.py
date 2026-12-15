"""Check the archive, published scalar fingerprints and one exact distance by hand-sized counts."""
from dorabella125 import *
from decimal import Decimal,getcontext
getcontext().prec=50


def verify():
    base='dorabella-experiments/LanguageIdentification/LangIDProgram/'
    files={}
    with tarfile.open(UDHR/'dorabella-code-and-data.tar.gz','r|gz') as t:
        for m in t:
            if m.isfile() and m.name in {base+k for k in (*PERL_HASH,'README')}:
                files[m.name[len(base):]]=t.extractfile(m).read()
    assert set(files)==set(PERL_HASH)|{'README'}
    for k,v in PERL_HASH.items():
        assert hashlib.sha256(files[k].split(b'\n',1)[1]).hexdigest()==v
    assert hashlib.sha256(files['README']).hexdigest()=='47d5f1c7ca79091e952bd397b395318c5529d293307db1319c808b3963fca0ce'
    ref=archive21()
    dg=hashlib.sha256(''.join(f'udhr-{k}.txt.tra\t{hashlib.sha256(ref[k].encode()).hexdigest()}\n'
        for k in sorted(ref,key=lambda x:'udhr-'+x+'.txt.tra')).encode()).hexdigest()
    assert dg=='4179efe9b5e6770de16a3271ab641a296b25f839b6840ff4266ad7af03e88dc2'
    am=selected()['amh'].splitlines()[:55]
    assert [' '.join(''.join(' ' if ud.category(v).startswith('P') else v for v in l).split()) for l in am]==ref['amh'].splitlines()
    assert ''.join(am).count('፡')==570
    rows=h.read(OUT/'dora_perl.csv')
    earlier=h.read(OUT/'original.csv')
    assert len(rows)==760 and len(earlier)==3040 and all(r['agrees']=='1' for r in rows+earlier)
    fingerprints=[]
    for method,order in [('pattern',{1:'heb',2:'mly_arab',3:'arb',4:'amh'}),
                        ('unigram',{1:'mzi',3:'mxi',8:'ita',10:'lad'})]:
        for rank,k in order.items():
            s,=[r for r in rows if r['method']==method and r['id']==k]
            assert int(s['rank'])==rank
            printed={1:'0.020',2:'0.048'}.get(rank,'') if method=='pattern' else ''
            if printed:
                assert f"{float(s['perl']):.3f}"==printed
            fingerprints.append(dict(method=method,id=k,printed_rank=rank,actual_rank=s['rank'],
                                     printed=printed,distance=s['perl']))
    h.write(OUT/'fingerprints.csv',fingerprints)
    base_words=rk.get('B')[3].split()
    heb=ref['heb'].split()
    assert len(base_words)==17597 and len(heb)==819
    def exact_counts(words):
        # No NumPy, sorting is in ascending order. Count by scanning each word.
        return Counter(tuple(sorted(w.count(x) for x in set(w))) for w in words)
    p,q=exact_counts(base_words),exact_counts(heb)
    def root(n,m):return Decimal(n*m).sqrt()
    keys=sorted(set(p)|set(q),key=lambda a:(sum(a),a))
    bylength=[]
    groups=[]
    for n in sorted(set(map(sum,keys))):
        ks=[a for a in keys if sum(a)==n]
        u=sum(p[k] for k in ks)
        v=sum(q[k] for k in ks)
        num=sum(root(p[k],q[k]) for k in ks)
        den=root(u,v)
        bylength.append(dict(length=n,B=u,heb=v,coef=show(float(num/den)) if den else ''))
        for k in ks:
            groups.append(dict(length=n,profile='.'.join(map(str,reversed(k))),B=p[k],heb=q[k]))
    h.write(OUT/'by_length.csv',bylength)
    h.write(OUT/'profiles.csv',groups)
    total=root(len(base_words),len(heb))
    bc=sum(root(p[k],q[k]) for k in keys)/total
    lc=sum(root(r['B'],r['heb']) for r in bylength)/total
    d={'pattern':-bc.ln(),'length':-lc.ln(),'within':-(bc/lc).ln()}
    for m in d:
        row,=[r for r in h.read(OUT/'dora_hebrew.csv') if r['method']==m and r['query']=='RK/43/all/raw']
        assert abs(Decimal(row['distance'])-d[m])<Decimal('5e-11')
    assert abs(d['length']+d['within']-d['pattern'])<Decimal('1e-45')
    h.dump(OUT/'precision.json',dict(files_digest=dg,**{k:str(v) for k,v in d.items()}))
    print('independent distance and nested profiles verified, original Perl comparisons',len(rows)+len(earlier))


if __name__=='__main__':
    verify()

"""Independent post-hoc replication using the language samples deposited in 2021."""
from transfer125 import *
from reference125 import perl_run
PUB='83c095505dbb94c82a2c586b772321a78a58ea9437b7a01661885de7efabb422'
DIR=('dorabella-experiments/LanguageIdentification/AccuracyOnSyntheticCiphers/'
     'TrainingData/udhr-unicode/')


@cache
def archive21():
    p=UDHR/'dorabella-code-and-data.tar.gz'
    assert rk.digest_bytes(p)==PUB and p.stat().st_size==118986935
    texts={}
    with tarfile.open(p,'r|gz') as t:
        for m in t:
            if not (m.name.startswith(DIR) and m.isfile()):
                continue
            match=re.fullmatch(r'udhr-([a-zA-Z0-9_]+)\.txt\.tra',m.name[len(DIR):])
            assert match and m.size<150000 and match[1] not in texts
            texts[match[1]]=t.extractfile(m).read().decode()
    assert set(texts)==set(selected())
    assert hashlib.sha256(texts['heb'].encode()).hexdigest()=='3b2d1c5909b13076d1c35609f81129161ae9b74a6332cb43b80c3f5a2c316dd0'
    return dict(sorted(texts.items()))


@cache
def realrefs():
    return [info_text(k,s) for k,s in archive21().items()]


def compare():
    old=selected()
    listed=[]
    for k,s in archive21().items():
        n=len(old[k].splitlines())
        listed.append(dict(id=k,old_lines=n,two_thirds=(2*n+2)//3,
                           lines=len(s.splitlines()),characters=len(s),groups=len(s.split()),
                           n_kept=len(split(s)),digits_or_punct=sum(ord(c) in DROP for c in s),
                           sha256=hashlib.sha256(s.encode()).hexdigest()))
    h.write(OUT/'dora_manifest.csv',listed)
    tests,meta=comparisons()
    refs=realrefs()
    rows,dist=table(tests,refs,'D2021',False)
    a,b=table(tests[:1],refs,'D2021',True)
    dist=[r for r in dist if r['query']!=tests[0].name]+b
    h.write(OUT/'dora_hebrew.csv',rows)
    h.write(OUT/'dora_distances.csv',dist)
    with tempfile.TemporaryDirectory(prefix='hk21_') as td:
        root=Path(td)
        for file,fingerprint in PERL_HASH.items():
            data=(UDHR/file).read_bytes()
            assert hashlib.sha256(data).hexdigest()==fingerprint
            (root/file).write_bytes(data)
        for k,s in archive21().items():
            (root/f'udhr-{k}.txt.tra').write_bytes(s.encode())
        (root/'voy.b.paged.wds').write_bytes(rk.get('B')[3].encode())
        check=[]
        for method in ('pattern','unigram'):
            direct=perl_run(root,method,'s','.txt.tra')
            py=matrices(tests[:1],refs)[method][0]
            order=ranks(py)
            for i,r in enumerate(refs):
                diff=abs(direct[r.name]-py[i])
                check.append(dict(method=method,id=r.name,rank=int(order[i]),perl=show(direct[r.name]),
                                  python=show(py[i]),agrees=int(diff<1e-12)))
            print(method,sorted(direct.items(),key=lambda x:x[1])[:10])
    h.write(OUT/'dora_perl.csv',check)
    assert all(s['agrees'] for s in check)
    print('matches',len(check),'equal z',sum(r['lines']==r['two_thirds'] for r in listed))
    print('ranks',[(r['method'],r['rank'],r['n'],r['distance']) for r in a])


if __name__=='__main__':
    compare()
    transfer(realrefs(),819,'dora_')

"""Execute the original Perl distribution program after checking both input hashes."""
from measure125 import *


def perl_run(root,method,opts,ext='.txt'):
    flags=['-'+c for c in opts]
    result=subprocess.run(['perl','-I.','langid_probdist.pl','-c','voy.b.paged.wds','-p','udhr-*'+ext,
                           '-d',method,*flags],cwd=root,capture_output=True,text=True,check=True)
    pairs=re.findall(r'^\s*RANK \d+:\t([^\t]+)\t(\S+)$',result.stdout,re.M)
    dist={name:float(x) for name,x in pairs}
    assert len(pairs)==len(dist)==380 and set(dist)==set(selected()),(len(pairs),result.stderr[:120])
    return dist


def reference():
    rows=[]
    with tempfile.TemporaryDirectory(prefix='hk125_') as td:
        root=Path(td)
        for file,fingerprint in PERL_HASH.items():
            b=(UDHR/file).read_bytes()
            assert hashlib.sha256(b).hexdigest()==fingerprint,file
            (root/file).write_bytes(b)
        for k,s in selected().items():
            (root/f'udhr-{k}.txt').write_bytes(s.encode())
        raw=rk.get('B')[3]
        (root/'voy.b.paged.wds').write_bytes(raw.encode())
        for opts in ('s','','r','sr'):
            target=info_text('RK',raw,'s' not in opts)
            refs=refset('raw' if 'r' in opts else 'full')
            py=matrices([target],refs)
            for method in ['pattern','unigram']:
                truth=perl_run(root,method,opts)
                v=py[method][0]
                vals=np.array([truth[r.name] for r in refs])
                rr=ranks(vals)
                delta=np.abs(v-vals)
                print(opts or '-',method,'n=',target.n,'ng=',target.nchar,
                      'maxerr',np.nanmax(delta),'matches',np.sum(delta<1e-12),flush=True)
                for j,r in enumerate(refs):
                    rows.append(dict(options=opts or 'none',method=method,id=r.name,
                                    n_target=target.n,signs_target=target.nchar,
                                    rank_perl=int(rr[j]),perl=show(vals[j]),python=show(v[j]),
                                    agrees=int(delta[j]<1e-12)))
                print('top:',[(refs[i].name,show(vals[i])) for i in np.argsort(vals)[:5]],flush=True)
    h.write(OUT/'original.csv',rows)
    assert all(r['agrees'] for r in rows)


if __name__=='__main__':
    reference()

"""Post-result checks on the vendor's dictionary and on a wider label register."""
from model137 import ROOT, OUT, iv, inverse, strict, code
from table136 import LG
from collections import defaultdict
import csv
import json
import sys
import hashlib


def main():
    d,joint=inverse()
    b=(LG/'analysis/row_clusters.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='90125db4716eb3675a867621718c73a5413b570e'
    upstream=json.loads(b)
    assert {k:z['total_tokens'] for k,z in upstream.items()}=={code(r):v for r,v in d[0].items()}
    sys.path.insert(0,str(ROOT.parent/'2026-11-18-legendes-repetitions/categories'))
    import predire as p
    src=p.SOURCE.read_bytes()
    assert hashlib.sha256(src).hexdigest()=='ebe5e0c5a9eb6ac7e2cfc840d5f4be87b85bf9933c979bec8cb69a66d5e4727d'
    assert hashlib.sha256(open(p.__file__,'rb').read()).hexdigest()=='574b42dbc231d1f6f03c550bca21e4332ada8519afba0e5238fcaa69233e8cce'
    reg=p.inventory(json.loads(src))
    assert len(reg)==445
    selected={r['locus']:r['label'] for r in csv.DictReader((OUT/'paires.csv').read_text().splitlines())
              if r['edition']=='IT_separe'}
    assert len(selected)==19
    fol=defaultdict(set)
    for f,l,w,k in reg:
        fol[w].add(f)
    checks=[]
    for f,l,w,k in reg:
        if l in selected:
            assert k=='Lf' and selected[l]==w
        rows=joint.get(w,{})
        m=strict(w)
        parsed=code(tuple(m[i] or '' for i in (1,2,3,5))) if m else ''
        checks.append(dict(leaf=f,locus=l,word=w,kind=k,primary=int(l in selected),
                           seen_on_other_leaf=int(len(fol[w])>1),strict=int(bool(m)),
                           row_observed=int(parsed in upstream),possible=len(rows),
                           readings=' '.join(sorted(map(code,rows)))))
    assert sum(r['primary'] for r in checks)==19
    iv.write_csv(OUT/'etiquettes.csv',checks)
    report=[]
    for label in ['all',*sorted({r['kind'] for r in checks}),'Lf_rest','selected']:
        sub=[r for r in checks if r['kind']==label or label=='all' or (label=='Lf_rest' and r['kind']=='Lf'
             and not r['primary']) or (label=='selected' and r['primary'])]
        for repeat in ['both',0,1]:
            s=[r for r in sub if repeat=='both' or r['seen_on_other_leaf']==repeat]
            report.append(dict(kind=label,other_leaf=repeat,labels=len(s),types=len({r['word'] for r in s}),
                               leaves=len({r['leaf'] for r in s}),parsed=sum(r['strict'] for r in s),
                               table_row=sum(r['row_observed'] for r in s),
                               emitted=sum(r['possible']>0 for r in s),unique=sum(r['possible']==1 for r in s)))
    iv.write_csv(OUT/'registres.csv',report)


if __name__=='__main__':
    main()

"""Pinned import. No downloading, modification or unpinned plugin calls."""
import csv,hashlib,json,os,re,sys
from collections import defaultdict,Counter
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent
OUT=H/'resultats'
LG=Path(os.environ['LG'])
sys.path.insert(0,str(H.parent/'2026-12-12-initiales-masquees/src'))
import corpus as iv
files=json.loads((H/'pinned132.json').read_text())
for k,digest in files.items():
    data=(LG/k).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==digest,k
# Only use the pinned parser and slot regex in computations.
sys.path.append(str(LG/'scripts'))
import parse_ivtff as parser
import slot_analysis as slot
for x in [parser,slot]:
    assert Path(x.__file__).resolve().parent==(LG/'scripts').resolve()
def text(tr):
    return iv.read_pin(LG/'data'/iv.FNS[tr]).decode('latin1').splitlines()
def metadata():
    return {m[1]:dict(iv.META.findall(m[2])) for l in text('ZL') if (m:=iv.PAGE.match(l))}
def bins():
    seen={}
    for name in sorted(files):
        if not name.startswith('analysis/annotations_'): continue
        for p,z in json.loads((LG/name).read_text()).items():
            assert p not in seen
            seen[p]=('extension' if 'extended' in name else 'pilot',z)
    assert Counter(v[0] for v in seen.values())=={'extension':80,'pilot':40}
    return seen
def base():
    ann=bins()
    meta=metadata()
    for p,(batch,z) in sorted(ann.items()):
        v=meta[p]
        assert v['I']=='H'
        yield dict(page=p,batch=batch,folio=p[:-1],hand=v['H'],lang=v.get('L','?'),
                   quire=v['Q'],sheet=v['Q']+v['B'],stratum=v['H']+v.get('L','?'))
def pages(tr):
    ans=defaultdict(list)
    for loc,w in parser.parse_ivtff(LG/'data'/iv.FNS[tr]):
        ans[loc.split('.')[0]].append(w)
    return ans
def counts(tr,lengths=False):
    d={}
    for p,ws in pages(tr).items():
        adm=[w for w in ws if slot.WORD_PATTERN.fullmatch(w)]
        simple=[w for w in ws if re.fullmatch('[a-z]+',w)]
        if lengths:
            d[p]=len(adm)
            continue
        latent=sum(not q['slot1'] and q['slot2']=='ch' for w in adm if (q:=slot.decompose_word(w)))
        assert latent==sum(w.startswith('ch') for w in adm)
        d[p]=(len(ws),len(adm),latent,len(simple),sum(w.startswith('ch') for w in simple))
    return d
def seed(s):
    return int(hashlib.sha256(('b07cd8d/132/'+s).encode()).hexdigest()[:16],16)
def balance(ind,y,groups):
    for g in sorted(set(groups)):
        q=np.flatnonzero(groups==g)
        size=len(q)
        a=np.sum(ind[q])
        if a==0 or a==size: continue
        yield q,int(a)
def coeff(ind,groups,perm,rng):
    mat=np.zeros((perm+1,len(ind)))
    for idx,n in balance(ind,None,groups):
        mat[0,idx]=ind[idx]
        if perm: mat[1:,idx]=rng.permuted(np.broadcast_to(ind[idx],(perm,len(idx))),axis=1)
        mat[:,idx]-=n/len(idx)
    ss=mat[0]@mat[0]
    assert ss>0
    mat/=ss
    return mat

"""Compact, post-opening audit copy. No text strings in the numeric data.

Encode only the two windows per paragraph by sorted type index in a reading.
Using that order exactly reconstructs the fresh per-fold permutations and
pre-opening commitments. The scorer only saw newly shuffled identifiers.
"""
from pathlib import Path
import gzip
import json
import hashlib
import struct
import runpy
import sys

HERE=Path(__file__).resolve().parent
G,S,A,D,K=(runpy.run_path(str(HERE/f)) for f in
           ('generate.py','score.py','audit.py','decide.py','keeper.py'))
N=175*6
FRAME=struct.Struct('>'+str(N)+'H')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def pack(root, out):
    D['load']()
    seed=(HERE/'opened/seed.hex').read_text().strip()
    docs,layout,panels=G['inputs']('validation')
    buf=bytearray()
    for doc in docs:
        sid=doc['source_id']
        original=G['read_paragraphs'](G['checked'](root/(sid+'.txt'),doc['sha256']))
        slots=G['select'](original,layout,G['rng'](seed,sid,'slots'))
        for arm,pairs in G['conditions'](slots,layout,panels,seed,sid):
            for version in G['VERSIONS']:
                d=G['variant'](pairs,seed,sid,version)
                require(list(d)==sorted(d),'Order mismatch')
                flat=[t for p in sorted(d) for side in d[p] for t in side]
                lookup={t:index for index,t in enumerate(sorted(set(flat)))}
                buf.extend(FRAME.pack(*(lookup[t] for t in flat)))
    require(len(buf)==960*FRAME.size,'Size')
    with out.open('xb') as f:
        with gzip.GzipFile(filename='',fileobj=f,mtime=0,mode='wb',compresslevel=9) as w:
            w.write(buf)
    print('Decompressed SHA-256',hashlib.sha256(buf).hexdigest())


def replay(path):
    D['load']()
    seed=(HERE/'opened/seed.hex').read_text().strip()
    pred={r['id']:r for r in map(json.loads,(HERE/'public/predictions.jsonl').read_text().splitlines())}
    key={r['id']:r['truth'] for r in map(json.loads,(HERE/'opened/truth.jsonl').read_text().splitlines())}
    docs,layout,_=G['inputs']('validation')
    positions=sorted((s,j,i) for s,items in layout.items() for j,(n,l) in enumerate(items)
                     for i in range(n))
    count,folds=0,0
    digest=hashlib.sha256()
    with gzip.open(path,'rb') as f:
        for doc in docs:
            sid=doc['source_id']
            for arm in G['ARMS']:
                for version in G['VERSIONS']:
                    code=K['pseudonym'](bytes.fromhex(seed),count)
                    ref=pred.pop(code)
                    truth=key.pop(code)
                    require((sid,arm,version)==(truth['source_id'],truth['family'],truth['version']),'Alignment')
                    frame=f.read(FRAME.size)
                    digest.update(frame)
                    flat=FRAME.unpack(frame)
                    require(set(flat)==set(range(max(flat)+1)),'Unrecognized type')
                    data={p:(flat[i*6:i*6+3],flat[i*6+3:i*6+6]) for i,p in enumerate(positions)}
                    book={}
                    for name,omit in [('full',False),('without',True)]:
                        book[name],sol=G['masked_folds'](data,layout,seed,sid,arm,version,omit)
                        target=truth['without'] if omit else truth
                        require(all(target[k]==sol[k] for k in sol),'Assignment')
                        p=ref['response']['without'] if omit else ref['response']
                        alt=[A['audit_fold'](fold,'count') for fold in book[name]]
                        folds+=len(alt)
                        for kind in ('choice','literal'):
                            require([v for h in alt for v in h[kind]]==p[kind],'Independent prediction')
                    require(K['sha'](G['json_line'](book))==ref['book_sha256'],'Book digest')
                    require(S['score'](book,S['PRIMARY'])==ref['response'],'Frozen scorer')
                    count+=1
        require(not f.read(1) and not key and not pred and count==960,'Surplus or missing data')
    print('Decompressed SHA-256',digest.hexdigest())
    print('Verified', count,'cases,',folds,'folds, original anonymous inputs and both scorers.')


if __name__=='__main__':
    if len(sys.argv)==4 and sys.argv[1]=='pack':
        pack(Path(sys.argv[2]),Path(sys.argv[3]))
    elif len(sys.argv)==3 and sys.argv[1]=='replay':
        replay(Path(sys.argv[2]))
    else:
        raise SystemExit('Use pack INPUT_DIRECTORY OUTPUT.gz or replay MASKS.gz')

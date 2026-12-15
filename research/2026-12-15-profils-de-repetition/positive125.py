"""Known versions, out-of-segment word shuffles, global vs. per-word keys."""
from measure125 import *


def anonymize(words,rng,change=False):
    base=sorted(set(''.join(words)))
    alphabet=[chr(0xf0000+i) for i in range(len(base))]
    rng.shuffle(alphabet)
    key=dict(zip(base,alphabet))
    out=[]
    common={}
    conflict=False
    for s in words:
        if change:
            used=sorted(set(s))
            key=dict(zip(used,rng.sample(alphabet,len(used))))
        letters=[key[x] for x in s]
        for g,j in zip(s,letters):
            if g in common and common[g]!=j:
                conflict=True
            common[g]=j
        rng.shuffle(letters)
        out.append(''.join(letters))
    assert len(out)==len(words)
    assert all(wordpattern(w)==wordpattern(s) for w,s in zip(words,out))
    return out,conflict


def inventory():
    inv=[]
    chosen=selected()
    for k,s in archive().items():
        ws=split(s)
        inv.append(dict(id=k,used=int(k in chosen),codepoints=len(s),groups=len(s.split()),filtered=len(ws),
                        over50=sum(len(w)>50 for w in processed(s).split()),empty=ws.count(''),
                        sha256=hashlib.sha256(s.encode()).hexdigest()))
    h.write(OUT/'versions.csv',inv)
    print({k:sum(r[k] for r in inv if r['used']) for k in ['used','codepoints','groups','filtered','over50','empty']})


def main():
    inventory()
    rng=random.Random(SEED)
    inputs=selected()
    names=list(inputs)
    refs=refset('tra')
    allrows=[]
    totals=[]
    segments=[]
    for task in ['dev','test']:
        tests=[]
        for k,s in inputs.items():
            ws=split(s)
            left,mid=66*len(ws)//100,83*len(ws)//100
            part=ws[left:mid] if task=='dev' else ws[mid:]
            known=info(k,part)
            crypt,conf=anonymize(part,rng)
            enc=info(k,crypt)
            assert not conf and known.patterns==enc.patterns and known.ordered==enc.ordered
            noise,conf=anonymize(part,rng,True)
            alt=info(k,noise)
            assert known.patterns==alt.patterns and known.lengths==alt.lengths
            segments.append(dict(task=task,id=k,**description(known),crypt_sha256=enc.fingerprint,
                                 changed_key_sha256=alt.fingerprint,conflict=int(conf),
                                 altered_freq=int(known.ordered!=alt.ordered)))
            tests.append(enc)
        matrices_test=matrices(tests,refs)
        for method,v in matrices_test.items():
            rows=[]
            for k,d in zip(names,v):
                r=summary(d,names,k)
                pick=summary(d,names,'heb')
                rows.append(dict(task=task,method=method,id=k,**r,heb=pick['rank']))
            valid=[r for r in rows if r['rank']]
            match=sum(r['unique'] for r in rows)
            heb=rows[names.index('heb')]
            totals.append(dict(task=task,method=method,n=len(rows),eligible=len(valid),correct=match,
                               pct_all=round(match*100/len(rows),5),pct_eligible=round(match*100/len(valid),5),
                               heb_rank=heb['rank'],heb_unique=heb['unique'],heb_top=heb['top'],
                               other_top_heb=sum(r['top']=='heb' and r['id']!='heb' for r in rows)))
            allrows.extend(rows)
            print(task,method,match,len(valid),heb['rank'],heb['top'][:52])
    h.write(OUT/'controls.csv',allrows)
    h.write(OUT/'calibration.csv',totals)
    h.write(OUT/'encrypted.csv',segments)
    print('per-word rekey direct conflicts',sum(r['conflict'] for r in segments),'of',len(segments))


if __name__=='__main__':
    main()

"""Scoring side uses source only. Each spelling votes at most once."""
from decisions145 import *
import os,re,sys,io
PIN='a613542e57c07825d0a8e5579fdfe0b12908590d995d31e079294dd1b29f85a1'
ALPHA='a-zęæ'
PUNCT='!?.,:;[]»«()\uf1f8\uf1ea\uf1f0'
PAIRS={'prefix':('ꝑꝓ',('per','pro')),'ending':('\u1dd2\uf1c2',('us','ur'))}
FUN={c:(label,'AB'[j]) for label,(marks,_) in PAIRS.items() for j,c in enumerate(marks)}
PLAIN=re.compile('['+ALPHA+']+')
SHORT=re.compile(f"([{ALPHA}]*)([{''.join(FUN)}])([{ALPHA}]*)")
def tokens(s):
    return [w.strip(PUNCT) for w in s.lower().split()]
def stream(with_answers=False):
    data=checked(os.environ['BDD145'],PIN)
    f=io.BytesIO(data)
    assert f.readline().rstrip()==b'source_text\ttarget_text'
    for i,row in enumerate(f,1):
        src,sep,targ=row.rstrip(b'\n\r').partition(b'\t')
        assert sep and b'\t' not in targ
        yield i,tokens(src.decode('utf-8')),tokens(targ.decode('utf-8')) if with_answers else None
    assert i==267633
def prep():
    ref=set()
    seen=set()
    pilot=set()
    records={}
    # Never pass an expanded target to this path
    for i,pieces,tgt in stream():
        assert tgt is None
        for w in pieces:
            if not w:continue
            if i<=16000:pilot.add(w)
            if w in seen: continue
            seen.add(w)
            if PLAIN.fullmatch(w):ref.add(w)
            if w in pilot or len(w)<2:continue
            m=SHORT.fullmatch(w)
            if not m:continue
            l,c,r=m.groups()
            name,truth=FUN[c]
            assert l+c+r==w and len(l)+len(r)>0
            records[w]=(name,i,l,r,truth)
    assert not (set(records)&pilot)
    return records,ref
def rows_for(records,ref):
    full=[]
    for w in sorted(records):
        name,i,l,r,t=records[w]
        marks,pair=PAIRS[name]
        p=choose(l,r,pair,ref)
        full.append(dict(pair=name,source_row=i,source_digest=hashlib.sha256(w.encode()).hexdigest(),
            truth=t,mark='U+%04X'%ord(marks[t=='B']),prediction=p,correct=int(p==t),
            shared_shell=int(l+marks[t=='A']+r in records)))
    return full

def propose():
    rec,ref=prep()
    out=rows_for(rec,ref)
    write('latin_calls',out)
    print(len(ref),len(out),Counter((t['pair'],t['truth']) for t in out))
if __name__=='__main__':propose()

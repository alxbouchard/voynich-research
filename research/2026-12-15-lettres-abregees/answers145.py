"""Read the editorial targets only after fixing a signed prediction file."""
from marks145 import *

PRED='f5966a0833b24c6c12f3d0d565a4378c191a6bb21a808599b3f11b9f0e773dba'
def run():
    checked(OUT/'latin_calls.csv',PRED)
    calls=read('latin_calls')
    rec,ref=prep()
    assert rows_for(rec,ref)==[{k:int(v) if k in ('source_row','correct','shared_shell') else v for k,v in r.items()} for r in calls]
    wanted=set(rec)
    found=defaultdict(set)
    pilot=defaultdict(set)
    allsrc=defaultdict(set)
    windows=[set(),set()]
    for i,s,t in stream(True):
        k=int(i>16000)
        windows[k].add(' '.join(s))
        for a in set(s):
            if len(a)<2:continue
            tag=SHORT.fullmatch(a)
            if tag:
                allsrc[tag[2]].add(a)
                if not k:pilot[tag[2]].add(a)
        if len(s)!=len(t):continue
        for u,v in zip(s,t):
            if u in wanted:
                assert i>16000
                found[u].add(v)
    cutoff=0
    desc=[]
    seals=[]
    pairs=[]
    for name,(marks,opts) in PAIRS.items():
        matches=[]
        for c,x in zip(marks,opts):
            sample=[]
            for w in sorted(allsrc[c]-pilot[c]):
                label,i,l,r,tr=rec[w]
                assert name==label and c==marks[tr=='B']
                target=l+x+r
                code='confirmed' if found[w]=={target} else 'unpaired' if not found[w] else 'multiple' if len(found[w])>1 else 'other'
                sample.append(code)
                seals.append(dict(pair=name,source_row=i,source_digest=hashlib.sha256(w.encode()).hexdigest(),
                           mark=tr,reference_count=len(found[w]),key=code))
            good=sample.count('confirmed')
            n=len(sample)
            desc.append(dict(pair=name,mark='U+%04X'%ord(c),pilot=len(pilot[c]),total=len(allsrc[c]),
                new=n,confirmed=good,uncertain=n-good,rate=round(good/n,6),passed=int(4*good>=3*n)))
            matches.append(4*good>=3*n)
        q=[r for r in calls if r['pair']==name]
        val=summary(q)
        pairs.append(dict(pair=name,**val,pass_key=int(all(matches)),passed=int(all(matches) and val['pass_surface'])))
    write('latin_keys',seals)
    write('latin_marks',desc)
    write('latin_summary',pairs)
    write('overlap',[dict(rows=267633,distinct_source_windows=len(windows[0]|windows[1]),pilot_windows=len(windows[0]),
            post_windows=len(windows[1]),new_windows=len(windows[1]-windows[0]),plain_vocabulary=len(ref),marks=sum(len(t) for t in allsrc.values()),novel=len(rec))])
    print(desc,pairs,read('overlap'))
    if not all(v['passed'] for v in pairs): print("Stop. No ranking on manuscript words.")
if __name__=='__main__':run()

"""Eight visible words necessarily include a marked ending, even after rewrapping."""
from targets122 import *


def windows(stream,reverse=False):
    for loc,row,breaks in stream:
        for j in range(len(row)-7):
            group=row[j:j+8]
            if not all(group) or any(j<b<j+8 for b in breaks):
                continue
            tails=''.join(w[0 if reverse else -1] for w in group)
            yield loc,j,tails,group


def tally(spans,marker):
    chosen=[]
    last_slot={}
    for loc,j,tails,ws in spans:
        if marker in tails or j<=last_slot.get(loc,-1):
            continue
        last_slot[loc]=j+7
        chosen.append((loc,j+7))
    return chosen


def summarize(spans):
    if not spans:
        return None
    alphabet=sorted(set(''.join(s[2] for s in spans)))
    scores={c:len(tally(spans,c)) for c in alphabet}
    best=min(scores.values())
    return dict(windows=len(spans),lines=len({s[0] for s in spans}),
                best=''.join(c for c,n in scores.items() if n==best),
                extra=best,counts=' '.join(f'{c}/{n}' for c,n in scores.items()))


def control():
    rng=random.Random(12215)
    audits=0
    for n in range(8,19):
        for _ in range(40):
            words0=rng.choices('abc',k=n)
            spans=list(windows([('row',words0,())]))
            for m in 'abcd':
                cost=len(tally(spans,m))
                # Distinct consecutive positions on a line.
                exact=next(k for k in range(3) if any(all(
                        m in y or any(j<=t<=j+7 for t in repairs)
                        for l,j,y,v in spans)
                        for repairs in itertools.combinations(range(n),k)))
                assert cost==exact
                audits+=1
    rows=[]
    for tag,lines,m,rng in controls(True):
        if tag['book']=='hebwlc' and tag['offset']==160000:
            continue
        seq=[w for row in lines for w in row if w]
        recut=[]
        scrambled=[]
        i=0
        while i<len(seq):
            n=rng.randint(9,20)
            u=seq[i:i+n]
            recut.append((i,u,()))
            scrambled.append((i,rng.sample(u,len(u)),()))
            i+=n
        real=summarize(list(windows(recut)))
        fake=summarize(list(windows(scrambled)))
        assert real['extra']==0 and m in real['best']
        rows.append(dict(**tag,marker=m,words=len(seq),rows=len(recut),windows=real['windows'],
                         admitted=real['best'],unique=int(m==real['best']),mixed_extra=fake['extra']))
    assert len(rows)==75
    write('recut_control.csv',rows)
    recover=sum(x['unique'] for x in rows)
    rejects=sum(x['mixed_extra']>0 for x in rows)
    ok=20*min(recover,rejects)>=19*len(rows)
    dump('recut_gate.json',dict(tiny=audits,n=len(rows),unique=recover,shuffled_rejected=rejects,passed=ok))
    print(audits,len(rows),recover,rejects,ok,flush=True)


def sets():
    for tr in ['ZL-char','IT-char','GC','CD','ZI-char']:
        if tr=='ZI-char':
            other={l.loc:l for l in load('IT-char')[0]}
            for l in load('ZL-char')[0]:
                r=other.get(l.loc)
                if not r or r.group!=l.group or l.breaks!=r.breaks or len(l.words)!=len(r.words):
                    continue
                row=tuple(a if a==b else None for a,b in zip(l.words,r.words))
                yield tr,l,row
        else:
            for l in load(tr)[0]:
                yield tr,l,l.words


def run():
    views=defaultdict(list)
    for tr,line,row in sets():
        for clean in (False,True):
            if clean and not all(row):
                continue
            views[tr,line.group,clean].append((line.loc,row,line.breaks))
    scores=[]
    examples=[]
    for (tr,lang,clean),rows in views.items():
        for rev in (False,True):
            spans=list(windows(rows,rev))
            result=summarize(spans)
            if not result:
                continue
            info=dict(series=tr,group=lang,whole_line=int(clean),direction='left' if rev else 'right')
            scores.append(dict(**info,**result))
            if tr=='ZI-char' and clean and result['extra']:
                possible=set(''.join(t for _,_,t,_ in spans))
                covered=set()
                while possible:
                    # Greedy compact certificate, prefer one face.
                    loc,j,s,ws=min(spans,key=lambda x:(len(possible&set(x[2])),
                                    0 if x[0].split('.')[0] in covered else 1))
                    assert len(possible&set(s))<len(possible)
                    covered.add(loc.split('.')[0])
                    possible.intersection_update(s)
                    examples.append(dict(**info,loc=loc,start=j+1,groups='.'.join(ws),
                                         signs=s,left=''.join(sorted(possible))))
            if tr=='ZI-char':
                print(info,result)
    write('recut.csv',scores)
    if examples:
        write('recut_examples.csv',examples)


if __name__=='__main__':
    control()
    if json.loads((OUT/'recut_gate.json').read_bytes())['passed']:
        run()

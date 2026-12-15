"""Independent lexicon and direction checks. These are never queried by the optimizer."""
from match127 import *
from collections import Counter
import gzip


def reference_order():
    ws=load_words('reference')
    counted=Counter()
    serial=Counter()
    for w in ws:
        if w:
            counted[bag(w)]+=1
    code={x:i for i,x in enumerate(ALPHA)}
    pairs=np.zeros((22,22),dtype=np.int64)
    # Restrict the reference and test to adjacent words of identical length.
    for i in range(len(ws)-1):
        x,y=ws[i],ws[i+1]
        if len(x)==len(y) and x and bag(x)!=bag(y):
            serial[bag(x),bag(y)]+=1
            for a in x:
                for b in y:
                    pairs[code[a],code[b]]+=1
    data=dict(single=dict(sorted(counted.items())),parallel={' '.join(k):v for k,v in sorted(serial.items())},
              cross=pairs.tolist())
    # Contains external text fragments. Keep this file out of the public repository.
    encoded=json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf8')
    (AUX/'order.gz').write_bytes(gzip.compress(encoded,mtime=0))
    h.dump(OUT/'outside.json',dict(sha256=hashlib.sha256(encoded).hexdigest(),words=sum(counted.values()),
        types=len(counted),edges=sum(serial.values()),unique=len(serial),pairs=int(pairs.sum())))
    print('outside',sum(counted.values()),len(counted),sum(serial.values()),len(serial),int(pairs.sum()),flush=True)


@functools.cache
def dictionary():
    text=gzip.decompress((AUX/'order.gz').read_bytes())
    assert hashlib.sha256(text).hexdigest()==h.load(OUT/'outside.json')['sha256']
    data=json.loads(text)
    pairs=data['cross']
    # Round independently for each unordered pair to preserve exact antisymmetry.
    t={}
    for i,a in enumerate(ALPHA):
        for j,b in enumerate(ALPHA[:i+1]):
            t[a,b]=round(1000000*math.log((pairs[i][j]+1)/(pairs[j][i]+1)))
            t[b,a]=-t[a,b]
    return data['single'],data['parallel'],t


def decision(x,y):
    if '?' in x+y or x==y:
        return 0,0,0
    _,serial,pairs=dictionary()
    c1=serial.get(x+' '+y,0)
    c2=serial.get(y+' '+x,0)
    a=int(c1>c2)-int(c2>c1)
    z=sum(pairs[i,j] for i in x for j in y)
    b=int(z>0)-int(z<0)
    return (a or b),a,b


def which_pairs(ct,split,breaks):
    # Partition each intact interval into fixed disjoint pairs BEFORE checking either word.
    starts=sorted({split,len(ct)}|{j for j in breaks if split<j<len(ct)})
    for a,b in zip(starts,starts[1:]):
        for i in range(a,b-1,2):
            if len(ct[i])==len(ct[i+1]) and bag(ct[i])!=bag(ct[i+1]):
                yield i


def lexical(ct,key,split=FIT):
    singles,_,_=dictionary()
    mapped=[content(w,key) for w in ct]
    seen=set(mapped[:split])
    cnt=Counter()
    unique=set()
    for w in mapped[split:]:
        if len(w)<3:
            continue
        cnt['eligible']+=1
        cnt['covered']+=int(w in singles)
        if w not in seen:
            cnt['new']+=1
            cnt['recognized']+=int(w in singles)
            unique.add(w)
    return dict(eligible=cnt['eligible'],hits=cnt['covered'],lex=round(cnt['covered']/max(1,cnt['eligible']),8),
                unfamiliar=cnt['new'],found=cnt['recognized'],rate=round(cnt['recognized']/max(1,cnt['new']),8),
                forms=len(unique),unique=sum(w in singles for w in unique))


def direction(ct,key,split=FIT,breaks=None):
    if breaks is None:
        breaks=set(layout()['breaks'])
    ixs=list(which_pairs(ct,split,breaks))
    n=len(ixs)
    assert n>0
    out=[]
    for i in ixs:
        x=content(ct[i],key)
        y=content(ct[i+1],key)
        z=decision(x,y)
        assert tuple(-v for v in decision(y,x))==z
        out.append((i,*z))
    win,zero,fail=map([r[1] for r in out].count,(1,0,-1))
    n_serial=sum(r[2]!=0 for r in out)
    win_serial=sum(r[2]==1 for r in out)
    b=sum(r[3] for r in out)
    return dict(pairs=n,forward=win,reverse=fail,tied=zero,serial=n_serial,serial_right=win_serial,
                char=round(.5+b/(2*n),8),order=round((win+zero/2)/n,8)),out


def flips(ct,tag,split=FIT,breaks=None):
    if breaks is None:
        breaks=set(layout()['breaks'])
    starts=list(which_pairs(ct,split,breaks))
    rng=random.Random(seed(tag,'flips'))
    a=list(ct)
    for i in starts:
        if rng.randrange(2):
            a[i+1],a[i]=a[i],a[i+1]
    assert list(which_pairs(a,split,breaks))==starts
    return a,starts


def flipped_accuracy(ct,key,tag,split=FIT,breaks=None):
    a,idx=flips(ct,tag,split,breaks)
    z=sum(decision(content(a[i],key),content(a[i+1],key))[0] for i in idx)
    return round(.5+z/(2*len(idx)),8)


def wrong_key(ct,truth):
    freq=Counter(''.join(ct[:FIT]))
    eligible=[s for s in freq if freq[s]>=sum(freq.values())*.02]
    pairs=[(abs(freq[s]-freq[t]),s,t) for s,t in itertools.combinations(sorted(eligible),2) if truth[s]!=truth[t]]
    _,a,b=min(pairs)
    bad=dict(truth)
    bad[a],bad[b]=bad[b],bad[a]
    return bad,a,b


def swap_test(ct,truth):
    wrong,a,b=wrong_key(ct,truth)
    lex=dictionary()[0]
    delta=Counter()
    for c in ct[FIT:]:
        if c.count(a)==c.count(b):
            continue
        x=content(c,truth)
        y=content(c,wrong)
        assert x!=y
        delta['n']+=1
        delta['hit']+=int(x in lex)
        delta['fake']+=int(y in lex)
    return dict(a=a,b=b,fit_a=sum(w.count(a) for w in ct[:FIT]),fit_b=sum(w.count(b) for w in ct[:FIT]),
                affected=delta['n'],before=delta['hit'],after=delta['fake'])


if __name__=='__main__':
    reference_order()

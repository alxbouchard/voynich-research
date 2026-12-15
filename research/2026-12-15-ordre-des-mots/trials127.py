"""Key recovery, operational reading gates, and matched controls."""
from neighbours127 import *
import statistics as st

MODES=('equal','once','unequal','late')


def fixed(ct,tag,checks=True):
    fit=ct[:FIT]
    main,sol,signature=match(fit,tag)
    stable={}
    if checks:
        # A sign must be present and assigned the same value in both halves.
        a=match(fit[:FIT//2],tag+'half1')[0]
        b=match(fit[FIT//2:],tag+'half2')[0]
        for j,s in enumerate(sorted(main)):
            c=main[s]
            stable[s]=a.get(s)==b.get(s)==c and all(k[j]==c for _,k in sol[:4])
    return main,stable,dict(sha_input=signature,score=sol[0][0],times=sum(k==sol[0] for k in sol),
                       restarts=len(sol),unique_keys=len(set(sol)))


def stable_stats(ct,est,stable,true):
    freq=Counter(''.join(ct[FIT:]))
    top=sum(freq[s] for s in est if stable[s])
    good=sum(freq[s] for s in est if stable[s] and est[s]==true[s])
    return dict(stable=sum(stable.values()),stable_right=sum(stable[s] and est[s]==true[s] for s in est),
                decided=top,correct=good,precision=round(good/max(1,top),8),fraction=round(top/sum(freq.values()),8))


def metrics(ct,key,split=FIT,breaks=None):
    lex=lexical(ct,key,split)
    order,data=direction(ct,key,split,breaks)
    return dict(**lex,**order),data


def scramble(ct,tag,breaks=None,split=FIT):
    # Permute only equal-length slots inside the same physical interval.
    cuts=set(layout()['breaks']) if breaks is None else set(breaks)
    marks=sorted({split,len(ct)}|{v for v in cuts if split<v<len(ct)})
    out=ct[:]
    rng=random.Random(seed('scramble',tag))
    for i,j in zip(marks,marks[1:]):
        bins=collections.defaultdict(list)
        for pos in range(i,j):
            bins[len(ct[pos])].append(ct[pos])
        for words in bins.values():
            rng.shuffle(words)
        for pos in range(i,j):
            out[pos]=bins[len(ct[pos])].pop()
    assert list(map(len,out))==list(map(len,ct)) and Counter(ct)==Counter(out)
    assert ct[:split]==out[:split]
    return out


def negative(k,m,ct,est,breaks=None,split=FIT):
    r,_=metrics(ct,est,split,breaks)
    return dict(work=k,case=m,n=len(ct),split=split,sha256=fp(ct),**r)


def trial(k,mode):
    ws=load_words(k)
    tag=k+mode
    ct,truth=conceal(ws,k,mode)
    est,stable,info=fixed(ct,tag)
    baseline=match(ct[:FIT],tag,True)[0]
    rec=success(ws,ct,est,truth)
    base=success(ws,ct,baseline,truth)
    r,_=metrics(ct,est)
    correct=stable_stats(ct,est,stable,truth)
    cmp=dict(base_right=base['right'],base_pos=base['positions'],base_acc=base['acc'],base_new=base['new_exact'],
             improvement=round(rec['acc']-base['acc'],8))
    result=dict(work=k,mode=mode,sha256=fp(ct),**info,**rec,**cmp,**correct,**r,
                flip=flipped_accuracy(ct,est,tag))
    swap=dict(work=k,mode=mode,**swap_test(ct,truth))
    train=Counter(''.join(ct[:FIT]))
    hold=Counter(''.join(ct[FIT:]))
    letters=[dict(work=k,mode=mode,sign=c,value=truth[c],prediction=est.get(c,''),baseline=baseline.get(c,''),
              stable=int(stable.get(c,False)),train=train[c],test=hold[c]) for c in sorted(truth)]
    controls=[]
    if mode=='equal':
        other,_=conceal(ws,k+'second',mode)
        alt=ct[:FIT]+other[FIT:]
        controls+=[negative(k,'change',alt,est),negative(k,'shuffled',scramble(ct,tag),est),
                   negative(k,'frequency',ct,baseline)]
    return result,swap,letters,controls


def suite(pilot):
    samples=PILOT if pilot else TARGET
    summaries=[]
    changes=[]
    negative_set=[]
    signs=[]
    for k in samples:
        for m in MODES:
            r,sw,ls,neg=trial(k,m)
            summaries.append(r)
            changes.append(sw)
            negative_set+=neg
            signs+=ls
            print(k,m,*(r[v] for v in ('right','acc','acc_new','precision','fraction','rate','order')),flush=True)
    stem='pilot' if pilot else 'held'
    for name,rows in [('books',summaries),('swaps',changes),('letters',signs),('controls',negative_set)]:
        h.write(OUT/(stem+'_'+name+'.csv'),rows)
    return summaries,changes,negative_set


if __name__=='__main__':
    if sys.argv[1:]!=['pilot']:
        raise SystemExit('Run trials127.py pilot or use gates127.py for held data.')
    suite(True)

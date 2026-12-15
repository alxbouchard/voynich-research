"""Independent brute-force checks, hidden-marker controls and shuffles."""
from common122 import *
from limits122 import Limits,maximum


def brute(words,alpha):
    result={}
    for size in range(min(len(alpha),4)+1):
        for mm in itertools.combinations(alpha,size):
            if not set(mm)<=set(''.join(words)):
                continue
            mapping={}
            bare=set()
            n=0
            ok=True
            for w in words:
                i=0
                while i<len(w):
                    c=w[i]
                    if c in mm:
                        ok=False
                        break
                    if i+1<len(w) and w[i+1] in mm:
                        m=w[i+1]
                        n+=1
                        if mapping.setdefault(c,m)!=m:
                            ok=False
                            break
                        i+=2
                    else:
                        bare.add(c)
                        i+=1
                if not ok:
                    break
            if ok and len(mapping)<=9 and len(bare.intersection(mapping))<=3:
                result[''.join(mm)]=(n,tuple(sorted(mapping.items())))
    return result


def tiny():
    rng=random.Random(1221512)
    equal=count=exact=loose=0
    for i in range(120):
        alphabet='ABCDE'[:3+i%3]
        groups=[''.join(rng.choices(alphabet,k=rng.randint(1,5))) for k in range(6)]
        if i==0:
            groups=['ABABABA','AB','AB','ABB','ABAB','AB']
        test=Limits(groups)
        a=test.exact()
        assert a==brute(groups,alphabet)
        equal+=1
        for allowance in range(3):
            best=0
            for k in range(allowance+1):
                for excluded in itertools.combinations(range(len(groups)),k):
                    keep=[w for j,w in enumerate(groups) if j not in excluded]
                    best=max(best,maximum(brute(keep,alphabet))[0])
            bound=test.bound(allowance)['upper']
            assert bound>=best
            if not allowance:
                assert bound==best
            count+=1
            exact+=bound==best
            loose=max(loose,bound-best)
    for n,m in [(9,3),(10,3),(9,4)]:
        base='ABCDEFGHIJ'[:n]
        examples=[a+'x' for a in base]+list(base[:m])
        table=Limits(examples)
        assert ('x' in table.exact())==(n<=9 and m<=3)
        assert table.bound(1)['upper']>=min(n,9)
    dump('checks.json',dict(small=equal,budgets=count,exact=exact,max_gap=loose,limit_tests=3))


def test():
    tiny()
    results=[]
    for tag,groups,marks,edges,tails,rng in controls():
        n=sum(len(w) for w in groups)
        hidden=''.join(sorted(marks))
        pos=sum(w.count(m) for w in groups for m in marks)
        true=Limits(groups)
        solutions=true.exact()
        assert hidden in solutions and solutions[hidden]==(pos,tuple(sorted(edges)))
        top,opts=maximum(solutions)
        assert top>=pos
        common=set.intersection(*(set(o) for o in opts))
        lower=sum(true.letters[x] for x in common&marks)
        fmin=min(sum(true.letters[x] for x in set(o)&marks) for o in opts)
        pred=Counter(tails)
        assert len(pred)==1
        ceiling=true.bound(len(groups)//100)
        assert ceiling['upper']>=top
        shuffled=[''.join(rng.sample(w,len(w))) for w in groups]
        sh=Limits(shuffled)
        assert sh.letters==true.letters
        smax,so=maximum(sh.exact())
        shi=sh.bound(len(shuffled)//100)['upper']
        assert smax<=shi
        results.append(dict(**tag,words=len(groups),symbols=n,ends=max(pred.values()),lines=len(tails),
                        hidden=hidden,edges=len(edges),actual=pos,observed_pct=round(100*pos/n,6),
                        compatible_sets=len(solutions),largest=top,topsets=' '.join(opts),
                        both=int(opts==[hidden]),true_among_best=int(hidden in opts),
                        tp_all=lower,tp_worst_choice=fmin,recall=round(fmin/pos,6),precision=round(fmin/top,6),
                        upper=ceiling['upper'],mixed_max=smax,mixed_bound=shi,
                        mixed_upper_pct=round(100*shi/n,6)))
        if len(results)%20==0:
            print(len(results),tag,flush=True)
    assert len(results)==80
    write('controls.csv',results)
    out={}
    for phase in ('initial','disjoint'):
        sel=[r for r in results if r['book']!='hebwlc' or r['offset']!=(176000 if phase=='initial' else 160000)]
        rates=sorted(r['actual']/r['symbols'] for r in sel)
        assert len(sel)==75
        threshold=rates[math.ceil(.1*len(sel))-1]
        max_shuffled=max(r['mixed_bound']/r['symbols'] for r in sel)
        reject=sum(r['mixed_bound']/r['symbols']<threshold for r in sel)
        recovered=sum(r['both'] for r in sel)
        out[phase]=dict(n=len(sel),eligible=sum(r['true_among_best'] for r in sel),
                        unique_exact=recovered,perfect_ends=sum(r['ends']==r['lines'] for r in sel),
                        min=rates[0],q10=threshold,median=rates[37],max=rates[-1],
                        max_shuffled=max_shuffled,shuffle_below=reject,
                        amount_pass=reject*20>=19*len(sel),identity_pass=recovered*20>=19*len(sel),
                        min_precision=min(r['precision'] for r in sel),
                        min_recall=min(r['recall'] for r in sel))
        print(phase,out[phase])
    dump('gate.json',out)


if __name__=='__main__':
    test()

"""Cross-check all controls using integer arithmetic and no model imports."""
from collections import Counter
import csv
import json
from pathlib import Path
import sys

ORDER=('strong','middle','weak','loss_positive','neutral','first_only','local',
       'formulas','hand','end','gradient','swap','loss_null','loss_end')
GRID=range(550,751,25)
STEMS=('ZLL','ZLR','ITL','ITR')


def check(ok, message):
    if not ok:
        raise ValueError(message)


def bank(folder,split,seeds):
    base,num=(120000000,250) if split=='work' else (220000000,1000)
    sums={s:Counter() for s in ORDER}
    with (folder/(split+'.csv')).open(encoding='ascii',newline='') as src:
        for r in csv.DictReader(src):
            s=r['arm']
            a=sums[s]
            seed=int(r['seed'])
            check(seed not in seeds and r['split']==split and int(r['trial'])==a['n'] and
                  seed==base+10000*ORDER.index(s)+a['n'],'duplicate or wrong seed')
            seeds.add(seed)
            a['n']+=1
            has=bool(int(r['support']))
            if not s.startswith('loss_'):
                check((int(r['sites']),int(r['train_M']),int(r['train_T']),
                       int(r['nL']),int(r['nR']))==(3634,259,577,111,70),'basic sizes')
                check(has,'invalid unmodified frame')
            if not has:
                for k in STEMS:
                    check(not r[k+'_ext'] and not r[k+'_total'],'numeric unsupported entry')
                continue
            ok=True
            smallest=1000
            for k in STEMS:
                terms=[]
                for q in 'MT':
                    key=k+q+'_'
                    n,w,los,t,same,m1,m2=[int(r[key+f]) for f in
                                            ['n','w','loss','ties','same','min_eval','min_refit']]
                    if not s.startswith('loss_'):
                        check(n=={'LM':56,'LT':39,'RM':39,'RT':21}[k[2:]+q],'paired n')
                    check(n>=12 and min(same,t-same,w,los)>=0 and w+los+t==n and
                          max(abs(m1),abs(m2))<=n,'pair register')
                    ok=ok and w>los and m1>0 and m2>0
                    terms.append((w*2+t,2*n))
                (i,j),(v,d)=terms
                # Exact floor at 1/1000. Enough for every grid threshold.
                smallest=min(smallest,1000*(i*d+v*j)//(2*j*d))
                ext,total=int(r[k+'_ext']),int(r[k+'_total'])
                check(0<ext<=total and total&(total-1)==0,'permutation count')
                if not s.startswith('loss_'):
                    check(total==2048,'11 blocks')
                ok=ok and 20*ext<=total
            a['supported']+=1
            if ok:
                for g in GRID:
                    a[g]+=smallest>=g
    check(all(v['n']==num for v in sums.values()),'number of experiments')
    return sums


def run(folder):
    seeds=set()
    w=bank(folder,'work',seeds)
    cut=json.loads((folder/'cut.json').read_text('ascii'))
    good=[]
    for i,g in enumerate(GRID):
        high=max(w[s][g] for s in ORDER[4:])
        if high<=8:
            good.append(g)
        check(cut['grid'][i]==dict(cut=g,comparators_max=high,**{s:w[s][g] for s in ORDER}),
              'threshold grid')
    threshold=good[0] if good else 750
    check((threshold,bool(good))==(cut['selected'],cut['qualified']),'wrong threshold')
    f=bank(folder,'fresh',seeds)
    passed=f['strong'][threshold]>=800 and max(f[s][threshold] for s in ORDER[4:])<=50
    for split,source in [('work',w),('fresh',f)]:
        meta=json.loads((folder/(split+'.json')).read_text('ascii'))
        check(meta['threshold_per_mille']==threshold,'threshold change')
        for s,entry in source.items():
            saved=meta['results'][s]
            check((entry[threshold],entry['supported'],entry['n'])==
                  (saved['called'],saved['support'],saved['n']),'mismatch '+s)
        if split=='fresh':
            check(passed==meta['passed'],'admission')
    return dict(books=len(seeds),threshold=threshold,passed=passed,
                strong=f['strong'][threshold],maximum_negative=max(f[s][threshold] for s in ORDER[4:]))


if __name__=='__main__':
    print('Recount of paired controls',run(Path(sys.argv[1])))

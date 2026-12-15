"""Evaluate on manuscript fragments withholding both sheets. Never use T2."""
from pages144 import *
from itertools import product

def cross(data,mode):
    book,loc=meta()
    rows=[]
    for fold,(m,t) in enumerate(FOLDS,1):
        ax=references(data,mode,(m,t))
        pages=[[p for p in data if book[p][0]==k and len(loc[p])>=30] for k in (m,t)]
        by={p:segments(data[p],mode,ax) for x in pages for p in x}
        def save(a,b,label,mid):
            summary=judge(by[a][0],by[mid][1],by[b][2])
            enough=summary['classes']>=6
            ok=(label[1:]==summary['forward' if label[0]=='F' else 'reverse'] if label[0] in 'FR'
                else not summary['alert'])
            rows.append(dict(mode=mode,fold=fold,kind=label,a=a,b=b,center=mid,
                             **summary,usable=int(enough),correct=int(enough and ok)))
        for p in by:save(p,p,'intact',p)
        for group in pages:
            for a,b in product(group,repeat=2):
                if a==b:continue
                save(a,b,'same12',b)
                save(a,b,'same18',a)
        for a,b in product(*pages):
            save(a,b,'F12',b)
            save(a,b,'F18',a)
            save(b,a,'R12',a)
            save(b,a,'R18',b)
    return rows

def totals(rows):
    for mode in MODES:
        for fold in range(6):
            for kind in ('F12','F18','R12','R18','intact','same12','same18'):
                tt=[r for r in rows if r['mode']==mode and r['kind']==kind and (not fold or r['fold']==fold)]
                good=[r for r in tt if r['usable']]
                n=len(good)
                hits=sum(r['correct'] for r in good)
                done=len({r['fold'] for r in good})
                limit={'F12':.7,'F18':.7,'intact':.9}.get(kind)
                passed=int(done==5 and n>=len(tt)*.8 and hits>=n*limit) if not fold and limit else ''
                yield dict(mode=mode,fold=fold,kind=kind,total=len(tt),usable=n,
                           correct=hits,alerts=sum(r['alert'] for r in good),
                           accuracy=round(hits/n,6) if n else '',eligible_folds=done,passed=passed)
def license_to_score(mode='box'):
    return all(t['passed']=='1' for t in read('chiffres')) and all(
        t['passed']=='1' for t in read('cross_totals') if t['passed'] and t['mode']==mode)
def main():
    invariance()
    assert len(read('chiffres'))==6 and all(t['passed']=='1' for t in read('chiffres'))
    data=extract('cross')
    groups=[r for m in MODES for r in cross(data,m)]
    write('cross_cases',groups)
    summary=list(totals(groups))
    write('cross_totals',summary)
    print(*(r for r in summary if r['fold']==0),sep='\n')
    print('Target decision gates',[(mode,license_to_score(mode)) for mode in MODES])
if __name__=='__main__':main()

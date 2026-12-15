"""Apply the frozen procedure once to the predefined Reddy B split."""
from gates127 import *


def forecast():
    d=h.load(OUT/'gates.json')
    assert d['allowed'] and d['discrimination'] and d['stability'] and d['recovery']
    seq,cuts=check_records()
    assert fp(seq)==layout()['clear'] and sorted(cuts)==layout()['breaks']
    tag='RK-B'
    hypothesis,stable,fitinfo=fixed(seq,tag)
    freq=match(seq[:FIT],tag,True)[0]
    a=Counter(''.join(seq[:FIT]))
    b=Counter(''.join(seq[FIT:]))
    rows=[dict(sign=s,train=a[s],test=b[s],proposed=hypothesis.get(s,''),by_frequency=freq.get(s,''),
             stable=int(stable.get(s,False))) for s in sorted(set(a)|set(b))]
    h.write(OUT/'candidate.csv',rows)
    h.dump(OUT/'candidate.json',dict(**fitinfo,fit=fp(seq[:FIT]),test=fp(seq[FIT:]),key_file=digest(OUT/'candidate.csv'),
      stable=sum(stable.values()),stable_positions=sum(b[s] for s in stable if stable[s]),positions=sum(b.values()),
      unknown_positions=sum(b[s] for s in b if s not in a)))
    print('fit only',len(a),sum(stable.values()),flush=True)


def read():
    seq,cuts=check_records()
    f=h.load(OUT/'candidate.json')
    assert f['fit']==fp(seq[:FIT]) and f['test']==fp(seq[FIT:]) and f['key_file']==digest(OUT/'candidate.csv')
    rows=h.read(OUT/'candidate.csv')
    summary=[]
    for col in ['proposed','by_frequency']:
        chosen={r['sign']:r[col] for r in rows if r[col]}
        m,p=metrics(seq,chosen)
        scores=dict(condition=col,**m,accepted=int(reading(m)))
        summary.append(scores)
        if col=='proposed':
            assert all(i>=FIT and i+1 not in cuts for i,*_ in p)
            h.write(OUT/'pairs.csv',[dict(index=i+1,length=len(seq[i]),direction=x,exact_association=y,
                                           letter_rule=z) for i,x,y,z in p])
        print(scores,flush=True)
    h.write(OUT/'manuscript.csv',summary)


if __name__=='__main__':
    {'fit':forecast,'read':read}[sys.argv[1]]()

"""Frozen R15 rule. It sees only equality codes, frequency tables and cut positions."""
from fractions import Fraction
from math import log2

BASELINES=('opening','topic','raw','near','earlier','later','middle','typical')


def evaluate(window, counts, n, cut):
    left={window[i] for i in range(cut-6,cut)}
    right={window[i] for i in range(cut,cut+6)}
    first={window[i] for i in range(6)}
    raw=len(right&left)
    keep={z for z in right if 5*counts[z][4] < n}
    h=len(keep & first)
    l=len(keep & left)
    a=counts[window[cut]]
    b=counts[window[cut+1]]
    r=Fraction((1+a[0])*(1+b[1]),(1+a[2])*(1+b[3]))
    # Compare scores exactly, avoiding floating point ties at zero.
    # log2(r)/2 + h-l is increasing in r*4**(h-l).
    pred=('U' if n<5 else 'S' if r<=1 else 'A' if h>0 and h>=l else 'N')
    return dict(pred=pred,opening=r,topic=h,near=l,raw=raw,
                full=r*(Fraction(4)**(h-l)))


def aslog(f):
    return round(log2(f.numerator/f.denominator)/2,8)


def compare(record, copy=0):
    x={int(i):w for i,w in record['window'].items()}
    n=record['background']
    t=record['true']
    d=record['step']
    # Intervene only inside the right half. Both positions are rescored.
    for i in range(copy):
        x[t+i]=x[i]
    def at(cut):
        a=evaluate(x,record['counts'],n,cut)
        a.update(earlier=-cut,later=cut,middle=-abs(record['length']-2*cut),
                 typical=-abs(record['typical']-cut))
        return a
    f,g=at(t),at(d)
    m={key: (1 if f[key]>g[key] else 0 if f[key]<g[key] else .5)
       for key in ('full',*BASELINES)}
    return f,g,m


def point(record, mode):
    is_copy={'copy2':2,'copy6':6}.get(mode,0)
    f,g,m=compare(record,is_copy)
    mark_right=True
    if mode=='S':
        mark_right=False
    if mode=='regular':
        mark_right=m['middle']==1 or (m['middle']==.5 and record['true']<record['step'])
    return int((f['pred']=='A' and m['full']==1) if mark_right
               else (g['pred']=='A' and m['full']==0))


def fit_checks():
    # Fabricated role examples test the mechanics, not a historical success rate.
    # 0 is a rare topic, 2 a common opener, 3 a merely local participant.
    table=[[0,0,0,0,0] for _ in range(18)]
    table[2]=[9,0,0,0,9]
    table[4]=[0,0,7,0,7]
    table[5]=[0,0,0,0,2]
    table[6]=[0,0,0,0,1]
    x=[0,5,6,7,8,9]+[3,10,11,12,13,14]+[2,0,15,16,17,11]
    def run(d, size=10):
        return evaluate(x[:12]+d,table,size,12)
    checks=[
        (run([2,0,15,16,17,10])['pred'],'A','same topic and opening'),
        (run([4,3,10,15,16,17])['pred'],'S','intermediate action'),
        (run([2,15,16,17,15,16])['pred'],'N','other topic'),
        (run([2,5,15,16,17,15])['pred'],'N','20 percent excluded'),
        (run([2,6,15,16,17,15])['pred'],'A','rare topic retained'),
        (run([2,0,3,10,17,15])['pred'],'N','two local matches beat one'),
        (run([2,0,15,16,17,15],4)['pred'],'U','too little support'),
        (run([15,0,15,16,17,15])['pred'],'S','neutral opening')]
    for got,expected,why in checks:
        if got!=expected:
            raise AssertionError((why,expected,got))
    return len(checks)


if __name__=='__main__':
    print(fit_checks(),'mechanics checks passed')

"""Descriptive impact of endpoint displacement, transcription and extreme boxes."""
from sites146 import read,save,corpus
from calibrate146 import Design
from apply146 import decimals
import numpy as np

def audit():
    data=read('observations')
    lines=read('lines')
    corpora=[{r.loc:r for r in corpus.read_ivt(t)[0]} for t in ('ZL-char','IT-char')]
    both=[]
    for line in lines:
        loc=line['loc']
        a,b=[t.get(loc) for t in corpora]
        assert a
        ok=(b is not None and not (a.breaks or b.breaks) and
            a.role==b.role=='P' and a.words==b.words and all(a.words))
        both.append(dict(loc=loc,exact=int(ok)))
    save('agreement',both)
    same={r['loc'] for r in both if r['exact']}
    print('Agreement',len(same),'lines')
    findings=[]
    sheetrows=[]
    pageparts=[]
    for name,sub in [('all',data),('drop_tall',[r for r in data if int(r['height'])<=109]),
                     ('agree_full_line',[r for r in data if r['loc'] in same])]:
        assert len(sub)>0
        d=Design(lines,sub)
        signs=np.array(['ktpf'.index(r['glyph']) for r in sub])
        heights=np.array([int(r['height']) for r in sub],float)
        results=dict(choice=d.residual((signs>=2)[None,:].astype(float))[0],
                     height=d.residual(np.log(heights)[None,:],signs)[0])
        shifts=np.tile(np.arange(len(lines)),(3,1))
        inner=np.zeros(len(lines),bool)
        for b in d.block:
            assert all(float(lines[r]['this_y'])>float(lines[l]['this_y']) for l,r in zip(b,b[1:]))
            shifts[0,b]=np.roll(b,1)
            shifts[2,b]=np.roll(b,-1)
            inner[b[1:-1]]=True
        offsets=d.shuffle(shifts)
        assert np.allclose(offsets[1],d.weight)
        for key,y in results.items():
            if name=='all':
                locked=next(a for a in read('summary') if a['test']==key)
                assert abs(d.weight@y-float(locked['observed']))<=1e-8
            c=(y*d.weight)@d.groups
            sheetrows.extend([dict(series=name,test=key,sheet=g,n=int(np.sum(d.sheet==j)),
                                   contribution=decimals(c[j])) for j,g in enumerate(d.sheets)])
            for j,p in enumerate(d.pages):
                u=d.page==j
                pageparts.append(dict(series=name,test=key,page=p,n=u.sum(),value=decimals((y*d.weight)[u].sum())))
            for scope,ok in [('circular',np.ones(len(sub),bool)),('interior',inner[d.line])]:
                values=offsets[:,ok]@y[ok]
                findings.append(dict(series=name,test=key,sample=scope,n=ok.sum(),
                                     previous=decimals(values[0]),actual=decimals(values[1]),next=decimals(values[2]),
                                     positive_sheets=(c>1e-9).sum() if scope=='circular' else ''))
    save('displacements',findings)
    save('sensitivity_sheets',sheetrows)
    save('sensitivity_pages',pageparts)
if __name__=='__main__':audit()

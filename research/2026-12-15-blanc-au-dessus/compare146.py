"""Post-result paired and position-adjusted cross-check on the same pages."""
import numpy as np
from sites146 import read,save,defaultdict
from calibrate146 import Design
from apply146 import decimals

def compute():
    assert all(r['ok']=='1' for r in read('crossbar_checks'))
    new={t['word_id']:t for t in read('crossbar')}
    rows=[dict(**r,**{k:new[r['word_id']][k] for k in ('norm','body','px')})
          for r in read('observations') if r['glyph'] in 'kt' and new[r['word_id']]['px']]
    lines=read('lines')
    d=Design(lines,rows)
    byloc=defaultdict(list)
    for r in rows:byloc[(r['loc'],r['glyph'])].append(r)
    scores=[]
    details=[]
    summary=[]
    signs=np.array(['kt'.index(r['glyph']) for r in rows])
    for measure in ['height','body','px','norm']:
        vals=np.array([float(r[measure]) for r in rows])
        centered=d.residual(np.log(vals)[None,:],signs)[0]
        c=(d.weight*centered)@d.groups
        scores.append(dict(measure=measure,n=len(rows),contribution=decimals(c.sum()),
                            positive_sheets=(c>1e-9).sum(),**{v:decimals(x) for v,x in zip(d.sheets,c)}))
        for g in 'kt':
            ratios=[]
            for (loc,glyph),sample in byloc.items():
                if glyph!=g:continue
                pairs=[[float(t[measure]) for t in sample if int(t['side'])==i] for i in [-1,1]]
                if not all(pairs):continue
                low,high=map(np.median,pairs)
                ratios.append(high/low)
                details.append(dict(measure=measure,glyph=g,loc=loc,n_below=len(pairs[0]),n_clear=len(pairs[1]),
                                     below=decimals(low),clear=decimals(high),ratio=decimals(ratios[-1])))
            summary.append(dict(measure=measure,glyph=g,pairs=len(ratios),higher=sum(r>1 for r in ratios),
                                equal=sum(r==1 for r in ratios),lower=sum(r<1 for r in ratios),
                                median_ratio=decimals(np.median(ratios))))
    save('crossbar_shares',scores)
    save('crossbar_pairs',details)
    save('crossbar_contrasts',summary)
if __name__=='__main__':compute()

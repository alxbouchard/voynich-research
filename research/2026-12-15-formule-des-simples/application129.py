"""Use fixed coverage and learning procedures on the manuscript, by reading."""
from axes129 import *


def main():
    gate=load(OUT/'validation.json')
    assert gate['passed'] and gate['enumerations']==400
    summary_rows=[]
    hist=[]
    pos=[]
    support=[]
    coverage=[]
    origin=[]
    for k,(tr,policy) in enumerate([('IT','strict'),('ZL','strict'),('ZL','join'),('ZL','split')]):
        name=tr+'-'+policy
        seq=manuscript(tr,policy)
        panel=parts(seq)
        base=panel['main']
        report,hs,places=attempt(base,len(panel['fit']),name,SEED+880+k)
        summary_rows.append(report)
        hist+=hs
        pos+=places
        print(name,report,flush=True)
        # All other hands stay outside the learning and validation samples.
        origin+=list(provenance(name,base+[u for u in seq if u.hand!='1'],45))
        for sub,units in panel.items():
            data,items=bounds(units,name+'/'+sub)
            coverage+=data
            support+=items
            print(sub,len(units),*(int(x['top']) for x in data),[q['checked'] for q in data],flush=True)
    assert len(coverage)==40
    write(OUT/'openings.csv',origin)
    write(OUT/'tables.csv',summary_rows)
    write(OUT/'ceilings.csv',coverage)
    write(OUT/'support.csv',support)
    write(OUT/'formulas.csv',pos,'sample portion item position cell words'.split())
    write(OUT/'hist.csv',hist,'sample mode matches count'.split())


if __name__=='__main__':
    main()

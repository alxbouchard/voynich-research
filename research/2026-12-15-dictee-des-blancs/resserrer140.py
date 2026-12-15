"""Secondary exactness audit. Split on dictionary membership, never on meaning."""
from tarif140 import *
from pages140 import scopes, texts, dissect, rows
import time

def update(rows,occ,upper,lo,nodes):
    cand=make_flow(rows,occ,lo,nodes)
    alt=tidy(rows,initial(rows,occ,cand),10)
    if len({w for r,cs in zip(rows,alt) for w in labels(r,cs)})<len({w for r,cs in zip(rows,upper) for w in labels(r,cs)}):
        return alt
    return upper


def improve(tags,nodes):
    face=restore('preuves/faces')
    for tag,g in scopes(dissect(rows())):
        if tag not in face or (tags and tag not in tags):continue
        record=face[tag]
        a=texts(g)
        c,used=bounds(a,record)
        if c['exact']:continue
        t0=time.monotonic()
        cuts=update(a,counts(a),record['cuts'],c['lower'],nodes)
        new,found=bounds(a,dict(record,cuts=cuts))
        print(tag,c['lower'],c['upper'],new['upper'],round(time.monotonic()-t0,2),flush=True)
        if len(found)<len(used):
            save(cuts,'optima/'+tag)
if __name__=='__main__':improve(sys.argv[2:],int(sys.argv[1]))

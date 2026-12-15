"""Compute precise ceilings and leave short contradictions and witnesses."""
from check153 import *
from announce153 import announcements

def short_core(g):
    # Minimal cardinality infeasible subset in lexicographic order.
    for size in range(1,11):
        for subset in itertools.combinations(ROWS,size):
            if g.find(size,subset) is None:return subset
    return ()

def encoded_announcement(r):
    return {a:str(b) for a,b in r.items()}

def solve():
    sealed=read('predictions')
    assert sealed==[encoded_announcement(r) for r in announcements()]
    bounds=[]
    detail=[]
    predictions=[]
    for mode,predicted in zip(MODES,sealed,strict=True):
        labels,blocks=prepare(mode,ROWS)
        _,m,_,axis,_=mode
        rows=create(labels,blocks,m,ROWS)
        graph=Graph(rows)
        n,pick,key=graph.best()
        core=short_core(graph)
        permitted=successes(labels,blocks,m,key)
        assert permitted==set(i for i,_ in pick)
        forced=[]
        for j in HOLD:
            for side in ['top','bottom']:
                v=predicted['rank%d_%s'%(j+1,side)]
                if v:
                    found=[q+1 for q in ROWS if holds(v,blocks[q],m)]
                    forced.append((j,found))
                    predictions.append(dict(**metadata(mode),rank=j+1,side=side,output=v,
                        hit=int(j+1 in found),specific=int(found==[j+1]),ranks=' '.join(map(str,found))))
        assert (graph.find(8,OTHER) is not None)==bool(int(predicted['possible']))
        item=dict(**metadata(mode),capacity=n,first_impossible_size=len(core),
               contradiction=' '.join(str(i+1) for i in core),example_table=print_key(key),
               example_ranks=' '.join(str(i+1) for i in sorted(permitted)),n_forced=len(forced))
        bounds.append(item)
        print(' '.join(mode),n,core,flush=True)
        for j in ROWS:
            hit=list(candidates(labels[j],blocks[j],m,key))
            detail.append(dict(**metadata(mode),rank=j+1,block=(j+1 if axis=='LR' else 10-j),
                         lines=' '.join(labels[j]),maps=len(rows[j]),core=int(j in core),
                         serves=int(bool(hit)),matches=' '.join(f'{x}={y}' for _,x,y in hit)))
    write('ceilings',bounds)
    write('examples',detail)
    if predictions:write('evaluation',predictions)
    print('maxima',Counter((r['model'],r['capacity']) for r in bounds))

if __name__=='__main__':solve()

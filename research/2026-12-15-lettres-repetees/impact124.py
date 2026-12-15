"""Frozen order-free clue solver, new witness selected from page fingerprints only."""
from recover124 import *
sys.path.insert(0,str(ROOT.parent/'2026-12-15-cinq-mots'))
import certificate121 as corr


def main():
    assert digest_bytes(UDHR/'voynich_now.txt')==h.PINS['voynich.now']
    assert (UDHR/'voynich_now.txt').read_bytes()==h.source('voynich.now').read_bytes()
    evidence=[]
    notes=[]
    for name in ('f1r','f1v','f2r'):
        ws=corpus([name])[:72]
        assert len(ws)==72
        for mode in ('literal','clean','holes'):
            pairs=corr.matches(ws,corr.HINTS,mode)
            for pair in pairs:
                corr.check(ws,corr.HINTS,pair,mode)
            stats,sites,keys=corr.stats(ws,corr.HINTS,pairs,mode)
            if mode!='holes':
                u,v,m,items=corr.cert(ws,corr.HINTS,mode)
                assert stats['coordinates']==u and stats['placements']==v
                assert stats['pairs']==m*u and stats['placements_with_keys']==m*v
            loose=next(corr.solve(ws,corr.HINTS,mode,False),None)
            if loose:
                corr.check(ws,corr.HINTS,loose,mode,False)
            evidence.append(dict(page=name,mode=mode,n=len(''.join(ws)),**stats,
                      independent_confirmation=int(mode!='holes'),homophones=int(bool(loose))))
            for idx,indices in enumerate(sites):
                vals=sorted(set(dict(k).get('9','-') for k in keys))
                notes.append(dict(page=name,mode=mode,id=idx+1,n=len(indices),
                           choices=' '.join(map(str,indices)),possible_nine='/'.join(vals),
                           sites=' '.join(edition()[0][name][i-1][0] for i in indices)))
            print(name,mode,stats['placements'],stats['keys'],stats['forced_positions'],stats['mapping'])
    h.write(OUT/'clues.csv',evidence)
    h.write(OUT/'clue_positions.csv',notes)
    assert len(corpus(['f1r'])[6])==4 and len('לביחו')==len('לביתו')==5


if __name__=='__main__':
    main()

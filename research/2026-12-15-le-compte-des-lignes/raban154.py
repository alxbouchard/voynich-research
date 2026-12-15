"""Reg. lat. 124, fols 27v–28r. Inspect the two images before using this audit.
Row fragments below are an informed reconstruction, never a blind OCR test.
A lower-case cell is deliberately masked in the stricter check.
"""
import csv
from pathlib import Path
from itertools import product

if not __debug__:
    raise RuntimeError("Use Python with assertions")
# f. 27v. Rows and columns within the 37 × 37 field, one-based, from top left.
# Per physical row read from left to right. The arms separate on row four.
# Coordinates refer to the photograph, not liturgical left and right.
# Last column is the spelling read in the orange recapitulation on f. 28r.
NOTES = [
    ("upper",2,18,"E ST AOR ITBI OuTo SITo asDO mpMI NANI",
     "ESTORBITOTODOMININAMPASSIOUITA"),
    ("lower",28,18,"A Rv AOC iRRv AbxU isNa ATsp RTES BeLI",
     "ARUOCRUXUNASPESLIBERTATISABIRA"),
    ("left",15,8,"L vX AlA ENET PLAL REUC NEET MUDi NoVI",
     "LUXLAETALUCETDIUINOMUNEREPLENA"),
    ("right",15,28,"V ER IAC gNIN REUt iaUS EMiG RONA tpTE",
     "UERACINUTUSIGNATETPREMIAREGNI"),
]

def norm(s):
    return s.upper().replace('U','V')

def audit():
    cells,results=[],[]
    for place,r0,c0,rows,recap in NOTES:
        bands=rows.split()
        assert list(map(len,bands))==[1,2,3]+[4]*6
        sides={'down':[], 'up':[]}
        for j,band in enumerate(bands):
            left=[] if j<2 else ([c0] if j==2 else [c0+2-j,c0+3-j])
            right=[c0] if not j else [c0+j-1,c0+j]
            for col,ch in zip(left+right,band,strict=True):
                arm='up' if col in left else 'down'
                sides[arm].append((r0+j,col,ch))
        # Visit the apex, go down the right arm, up the left. Within rows,
        # always left to right. Do not count the shared apex twice.
        side1=sides['down']
        side2=sorted(sides['up'],key=lambda t:(-t[0],t[1]))
        assert (len(side1),len(side2))==(17,13)
        vs=norm(recap.replace('PREMIA','PRAEMIA'))
        rec=norm(recap)
        seq=norm(''.join(c for _,_,c in side1+side2))
        assert len(vs)==30
        different=[i for i,(x,y) in enumerate(zip(seq,vs,strict=True),1) if x!=y]
        assert different==([21] if place=='right' else [])
        assert seq.replace("PROEMIA","PREMIA")==rec
        for i,(row,col,ch) in enumerate(side1+side2,1):
            cells.append(dict(figure=place,rank=i,row=row,column=col,arm='down' if i<=17 else 'up',
                              reading=norm(ch),mask=int(ch.islower()),edition=vs[i-1]))
        # Directional diagnostics. Do not fit fresh reading orders per figure.
        for start_left,flip_right,flip_left in product((False,True),repeat=3):
            arms=[]
            for j,arm in enumerate([side1[1:],side2]):
                key=lambda t:(-t[0] if bool(j)^start_left else t[0],
                              -t[1] if (flip_left if j else flip_right) else t[1])
                arms.append(sorted(arm,key=key))
            test=side1[:1]+(arms[1]+arms[0] if start_left else arms[0]+arms[1])
            ds=[(ch,vs[i]) for i,(_,_,ch) in enumerate(test)]
            results.append(dict(figure=place,top_row=r0,apex_col=c0,positions=len(seq),
                                ink_recap=len(rec),edition=len(vs),first_arm="left" if start_left else "right",
                                reverse_right=int(flip_right),reverse_left=int(flip_left),
                                masked=sum(x.islower() for x,y in ds),
                                mismatches=sum(norm(x)!=y for x,y in ds),
                                mismatches_retained=sum(x.isupper() and norm(x)!=y for x,y in ds)))
    assert len(set((r['row'],r['column']) for r in cells))==len(cells)==120
    assert all(1<=r['row']<=37 and 1<=r['column']<=37 for r in cells)
    for name,table in [('raban_cells',cells),('raban_routes',results)]:
        p=Path(__file__).resolve().parent/'resultats'
        p.mkdir(exist_ok=True)
        with (p/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=table[0].keys(),lineterminator='\n')
            w.writeheader()
            w.writerows(table)
    print('Four figures, 120 cells. Differences by route:',
          [sum(r["mismatches"] for r in results[k::8]) for k in range(8)])

if __name__=='__main__':
    audit()

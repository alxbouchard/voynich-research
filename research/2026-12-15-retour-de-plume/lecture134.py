"""Secondary orientation audit. Does the human final reach the right edge?"""
from context134 import *
from ink134 import evaluate
def main():
    _,rg=archive('register')
    rows=list(csv.DictReader((OUT/'photographs.csv').open()))
    keep=[]
    out=[]
    for r in rows:
        row=rg[r['loc']]
        g=row["glyphs"][-1]
        d=row["ink"][2]-g[4]
        out.append(dict(location=r["loc"],glyph=g[0],right=row["ink"][2],right_glyph=g[4],
            difference=d,question=d>10))
        if d<=10:
            keep.append({k:float(r[k]) if r[k] else None for k in ("error","estimate","truth")})
    iv.write_csv(OUT/"alignment.csv",out)
    iv.dump(OUT/"without_right_edge_mismatch.json",evaluate(keep))
    print(len(keep),evaluate(keep))
if __name__=="__main__":
    main()

"""Retrospective accounting of the projected support loss. No new test."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import frame
import bench
import workshop


def decompose(cells):
    sizes = Counter()
    for row in cells:
        a,b = (sum(row[e+"_"+p] for p in ("bare","o","qo")) for e in "nl")
        sizes[a,b] += 1
    total = sum((a+b)*m for (a,b),m in sizes.items())
    single = sizes[1,0]+sizes[0,1]
    repeated = sum(sizes.values())-single
    paired = sum(m for (a,b),m in sizes.items() if a and b)
    arms = [sum(k[j]*m for k,m in sizes.items() if all(k)) for j in (0,1)]
    return dict(joins=total,keys=sum(sizes.values()),single=single,repeated=repeated,
                paired=paired,paired_n=arms[0],paired_l=arms[1],
                repeated_per_100=round(100*repeated/total,6),
                paired_pct_of_repeated=round(100*paired/repeated,6),
                r7_size_ok=int(min(arms)>=100 and len({r["sheet"] for r in cells if r["matched"]})>=5))


def profile(root,book):
    cells,_ = bench.projection(root,book)
    return decompose(cells)


def explain(root,directory,out):
    prior = frame.csvread(directory/"benchmark/projected.csv")
    source = bench.corpus(root,"ZL")
    folds = workshop.fit_folds(source,bench)
    rows = []
    for record in prior:
        mode,seed = record["mode"],int(record["seed"])
        book = bench.b_only(source) if mode=="ZL" else workshop.draw(folds,mode,seed)[0]
        d = profile(root,book)
        for a,b in (("matched","paired"),("n","paired_n"),("l","paired_l")):
            frame.check(int(record[a])==d[b],"projection support "+mode)
        rows.append(dict(mode=mode,seed=seed,**d))
    out.mkdir(exist_ok=False)
    frame.put(out/"support.csv",rows)
    recs = list(bench.table_summary(rows))
    frame.put(out/"support_summary.csv",recs)
    print(rows[0])
    for mode in bench.ARMS:
        print(mode,{r["metric"]:r["avg"] for r in recs if r["mode"]==mode})


if __name__=="__main__":
    if len(sys.argv)!=4:
        raise SystemExit("python3 -I -B support.py REPO DIRECTORY NEW_FOLDER")
    explain(*(Path(s) for s in sys.argv[1:]))

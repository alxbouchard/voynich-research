"""Check the package without the source transcriptions. Does not simulate."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import balance
import bench
import frame
import frequency
import measure
import reader
import recount
import support


def check(ok,msg):
    if not ok:
        raise ValueError("verification failed: "+msg)


def manifest():
    paths = set()
    for line in (HERE/"MANIFEST.sha256").read_text("ascii").splitlines():
        digest,name = line.split("  ")
        p = HERE/name
        check(p.resolve().is_relative_to(HERE) and not p.is_symlink() and name not in paths,name)
        content = p.read_bytes()
        check(content.isascii() and sha256(content).hexdigest()==digest,name+" sha256")
        paths.add(name)
    stored = {p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()
              and "__pycache__" not in p.parts and p.name!=".DS_Store"}
    check(paths|{"MANIFEST.sha256"}==stored,"file list. Use a clean directory")
    print("Checked",len(paths),"ASCII files and SHA-256 digests.")


def json_file(name):
    return json.loads((HERE/name).read_text("ascii"))


def csv_file(name):
    return frame.csvread(HERE/name)


def calibration():
    gate = json_file("controls/gate.json")
    totals = Counter()
    seeds = set()
    checks = csv_file("controls/controls.csv")
    for r in checks:
        seed,n,win,active,least,sign = [int(r[k]) for k in ("seed","trial","positive","active","worst","num")]
        i = ("1","2","4","8","local").index(r["arm"])
        j = ("ZL","IT").index(r["edition"])
        check(seed==21210600+10000*j+100000*i+n and 0<=n<2000 and seed not in seeds,"seed")
        seeds.add(seed)
        check(0<=win<=active<=13 and int(r["den"])>0,"support")
        prob = F(sum(comb(active,k) for k in range(win,active+1)),1<<active)
        hit = sign>0 and least>0 and prob<=F(1,20) and active>=6
        check(F(r["tail"])==prob and int(r["passed"])==int(hit),"trial "+str(seed))
        totals[r["edition"],r["arm"]] += int(hit)
    check(len(seeds)==20000,"control coverage")
    check({(ed,k):v for ed,w in gate["counts"].items() for k,v in w.items()}==totals,"gate sums")
    check(measure.check_gate(HERE),"frozen gate")
    print("20,000 internal control decisions and the calibration gate checked.")


def primary():
    recount.reconstruct(HERE)
    log = csv_file("observed/sites.csv")
    check(len(log)==3230,"observed sites")
    cells = list(measure.make_cases(log))
    stored = csv_file("observed/cells.csv")
    check([{k:str(v) for k,v in r.items()} for r in cells]==stored,"cells from sites")
    full = {(r["edition"],r["panel"],r["core"]):r for r in cells}
    for v in log:
        cell = full[v["edition"],v["panel"],v["core"]]
        check(int(v["matched"])==cell["matched"] and
              int(v["conditional"])==int(cell["conditional"] and v["prefix"]!="-"),"support flag")
    results = json_file("observed/decision.json")
    check(results["reproduced"] and results["admitted"] and not results["shared_signal"]
          and results["stable"],"decision")
    for ed in ("ZL","IT"):
        outcomes = {r["outcome"]:r for r in csv_file("observed/estimates.csv")
                    if r["edition"]==ed and r["sample"]=="round7"}
        target = {"ZL":[42.,-2.7],"IT":[41.1,-6.5]}[ed]
        check([round(float(outcomes[tag]["difference_pp"]),1) for tag in ("o","qo")]==target,"public claim")
        check(int(outcomes["either"]["sheet_positive"])==13,"13 positive pooled")
        check(sum(F(outcomes[k]["difference_exact"]) for k in ("bare","o","qo"))==0,"complements")
        check(sum(x["edition"]==ed for x in csv_file("audit/bare_after_n.csv"))==
              (40 if ed=="ZL" else 42),"unprefixed examples")
        check(sum(x["edition"]==ed for x in csv_file("audit/same_line.csv"))==
              (12 if ed=="ZL" else 14),"same line examples")
        info = support.decompose([c for c in cells if c["edition"]==ed])
        check(info["paired"]==int(outcomes["o"]["matched"]),"paired support")
    for drop in csv_file("observed/leave_out.csv"):
        if drop["outcome"]=="given_prefix_o":
            check(float(drop["difference_pp"])>0,"deletion sign")
    with TemporaryDirectory(prefix="reader-check-") as temp:
        path = Path(temp)/"review"
        reader.render(HERE,path)
        for name in ("CAS.txt","LECTEUR.html"):
            check((path/name).read_bytes()==(HERE/"review"/name).read_bytes(),"reader "+name)


def models():
    rows = csv_file("benchmark/checked.csv")
    raw = csv_file("benchmark/raw.csv")
    refs = bench.reference()
    check(len(raw)==len(refs)==len(rows),"simulation frame")
    labels = set()
    for row,gaps in zip(rows,raw):
        key = row["mode"],int(row["seed"])
        check(key==(gaps["mode"],int(gaps["seed"])) and key not in labels,"simulation identity")
        labels.add(key)
        stats = {k:(float(v) if k in ("n","l","n_l","doubles","singleton_tokens") else int(v))
                 for k,v in row.items() if k not in ("mode","seed")}
        counts = Counter()
        for end in "nl":
            for p,t in zip(bench.PREFIX,("bare","o","qo")):
                counts[end,p] = int(gaps[end+"_"+t])
        bench.validate(refs,*key,stats,counts)
        recalculated = bench.raw_gap(counts)
        check(all(str(v)==gaps[k] for k,v in recalculated.items()),"split "+repr(key))
        check(abs(stats["n_l"]*100-recalculated["either_pp"])<1e-7,"501 total")
    check(sum(int(v["repeated"]) for v in raw if v["mode"]=="group")==2873,"239.42")
    support_rows = csv_file("coverage/support.csv")
    check(len(support_rows)==37 and sum(int(x["r7_size_ok"]) for x in support_rows)==1
          and support_rows[0]["mode"]=="ZL" and support_rows[0]["r7_size_ok"]=="1","R7 thresholds")
    for row in csv_file("frequency/decomposition.csv"):
        check(abs(float(row["gap"])-float(row["freq_component"])-float(row["residual_gap"]))<1e-6,
              "support decomposition")
    check(balance.exhaustive()==400 and frequency.exhaustive()==150,"conditional arithmetic")
    print("38 checked profiles, raw prefix splits and 550 small enumeration checks passed.")


if __name__=="__main__":
    manifest()
    calibration()
    primary()
    models()
    print("Offline checks complete. Run replay.py with a repository path to regenerate all 27 outputs.")

"""Independent implementation for internal checking, using no project imports.

Read the two pinned texts, select the slots again, fit rational vote tables,
score the listed pairs, enumerate sign assignments and check every deletion.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
from string import ascii_lowercase
import csv
import re
import json
import sys

HOME = Path(__file__).resolve().parent
SOURCES = {
    "ZL": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "IT": ("IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5")
}
OTHER = {"T":"M", "M":"T"}
HALF = F(1,2)


def check(ok, what):
    if not ok:
        raise ValueError("inconsistent " + what)


def read(path):
    with Path(path).open(encoding="ascii", newline="") as src:
        return list(csv.DictReader(src))


def raw_lines(data, ed):
    name, h = SOURCES[ed]
    raw = (data/name).read_bytes()
    check(sha256(raw).hexdigest() == h, name)
    lines = {}
    for line in raw.decode("ascii").splitlines():
        if not line.startswith("<f"):
            continue
        head, sep, body = line.partition(">")
        if "." not in head:
            attrs = dict(re.findall(r"\$([A-Z])=([^\s>])", body))
            continue
        attrs.update(re.findall(r"<@([A-Z])=(.)>", body))
        if head[-4:] not in (",+P0",",@P0",",*P0"):
            continue
        if any(s in body for s in ("<%>", "<->", "<~>")):
            continue
        loc = head[1:].split(",")[0]
        a = attrs
        if a.get("L") not in ("A","B") or a.get("H","?") not in "12345" or a.get("I","?") not in "ABCHPSTZ":
            continue
        fields = re.split(r"([.,])", re.sub("<[^>]*>", "", body.strip()))
        check(loc not in lines, "source locus")
        lines[loc] = ((a["Q"]+a["B"], a["H"], a["I"], a["L"]), fields[::2], fields[1::2])
    return lines


def inventory(data):
    zl, it = [raw_lines(data, ed) for ed in SOURCES]
    frame = []
    ids, initials = {}, {}
    for loc in sorted(zl.keys() & it.keys()):
        attr, w, d = zl[loc]
        alt, v, e = it[loc]
        if attr != alt or d != e:
            continue
        for j in range(0, len(w)-2, 2):
            if w[j] != v[j] or set(d[max(0,j-2):j+2]) != {"."}:
                continue
            if any(re.fullmatch("[a-z]+", token) is None
                   for doc in (w,v) for token in doc[max(0,j-1):j+2]):
                continue
            initials[loc, j+1] = (w[j], w[j+1][0], v[j+1][0])
            frame.append([loc,j,len(w),*attr,ids.setdefault(w[j],len(ids))])
    csv_frame = [list(r.values()) for r in read(HOME/"shape/slots.csv")]
    check([[str(i) for i in row] for row in frame] == csv_frame, "candidate universe")
    return frame, initials


def fit(rows, ed, q, omit=""):
    grouped = defaultdict(list)
    for r in rows:
        if r["sheet"][0]!=q or r["sheet"]==omit or (omit=="hand2" and r["hand"]=="2"):
            continue
        grouped[r["loc"],r["role"]].append(r[ed])
    count = Counter()
    for (_, position), letters in grouped.items():
        for a in letters:
            count[a,position] += F(1,len(letters))
    values = {a:(count[a,"L"]+HALF)/(count[a,"I"]+HALF) for a in ascii_lowercase}
    return values, count


def compare(values, a, b):
    return (values[a] > values[b]) - (values[a] < values[b])


def tally(data, folder):
    frame, initials = inventory(data)
    frozen = {g: read(HOME/("plan/output/odd_"+g+".csv")) for g in ("L","right")}
    lines = {p[k] for ps in frozen.values() for p in ps for k in ("site","control")}
    anchors = {p["first"] for ps in frozen.values() for p in ps}
    training = []
    for i,(loc,j,_,sheet,hand,_,_,code) in enumerate(frame):
        x, a, b = initials[loc,j+1]
        if loc not in lines and x not in anchors and sheet[0] in OTHER:
            training.append(dict(site=str(i),loc=loc,anchor=str(j+1),role="I" if j else "L",
                                 sheet=sheet,hand=hand,x=str(code),ZL=a,IT=b))
    check(training == read(folder/"fit/training.csv"), "training membership, exclusions or letters")
    check((len(lines), len(anchors), len(training))==(302,58,836), "sample sizes")
    models = {}
    weights = json.loads((folder/"fit/weights.json").read_text("ascii"))
    table = read(folder/"fit/table.csv")
    check(len(table)==104, "table size")
    for ed,q in product(SOURCES, "MT"):
        pieces = sorted({r["sheet"] for r in training if r["sheet"][0]==q})
        if q=="T":
            pieces.append("hand2")
        for omit in [""]+pieces:
            rates, nums = fit(training,ed,q,omit)
            models[ed,q,omit] = rates
            ranks = [sorted(set(rates.values())).index(rates[a]) for a in ascii_lowercase]
            check(ranks==weights[ed][q]["ranks"][omit or "full"], "ranks")
            if not omit:
                rows = [r for r in table if r["source"]==q and r["edition"]==ed]
                check([r["letter"] for r in rows]==list(ascii_lowercase), "all letters")
                for r, rank in zip(rows,ranks):
                    check(int(r["rank"])==rank and OTHER[q]==r["target"],"published ranking")
                    for key,role in (("start","L"),("interior","I")):
                        check(int(r[key])==int(r["denominator"])*nums[r["letter"],role],"votes")

    obs = folder/"observed"
    gen = Random(91352617)
    grouped, answers, rest = defaultdict(list), [], []
    seen = set()
    for g, ps in frozen.items():
        for ident, r in enumerate(ps, 1):
            q = r["quire"]
            left = (r["site"],1)
            inside = (r["control"],int(r["control_anchor_group"]))
            seen.update((left,inside))
            start_side = "R" if gen.getrandbits(1) else "L"
            check(initials[left][0]==initials[inside][0]==r["first"], "exact X")
            for idx, ed in enumerate(SOURCES, 1):
                a,b = initials[left][idx],initials[inside][idx]
                if q in OTHER:
                    delta = compare(models[ed,OTHER[q],""],a,b)
                    grouped[ed,g,q].append((r,a,b,delta))
                else:
                    m,t = [compare(models[ed,z,""],a,b) for z in "MT"]
                    delta = m if m==t else 0
                    rest.append([ed,g,str(ident),q,str(m),str(t),str(delta)])
                side = "tie" if delta==0 else (start_side if delta==1 else ("L" if start_side=="R" else "R"))
                x,y = (a,b) if start_side=="L" else (b,a)
                answers.append([ed,g,str(ident),q,OTHER.get(q,"both"),r["first"],left[0],"2",
                                r["site_sheet"],inside[0],str(inside[1]+1),r["control_sheet"],
                                x,y,start_side,side,str(delta)])
    check(sorted(answers)==sorted(list(r.values()) for r in read(obs/"pairs.csv")), "prediction log")
    check(sorted(rest)==sorted(list(r.values()) for r in read(obs/"other.csv")), "other quires")
    check(len(seen)==322 and len(answers)==362,"coverage")
    print("OK. 3634 sites,",len(training),"training entries, all rankings and",len(answers),"pair rows.")
    print("Initials differing by reading:",sum(r["ZL"]!=r["IT"] for r in training),
          "in training and",sum(initials[u][1]!=initials[u][2] for u in seen),"in evaluation.")
    return grouped, models, obs
# Check the sensitivity studies by explicitly dropping observations and refitting.

def crosscheck(grouped, models, obs):
    removals, expected, outcomes, totals = [], [], {}, {}
    for (ed,g,q), records in grouped.items():
        sites = {p[k] for p,_,_,_ in records for k in ("site_sheet","control_sheet")}
        xs = {p["first"] for p,_,_,_ in records}
        exclusions = ([("test_sheet",v) for v in sites]+[("test_X",v) for v in xs]
                      +[("train_hand" if v=="hand2" else "train_sheet",v)
                        for s,z,v in models if s==ed and z==OTHER[q] and v])
        held, refit = [], []
        for kind, key in exclusions:
            method = models[ed,OTHER[q],key if kind.startswith("train_") else ""]
            keep = [compare(method,a,b) for p,a,b,_ in records
                    if not ((kind=="test_X" and key==p["first"]) or
                            (kind=="test_sheet" and key in (p["site_sheet"],p["control_sheet"])))]
            diff = sum(keep)
            n = len(keep)
            (refit if kind.startswith("train_") else held).append(diff)
            removals.append([ed,g,q,kind,key,str(n),str(diff),str(round((n+diff)/(2*n),9))])
        net = [v for *_,v in records]
        n = len(net)
        value = sum(F(1+i,2) for i in net)/n
        expected.append([ed,g,OTHER[q],q,*map(str,[n,net.count(1),net.count(-1),net.count(0),
                         sum(a==b for _,a,b,_ in records),round(float(value),9),
                         sum(net),min(held),min(refit)])])
        out = Counter()
        for p,a,b,v in records:
            out[p["site_sheet"]] += F(v,4*n)
        outcomes[ed,g,q] = out
        totals[ed,g,q] = value
    for name, check_rows in (("leave_one_out",removals),("cells",expected)):
        check(sorted(check_rows)==sorted(list(r.values()) for r in read(obs/(name+".csv"))), name)
    windows = []
    for ed,g in product(SOURCES, ("L","right")):
        values = [v for q in "MT" for v in outcomes[ed,g,q].values()]
        check(len(values)==11,"11 blocks")
        mean = (totals[ed,g,"M"]+totals[ed,g,"T"])/2
        check(HALF+sum(values)==mean,"block sum")
        # Direct enumeration with signs on rational block contributions.
        n = 2**len(values)
        high = sum(HALF+sum(w*d for w,d in zip(values,flags))>=mean
                   for flags in product((1,-1),repeat=len(values)))
        windows.append([ed,g,str(mean),str(round(float(mean),9)),str(high),str(n),str(round(high/n,9))])
    check(sorted(windows)==sorted(list(r.values()) for r in read(obs/"windows.csv")),"permutations")
    d = json.loads((obs/"decision.json").read_text("ascii"))
    score = min(F(r[2]) for r in windows)
    flags = dict(support=True, direction=all(v>HALF for v in totals.values()),
                 robust=all(int(r[6])>0 for r in removals),
                 blocks=all(int(r[4])*20<=int(r[5]) for r in windows),
                 score=score>=F(675,1000))
    flags["called"] = all(flags.values())
    check(d["checks"]==flags and d["cutoff"]==675 and d["minimum"]==str(score),"decision")
    print("OK.",len(removals),"sensitivity rows, 4 x 2048 blocked assignments, decision",flags["called"])


def certificates(grouped, folder):
    published = read(folder/"audit/cells.csv")
    check(len(published)==len(grouped)==8, "capacity results")
    for row in published:
        records = grouped[row["edition"],row["group"],row["target"]]
        order = row["witness_high_first"]
        cycle = row["cycle"]
        votes = Counter((a,b) for _,a,b,_ in records)
        check(sorted(order)==sorted(set("".join(a+b for a,b in votes))),"witness letters")
        exact = sum((1 if a==b else 2*int(order.index(a)<order.index(b))) for _,a,b,_ in records)
        loose = sum(max(votes[a,b],votes[b,a]) for a in order for b in order)
        if cycle:
            check(len(set(cycle))==len(cycle)==3 and
                  all(votes[u,v]>votes[v,u] for u,v in zip(cycle,cycle[1:]+cycle[:1])), "cycle")
        check(exact==loose-2*int(bool(cycle))==int(row["ordered_halfpoints"])
              and loose==int(row["unconstrained_halfpoints"]), "certified upper and lower bound")
        check(F(exact,2*len(records))==F(row["ordered_fraction"]), "capacity fraction")
    print("OK. All eight maxima certified by direct counts without search.")


if __name__ == "__main__":
    if len(sys.argv)!=3:
        raise SystemExit("python3 -I -B recount.py DATA RESULTS")
    data, folder = (Path(v) for v in sys.argv[1:])
    groups, fits, destination = tally(data, folder)
    crosscheck(groups, fits, destination)
    certificates(groups, folder)

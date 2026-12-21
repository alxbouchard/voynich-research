"""Second parser and cross-product check, using only the pinned line list.

The reader consumes the five explicit ASCII files. The calculations do
not call frame.py, measure.py, bench.py or the historical R7 reader.
"""
import csv
import json
from collections import Counter, defaultdict
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import re
import sys


def require(ok,msg):
    if not ok:
        raise ValueError("second count failed: "+msg)


def read(path):
    with path.open(encoding="ascii",newline="") as fh:
        return list(csv.DictReader(fh))


def write(path,rows):
    with path.open("x",encoding="ascii",newline="") as fh:
        dest = csv.DictWriter(fh,list(rows[0]),lineterminator="\n")
        dest.writeheader()
        dest.writerows(rows)


def unpack(t):
    # Work on a single group, expanding the leftmost transcription.
    s = ""
    skip = False
    for c in t:
        if c==":":
            skip = True
        if c=="]":
            skip = False
        if c not in "[]{}" and not skip:
            s += c
    require(s.isalpha() and s.islower(),"group letters")
    return s


def parse(path,known,ed):
    seen = {}
    headers = {}
    for seq,line in enumerate(path.read_bytes().decode("ascii").splitlines(),1):
        if line.startswith("<f") and "," not in line.partition(">")[0]:
            headers = dict(re.findall(r"\$([A-Z])=(\w)",line))
            continue
        if not line.startswith("<f"):
            continue
        for key,value in re.findall(r"<@([A-Z])=(\w)>",line):
            headers[key] = value
        tag = line[1:line.index(",")] if "," in line else ""
        if tag not in known:
            continue
        require(tag not in seen and headers.get("L")=="B","membership "+tag)
        require(line.split(">",1)[0].endswith("P0"),"P0 "+tag)
        s = re.sub(r"<[^>]+>","",line).strip()
        items = s.replace(",",".").split(".")
        ws = [unpack(t) for t in items]
        sep = "".join(y for y in s if y in ".,")
        require(len(items)==int(known[tag][ed+"_n"])==len(sep)+1,"length "+tag)
        seen[tag] = seq,items,ws,sep,headers["Q"]+headers["B"],headers.get("H","?")
    require(known.keys()==seen.keys(),"all R7 loci")
    return seen


def reader(root):
    known = {r["id"]:r for r in read(root/"research/2026-12-20-round-7/data/common-loci.csv")
             if int(r["used"])}
    require(len(known)==1837,"common loci")
    pairs = {}
    for label,name in (("ZL","ZL3b-n.txt"),("IT","IT2a-n.txt")):
        pairs[label] = parse(root/"voynich_20261028/data"/name,known,label)
    found = {}
    for ed,other in (("ZL","IT"),("IT","ZL")):
        for tag,(row,raw,words,marks,sheet,hand) in pairs[ed].items():
            _,r2,w2,m2,_,_ = pairs[other][tag]
            for j,(prev,word) in enumerate(zip(words,words[1:-1]),1):
                if not prev.endswith(("l","n")):
                    continue
                start = "qo" if word.startswith("qo") else "o" if word.startswith("o") else ""
                core = word[len(start):]
                if len(core)<2 or core[0] not in "ktl":
                    continue
                local = words[j-1:j+1]
                clear = (marks==m2 and raw[j-1:j+1]==local==r2[j-1:j+1]==w2[j-1:j+1]
                         and "," not in marks[max(0,j-2):j+1])
                found[ed,tag,j+1] = (str(row),sheet,hand,tag.split(".")[0],prev,word,
                                     prev[-1],core,start or "-",str(int(clear)))
    return found


def compare_sites(root,directory):
    generated = reader(root)
    rows = read(directory/"observed/sites.csv")
    fields = "row sheet hand panel left right final core prefix strict_both".split()
    logged = {(r["edition"],r["locus"],int(r["index"])):tuple(r[k] for k in fields) for r in rows}
    require(len(logged)==len(rows),"unique sites")
    require(logged.keys()==generated.keys(),"loci and indexes")
    for k in generated:
        require(generated[k]==logged[k],repr(k))
    print("Alternate ASCII reader matched",len(rows),"sites.")
    return rows


def indicator(prefix,kind):
    return {"bare":prefix=="-", "either":prefix!="-", "o":prefix=="o",
            "qo":prefix=="qo","given_prefix_o":prefix=="o"}[kind]


def cross(sites, ed, strict, kind):
    cells = defaultdict(lambda:{"n":[],"l":[]})
    cond = kind=="given_prefix_o"
    for v in sites:
        if (v["edition"]!=ed or (strict and v["strict_both"]!="1")
                or (cond and v["prefix"]=="-")):
            continue
        s = cells[v["sheet"],v["panel"],v["core"]]
        s[v["final"]].append(indicator(v["prefix"],kind))
    tot = Counter()
    panels = set()
    n_mass = l_mass = weight = Q(0)
    by = defaultdict(Q)
    for (sh,panel,c),arms in cells.items():
        x,y = arms["n"],arms["l"]
        if not x or not y:
            continue
        panels.add(panel)
        tot.update(dict(n=len(x),l=len(y),n_yes=sum(x),l_yes=sum(y),matched=1,
                        informative=int(len(set(x+y))==2)))
        for u in x:
            for v in y:
                w = Q(1,len(x)+len(y))
                weight += w
                n_mass += u*w
                l_mass += v*w
                by[sh] += w*(u-v)
    pos = sum(v>0 for v in by.values())
    neg = sum(v<0 for v in by.values())
    tot.update(dict(panels=len(panels),sheets=len(by),sheet_positive=pos,sheet_negative=neg,
                    sheet_ties=len(by)-pos-neg))
    result = dict(tot,weight=str(weight),difference_exact=str((n_mass-l_mass)/weight),
                  adjusted_n=round(100*float(n_mass/weight),8),
                  adjusted_l=round(100*float(l_mass/weight),8),
                  difference_pp=round(100*float((n_mass-l_mass)/weight),8))
    return result,by


def reconstruct(d):
    rows = read(d/"observed/sites.csv")
    lines = read(d/"observed/estimates.csv")
    decision = json.loads((d/"observed/decision.json").read_text("ascii"))
    require(len(lines)==20 and decision["admitted"],"rows")
    for r in lines:
        ed, strict, kind = r["edition"],r["sample"]=="strict_both",r["outcome"]
        got,contrib = cross(rows,ed,strict,kind)
        require(all(str(v)==r[k] for k,v in got.items()),"cross pairs "+str((ed,strict,kind)))
        if kind=="given_prefix_o" and not strict:
            live = [v for v in contrib.values() if v]
            zeros = sum(v<0 for v in live)
            tail = Q(sum(comb(len(live),k) for k in range(zeros+1)),2**len(live))
            check = decision["tests"][ed]
            require(str(tail)==check["sheet_tail"] and tail>Q(1,20),"tail "+ed)
            require(str(sum(contrib.values())-max(contrib.values()))==check["min_numerator"],"removal "+ed)
    print("Cross-pair enumeration matched all 20 estimates and both sign decisions.")


def extra(root,directory,output):
    rows = compare_sites(root,directory)
    reconstruct(directory)
    detailed = []
    within = []
    exceptions = []
    for ed in ("ZL","IT"):
        same = defaultdict(list)
        for v in rows:
            if v["edition"]!=ed:
                continue
            same[v["locus"],v["core"]].append(v)
            if v["final"]=="n" and v["prefix"]=="-":
                exceptions.append(v)
        for (tag,core),obs in same.items():
            if len({v["final"] for v in obs})==2:
                within.append(dict(edition=ed,locus=tag,core=core,
                                   positions=" ".join(v["index"] for v in obs),
                                   pairs=" ".join(v["left"]+"."+v["right"] for v in obs),
                                   strict=int(all(int(v["strict_both"]) for v in obs))))
        for part in ("all","matched","unmatched"):
            for fam in ("*","k","t","l"):
                for end in "nl":
                    kept = [v for v in rows if v["edition"]==ed and v["final"]==end
                            and fam in ("*",v["core"][0]) and
                            (part=="all" or (part=="matched")==bool(int(v["matched"])))]
                    hits = Counter(v["prefix"] for v in kept)
                    detailed.append(dict(edition=ed,part=part,family=fam,final=end,sites=len(kept),
                                         bare=hits["-"],o=hits["o"],qo=hits["qo"],
                                         prefixed=hits["o"]+hits["qo"]))
    output.mkdir(exist_ok=False)
    write(output/"same_line.csv",within)
    write(output/"bare_after_n.csv",exceptions)
    write(output/"all_counts.csv",detailed)
    print("Same line groups",len(within),"unprefixed after n",len(exceptions))


if __name__=="__main__":
    if len(sys.argv)!=4:
        raise SystemExit("python3 -I -B recount.py REPO DIRECTORY NEW_FOLDER")
    extra(*(Path(a) for a in sys.argv[1:]))

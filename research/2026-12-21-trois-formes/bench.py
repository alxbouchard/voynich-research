"""Independent B-only recount of 501-502. No external code or network."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from random import Random
from statistics import mean
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frame
import measure

REF = "6b260cae72a21876b4eba96cc96d4c39bf50bf231b41794c41ca9a5c182dc469"
EXPECTED = {"ZL":(1114,1052,1124,593), "IT":(1168,1103,1123,604)}
RX = re.compile(r"(qo|o)?([ktl][a-z]+)")
PREFIX = ("-", "o", "qo")
ARMS = ("orig","end","group")
SEEDS = range(501,513)


@dataclass(frozen=True)
class Row:
    address: str
    opening: bool
    words: tuple


def corpus(root, edition):
    # Use the 501 parser, including final words, gaps and P1.
    lines = frame.text(root,edition).splitlines()
    language = {}
    pages = {}
    for s in lines:
        m = re.match(r"<(f\w+)>.*?\$L=(\w)",s)
        if m:
            language[m[1]] = m[2]
    for s in lines:
        if re.match(r"<f\w+>",s):
            tags = dict(re.findall(r"\$(\w)=(\w)",s))
            sheet = tags.get("Q","?")+tags.get("B","?")
            hand = tags.get("H","?")
            continue
        head, _, body = s.partition(">")
        m = re.fullmatch(r"<(f\w+)\.(\d+),.P.",head)
        if not m:
            continue
        panel = m[1]
        update = re.search(r"<@H=(\d)>",body)
        if update:
            hand = update[1]
        if language.get(panel) not in ("A","B"):
            continue
        letters = re.sub(r"<[^>]*>", "", body.lstrip().replace("<->",".?."))
        words = tuple(w if re.fullmatch("[a-z]+",w) else "?"
                      for w in re.split("[.,]",letters) if w)
        if words:
            key = (language[panel],sheet,hand,panel)
            pages.setdefault(key,[]).append(Row(panel+"."+m[2],"<%>" in body,words))
    return pages


def joins(words):
    for index in range(1,len(words)):
        prev = words[index-1]
        form = RX.fullmatch(words[index])
        if prev!="?" and form:
            yield index, prev[-1], form[1] or "-", form[2]


def census(book, blocks):
    # Triple frequency counts occurrences, including overlapping windows.
    triples = defaultdict(list)
    vocab = Counter()
    counts = Counter()
    pairs = doubled = 0
    for key, page in book.items():
        frame.check(key[0]=="B","B only")
        for row in page:
            seq = row.words
            vocab.update(v for v in seq if v!="?")
            for i, word in enumerate(seq):
                if i and word!="?" and seq[i-1]!="?":
                    pairs += 1
                    doubled += int(word==seq[i-1])
                    if i>=2 and seq[i-2]!="?":
                        before = seq[i-3] if i>=3 and seq[i-3]!="?" else None
                        triples[seq[i-2:i+1]].append((key,before))
            counts.update((e,p) for _,e,p,_ in joins(seq))
    repeated = Counter()
    for seq, instances in triples.items():
        if len(instances)<2:
            continue
        n = len(instances)
        repeated["repeat"] += n
        for i,name in enumerate(("sheet","hand","panel"),1):
            values = Counter(key[i] for key,_ in instances)
            if len(values)>1:
                repeated[name] += n
            if i==3:
                repeated["local"] += sum(v for v in values.values() if v>1)
        usable = [x for k,x in instances if x is not None]
        if len(set(usable))>1:
            repeated["changed"] += len(usable)
    def pref(end):
        a,b,c = (counts[end,k] for k in PREFIX)
        return (b+c)/(a+b+c)
    n,l = pref("n"),pref("l")
    return dict(blocks=blocks,eligible=sum(counts.values()),n_l=n-l,n=n,l=l,
                doubles=doubled/pairs,singleton_tokens=sum(v==1 for v in vocab.values())/sum(vocab.values()),
                triple_total=sum(map(len,triples.values())),triple_repeat=repeated["repeat"],
                triple_local=repeated["local"],triple_other_panel=repeated["panel"],
                triple_other_sheet=repeated["sheet"],triple_other_hand=repeated["hand"],
                changed=repeated["changed"]),counts


def reference():
    path = frame.BASE/"references.csv"
    frame.check(sha256(path.read_bytes()).hexdigest()==REF,"frozen reference")
    values = frame.csvread(path)
    ref = {(row["mode"],int(row["seed"])):row for row in values}
    keys = {(ed,0) for ed in frame.ED} | {(a,s) for a in ARMS for s in SEEDS}
    frame.check(len(values)==len(ref) and set(ref)==keys,"reference coverage")
    return ref


def validate(ref,mode,seed,stats,counts):
    row = ref[mode,seed]
    frame.check((int(row["size"]),int(row["per1000"])) ==
                ((4,10) if mode=="group" else (0,0)), "reference parameters")
    for k, value in stats.items():
        if isinstance(value,int):
            ok = int(row[k])==value
        else:
            ok = abs(float(row[k])-value)<=1e-12
        frame.check(ok,f"{mode} {seed} {k} got {value} expected {row[k]}")
    if mode in EXPECTED:
        totals = []
        for end in "nl":
            a,b,c = (counts[end,k] for k in PREFIX)
            totals.extend((a+b+c,b+c))
        frame.check(tuple(totals)==EXPECTED[mode],"501 raw counts "+mode)


def b_only(allpages):
    return {k:p for k,p in allpages.items() if k[0]=="B"}


def projection(root,book):
    wanted = {r["id"]:int(r["ZL_n"]) for r in frame.rows(root,"common") if r["used"]=="1"}
    found = {}
    excluded = []
    sites = []
    for (label,sh,hand,panel),page in book.items():
        for row in page:
            loc = row.address
            if loc not in wanted:
                continue
            frame.check(loc not in found,"duplicate 501 line")
            w = row.words
            found[loc] = len(w)
            if len(w)!=wanted[loc]:
                excluded.append((loc,wanted[loc],len(w)))
                continue
            for j,e,p,c in joins(w):
                if e in "nl" and j<len(w)-1:
                    sites.append(dict(edition="ZL",sheet=sh,panel=panel,core=c,prefix=p,final=e))
    excluded.extend((loc,wanted[loc],0) for loc in sorted(set(wanted)-set(found)))
    summary = dict(wanted=len(wanted),kept=len(wanted)-len(excluded),excluded=sorted(excluded),
                   masked=sum(r.words.count("?") for pg in book.values() for r in pg
                              if r.address in wanted and wanted[r.address]==len(r.words)))
    return list(measure.make_cases(sites)),summary
def raw_gap(counts):
    out = {}
    for e in "nl":
        a,b,c = (counts[e,p] for p in PREFIX)
        out[e] = a+b+c
        out[e+"_bare"],out[e+"_o"],out[e+"_qo"] = a,b,c
    for tag in ("bare","o","qo","either"):
        def yes(e):
            return out[e]-out[e+"_bare"] if tag=="either" else out[e+"_"+tag]
        out[tag+"_pp"] = measure.percent(Fraction(yes("n"),out["n"])-Fraction(yes("l"),out["l"]))
    return out


def matched_gap(cells):
    stats = {name:measure.estimate(cells,name)[0] for name in ("bare","o","qo","either")}
    both = stats["either"]
    out = {k:both[k] for k in ("matched","panels","sheets")}
    for e in "nl":
        out[e] = both[e]
        for tag in ("bare","o","qo"):
            out[e+"_"+tag] = stats[tag][e+"_yes"]
    for tag,info in stats.items():
        out[tag+"_pp"] = info["difference_pp"]
    return out


def table_summary(data):
    for mode in ARMS:
        sample = [v for v in data if v["mode"]==mode]
        frame.check([v["seed"] for v in sample]==list(SEEDS),"all reference seeds")
        for metric in sample[0]:
            if metric in ("mode","seed"):
                continue
            entries = [v[metric] for v in sample]
            yield dict(mode=mode,metric=metric,books=len(entries),avg=round(mean(entries),8),
                       minimum=min(entries),maximum=max(entries))


def compare(root, out):
    import workshop
    checks = []
    books = []
    ref = reference()
    zl = corpus(root,"ZL")
    def admit(mode,seed,book,blocks):
        stats, data = census(book,blocks)
        validate(ref,mode,seed,stats,data)
        checks.append(dict(mode=mode,seed=seed,**stats))
        books.append((mode,seed,book,data,stats["triple_repeat"]))
    admit("ZL",0,b_only(zl),0)
    admit("IT",0,b_only(corpus(root,"IT")),0)
    folds = workshop.fit_folds(zl,sys.modules[__name__])
    for mode in ARMS:
        for seed in SEEDS:
            book,k = workshop.draw(folds,mode,seed)
            frame.check(book.keys()==books[0][2].keys(),"B panel coverage")
            admit(mode,seed,book,k)
    frame.check(len(checks)==len(ref),"all reference rows checked")
    print("Matched all",len(checks),"reference rows, including both readings of the manuscript.")
    raw = []
    adjusted = []
    common = None
    for mode,seed,book,counts,repeat in books:
        raw.append(dict(mode=mode,seed=seed,repeated=repeat,**raw_gap(counts)))
        if mode=="IT":
            continue
        cases,layout = projection(root,book)
        if common is None:
            common = layout
        frame.check(common==layout,"identical 501 mask on 1837 ZL lines")
        adjusted.append(dict(mode=mode,seed=seed,**matched_gap(cases)))
    out.mkdir(exist_ok=False)
    frame.put(out/"checked.csv",checks)
    frame.save(out/"projection.json",common)
    for ident,data in (("raw",raw),("projected",adjusted)):
        frame.put(out/(ident+".csv"),data)
        summary = list(table_summary(data))
        frame.put(out/(ident+"_summary.csv"),summary)
        for row in data:
            if not row["seed"]:
                print(ident,row)
        for mode in ARMS:
            print(ident,mode,{v["metric"]:v["avg"] for v in summary if v["mode"]==mode})


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("python3 -I -B bench.py REPO NEW_FOLDER")
    compare(Path(sys.argv[1]),Path(sys.argv[2]))

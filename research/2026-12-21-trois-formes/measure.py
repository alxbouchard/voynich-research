"""Reproduce R7-I, then apply the conditional check if the control gate cleared."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import frame as f
import control

LOCK={"design/margins.csv":"bca5849851f34915e32c752449d9682d749828dcb5bf79c4e30ffa7868babf86",
      "controls/controls.csv":"dc148fdb54c7fb1b2c6c8ef5f25c8d9343066582e9684c84b900e7a6bc7b9ad8",
      "controls/gate.json":"2f731c86b7bbeb070007b24d8eb599eebaa1ae9e5689ac20faf6390fffd3457e"}
LEVELS=("bare","o","qo","either","given_prefix_o")
TAGS=("sheet","panel","core","family","quire")


def check_gate(directory):
    for name,h in LOCK.items():
        f.check(sha256((directory/name).read_bytes()).hexdigest()==h,name)
    gate=json.loads((directory/"controls/gate.json").read_text("ascii"))
    return gate["passed"] and all(v["8"]>=1600 and v["1"]<=100 and v["local"]<=100
                                  for v in gate["counts"].values())


def make_cases(records):
    for (ed,sh,panel,core),ct in sorted(f.strata(records).items()):
        n,o,q=map(lambda pref:ct["n",pref],("-","o","qo"))
        l,a,b=map(lambda pref:ct["l",pref],("-","o","qo"))
        yield dict(edition=ed,sheet=sh,panel=panel,core=core,family=core[0],quire=sh[0],
                   n_bare=n,n_o=o,n_qo=q,l_bare=l,l_o=a,l_qo=b,
                   matched=int((n+o+q)>0 and (l+a+b)>0),
                   conditional=int((o+q)>0 and (a+b)>0),
                   informative=int(min(o+q,a+b,o+a,q+b)>0))


def totals(row,ending,what):
    bare,o,q=[row[ending+"_"+s] for s in ("bare","o","qo")]
    total=o+q if what=="given_prefix_o" else bare+o+q
    success={"bare":bare,"o":o,"qo":q,"either":o+q,"given_prefix_o":o}[what]
    return total,success


def percent(v):
    return round(100*float(v),8)


def estimate(cases,what):
    mass=left=right=F(0)
    any_size=Counter()
    by=defaultdict(F)
    valid=[]
    points=0
    for r in cases:
        a,u=totals(r,"n",what)
        b,v=totals(r,"l",what)
        if min(a,b)==0:
            continue
        valid.append(r)
        any_size.update(dict(n=a,n_yes=u,l=b,l_yes=v))
        mass+=F(a*b,a+b)
        left+=F(b*u,a+b)
        right+=F(a*v,a+b)
        by[r["sheet"]]+=F(b*u-a*v,a+b)
        points+=int((u+v)>0 and (u+v)<a+b)
    if not mass:
        return None
    pos=sum(n>0 for n in by.values())
    active=sum(n!=0 for n in by.values())
    m=left-right
    f.check(sum(by.values())==m,"contribution identity")
    return dict(outcome=what,**any_size,matched=len(valid),informative=points,
                panels=len({r["panel"] for r in valid}),sheets=len(by),
                sheet_positive=pos,sheet_negative=active-pos,sheet_ties=len(by)-active,
                adjusted_n=percent(left/mass),adjusted_l=percent(right/mass),
                difference_pp=percent(m/mass),difference_exact=str(m/mass),
                weight=str(mass)),by


def truth(cases,ed):
    subset=[v for v in cases if v["edition"]==ed]
    result,by=estimate(subset,"given_prefix_o")
    active=result["sheet_positive"]+result["sheet_negative"]
    p=control.tail(result["sheet_positive"],active)
    smallest=sum(by.values())-max(by.values())
    score=F(result["difference_exact"])
    passed=score>0 and active>=6 and p<=F(1,20) and smallest>0
    return dict(sheet_pos=result["sheet_positive"],sheet_nonzero=active,
                sheet_tail=str(p),tail=float(p),difference_pp=percent(score),
                min_numerator=str(smallest),positive=bool(passed))


def analyze(root,directory,out):
    gate=check_gate(directory)
    raw=f.events(root)
    before,checked=f.margins(root)
    f.check([list(map(str,t.values())) for t in before]==
            [list(t.values()) for t in f.csvread(directory/"design/margins.csv")],"margins")
    cases=list(make_cases(raw))
    f.check(len(cases)==checked,"all strata")
    archived={r["source"]:r for r in f.rows(root,"totals") if r["contrast"]=="I" and r["source"] in f.ED}
    all_estimates=[]
    details=[]
    drops=[]
    rules={}
    levels=LEVELS if gate else LEVELS[:-1]
    strict=list(make_cases([r for r in raw if r["strict_both"]]))
    for ed in f.ED:
        ed_rows=[r for r in cases if r["edition"]==ed]
        matched=[r for r in ed_rows if r["matched"]]
        full={k:estimate(matched,k)[0] for k in levels}
        for k,d in full.items():
            all_estimates.append(dict(edition=ed,sample="round7",**d))
        either=full["either"]
        f.check(sum(F(full[k]["difference_exact"]) for k in ("o","qo"))==
                F(either["difference_exact"])==-F(full["bare"]["difference_exact"]),"decomposition")
        ar=archived[ed]
        f.check([int(ar[z]) for z in ("a","u","b","v","strata","sheets","panels")]==
                [either[z] for z in ("n","n_yes","l","l_yes","matched","sheets","panels")],"R7 counts")
        f.check(abs(float(ar["gap"])-float(F(either["difference_exact"])))<1e-9,"R7 weighted sum")
        # Descriptive sensitivity on the intersection only. Two rows refer
        # to the same cells and are never added. No new decision gate.
        for k in levels:
            side=estimate([r for r in strict if r["edition"]==ed],k)
            if side:
                all_estimates.append(dict(edition=ed,sample="strict_both",**side[0]))
        for tag in TAGS:
            for value in sorted({r[tag] for r in matched}):
                keep=[r for r in matched if r[tag]==value]
                omit=[r for r in matched if r[tag]!=value]
                for k in levels:
                    one=estimate(keep,k)
                    if one:
                        details.append(dict(edition=ed,by=tag,value=value,**one[0]))
                    if tag!="panel" and one:
                        rest=estimate(omit,k)
                        drops.append(dict(edition=ed,drop=tag,key=value,outcome=k,
                                          retained=rest[0]["matched"] if rest else 0,
                                          difference_pp=rest[0]["difference_pp"] if rest else ""))
        hit=truth(cases,ed) if gate else {"positive":False}
        relevant=[r for r in drops if r["edition"]==ed and r["outcome"]=="given_prefix_o"]
        hit["positive_after_every_removal"]=bool(relevant) and all(
               v["retained"]>0 and v["difference_pp"]>0 for v in relevant)
        rules[ed]=hit
    keys={(r["edition"],r["panel"],r["core"]):r for r in cases}
    for r in raw:
        cell=keys[r["edition"],r["panel"],r["core"]]
        r["matched"]=cell["matched"]
        r["conditional"]=int(cell["conditional"] and r["prefix"]!="-")
    out.mkdir(exist_ok=False)
    for name,table in (("sites",raw),("cells",cases),("estimates",all_estimates),
                       ("parts",details),("leave_out",drops)):
        f.put(out/(name+".csv"),table)
    proposed={"ZL":{"o":42.0,"qo":-2.7},"IT":{"o":41.1,"qo":-6.5}}
    rounded={ed:{v["outcome"]:round(v["difference_pp"],1) for v in all_estimates if
                v["edition"]==ed and v["sample"]=="round7" and v["outcome"] in ("o","qo")}
                for ed in f.ED}
    summary=dict(R7_cells=checked,rounded=rounded,reproduced=proposed==rounded,
                 admitted=gate,tests=rules,shared_signal=all(t["positive"] for t in rules.values()),
                 stable=all(t["positive_after_every_removal"] for t in rules.values()))
    f.save(out/"decision.json",summary)
    print(summary)


if __name__=="__main__":
    if len(sys.argv)!=4:
        raise SystemExit("python3 -I -B measure.py REPO DIRECTORY NEW_FOLDER")
    analyze(*(Path(a) for a in sys.argv[1:]))

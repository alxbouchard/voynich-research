"""Independent implementation on the two written editions and public regression."""
from score133 import iv, BASE, OUT, HOME
from collections import defaultdict
from fractions import Fraction as F
from itertools import groupby
from csv import DictReader
from math import isclose

def score(seq):
    pairs=[]
    for row in seq:
        words=row.words
        pairs.append([(words[j],words[j+1]) for j in range(len(words)-1) if row.pair(j)])
    stats=[0,F(),F(),F(),F(),0]
    for left in range(len(seq)):
        for gap in (6,4,2):
            if left+gap>=len(seq): continue
            right=left+gap
            if min(len(pairs[left]),len(pairs[right]))<3: continue
            banned=set(seq[left].words)|set(seq[right].words)
            for t in seq[left+gap//2].words:
                if not t or not 4<=len(t)<=8: continue
                if t in banned:
                    stats[5]+=1
                    continue
                stats[0]+=1
                for ix,which in [(1,left),(3,right)]:
                    freq=len(pairs[which])
                    m=len(t)-3
                    for cut in range(2,len(t)-1):
                        found=0
                        possible=0
                        for a,b in pairs[which]:
                            if a[:cut]!=t[:cut]: continue
                            if b[-(len(t)-cut):]==t[cut:]:
                                found+=1
                            possible+=sum(d.endswith(t[cut:]) for _,d in pairs[which])
                        stats[ix]+=F(found,m)
                        stats[ix+1]+=F(possible,m*freq)
    return stats
def main():
    count=0
    exact={(r["tr"],r["group"]):r for r in DictReader((OUT/"observed.csv").open())}
    for tr in ("IT","ZL"):
        lines,_=iv.read_ivt(tr+"-char")
        rows=[r for r in DictReader((OUT/"pages.csv").open()) if r["tr"]==tr]
        totals=defaultdict(lambda:[F()]*6)
        for (key,sub),r in zip(groupby(lines,key=lambda x:(x.group,x.sheet,x.page,x.hand)),rows,strict=True):
            assert key==tuple(r[f] for f in ("group","sheet","page","hand"))
            stats=score(list(sub))
            for i,k in enumerate(("tests","above","above_control","below","below_control","skips")):
                assert isclose(float(stats[i]),float(r[k]),abs_tol=1e-6)
                totals[key[0]][i]+=stats[i]
            count+=1
        for lang,(n,a,b,c,d,w) in totals.items():
            answer=exact[tr,lang]
            assert isclose(float(answer["net1000"]),float((a-b-c+d)*1000/n),abs_tol=1e-8)
            assert n==int(answer["tests"]) and w==int(answer["excluded"])
    assert count==392
    print(count, "edition/page/hand runs checked with explicit pairs and rational arithmetic")
if __name__=="__main__":
    main()

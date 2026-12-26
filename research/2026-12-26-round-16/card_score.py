"""Projected distance on the same pixel scale. No alignment key needed."""
import csv, math, sys, json
from pathlib import Path
from card_sheets import controls

def distance(record):
    if record["quality"] not in ("A","B"):return None
    if any(record[k]=="NA" for k in ("shoulder","hand")):return None
    ends=[tuple(map(int,record[k].split(","))) for k in ("shoulder","hand")]
    assert all(len(e)==2 and min(e)>=0 and max(e)<200 for e in ends)
    return math.dist(*ends)

def compare(target,left,right,common):
    if not common or any(v is None for v in (target,left,right)):
        return {"decision":"abstain"}
    gap=target-max(left,right)
    return dict(rank=1+sum(x>target for x in (left,right)),
                tied=target in (left,right),gap=gap,
                descriptive="ahead" if gap>=12 else "behind" if gap<=-12 else "close",
                decision="ahead" if gap>20 else "behind" if gap< -20 else "open")

def check():
    assert controls()["gate"]
    assert distance(dict(quality="A",shoulder="10,10",hand="13,14"))==5
    assert distance(dict(quality="B",shoulder="NA",hand="13,14")) is None
    assert distance(dict(quality="C",shoulder="10,10",hand="13,14")) is None
    for values,expected in [
      ((51,30,20,True),"ahead"),((50,30,20,True),"open"),((5,7,40,True),"behind"),
      ((11,11,11,True),"open"),((31,15,16,True),"open"),((90,1,2,False),"abstain"),
      ((75,10,None,True),"abstain"),((10,30,29,True),"open")]:
        assert compare(*values)["decision"]==expected
    assert compare(12,12,13,True)["tied"]
    assert compare(12,12,13,True)["rank"]==2
    return True

if __name__=="__main__":
    assert check()
    if len(sys.argv)==1:
        print(controls(),"distance & ranks OK")
    else:
        # File 1: observations. File 2: [{"target":..., "left":..., "right":...,
        # "common":true},...]. Establish common scale separately before comparing.
        with open(sys.argv[1],newline="",encoding="utf8") as f:
            obs=list(csv.DictReader(f))
        d={int(r["card"]):distance(r) for r in obs}
        assert len(obs)==51 and set(d)==set(range(1,52))
        for row in json.loads(Path(sys.argv[2]).read_text()):
            ids=[row[k] for k in ("target","left","right")]
            assert len(set(ids))==3 and type(row["common"]) is bool
            vals=[d[j] for j in ids]
            print(ids,vals,compare(*vals,row["common"]))

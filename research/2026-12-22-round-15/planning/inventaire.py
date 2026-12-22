"""Compter les positions à partir de la PR 45. Aucune analyse lexicale."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import csv
import json
import sys

base = Path(sys.argv[1]) / "research"
p = base / "2026-11-18-paires-ingredients/notices/paragraphes.json"
s = base / "2026-12-14-deux-voix/resultats/02-liens/stars.csv"
m = base / "2026-12-22-conventions/tables/lines.csv"
for f, digest in [(p,"9069339d82bb3c480d7053b3eaaccda9f12c89dc0b3b03a64ef855d086397b02"),(s,"034440e633d3ddc66942a5b247deda4891b727c08f5c65e1cc993a4b77ae4837"),(m,"41189a85321ffec31a5eb957bb4a37b1b94b0f8a0284f5107a1175dd112d5fc1")]:
    if sha256(f.read_bytes()).hexdigest() != digest:
        raise ValueError("Version différente pour " + f.name)
ps = json.loads(p.read_text(encoding="utf-8"))["accord"]
def rows(f):
    with f.open(encoding="utf-8",newline="") as stream:
        return {r["locus"]:r for r in csv.DictReader(stream)}
stars, margins = rows(s), rows(m)
assert (len(ps),sum(map(len,ps)),len(stars),len(margins)) == (261,972,323,1084)
result = []
for block in ps:
    loci = [s.split(",")[0] for s in block]
    inner = loci[1:-1]
    valid = [x for x in inner if x in stars and stars[x]["matches"] == "1"]
    witnesses = [x for x in inner if x not in stars]
    if not valid or not witnesses:
        continue
    for k in valid:
        assert margins[k]["group"]=="C" and margins[k]["nearest"]=="1"
        assert all(margins[x]["group"]=="B" for x in witnesses)
        result.append(["T"+margins[k]["sheet"],loci[0],loci[-1],k,len(witnesses),margins[k]["status"]])
assert len(result)==26 and len(set(x[1] for x in result))==10
assert Counter(x[0] for x in result)==Counter(T6=18,T1=4,T2=1,T3=1,T4=1,T5=1)
writer = csv.writer(sys.stdout,lineterminator="\n")
writer.writerow(["bifeuillet","debut_bloc","fin_bloc","etoile","lignes_internes_sans_etoile","statut_marge_precedente"])
writer.writerows(result)

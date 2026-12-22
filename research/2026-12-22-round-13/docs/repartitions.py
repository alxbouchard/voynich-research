"""Count admissible label exchanges, without reading any manuscript text."""
import csv, itertools, collections, math, json
from pathlib import Path
here=Path(__file__).resolve().parent
with (here/'paires_candidates.csv').open(encoding='utf8') as f: rows=list(csv.DictReader(f))
def key(r,fields):
    return tuple(r[f] for f in fields)
def active(r):
    return float(r['bleu_1_pct'])>=.03
def exact(fields,sub):
    # An exchange switches which of the earlier/later leaves bears blue for every
    # retained comparison on the same sheet. Keep totals for each stratum fixed.
    units=sorted({r['feuille'] for r in sub})
    def count(code):
        return collections.Counter(key(r,fields) for r in sub if active(r)!=code.get(r['feuille'],False))
    true=count({})
    solutions=[switch for switch in itertools.product([False,True],repeat=len(units))
               if count(dict(zip(units,switch)))==true]
    return len(solutions)
out={}
for k,fields in [('cahier',['cahier']),('cahier_main',['cahier','main']),
                 ('cahier_main_cote',['cahier','main','cote'])]:
    per={q:exact(fields,[r for r in rows if r['cahier']==q]) for q in sorted({r['cahier'] for r in rows})}
    out[k]=dict(repartitions_par_cahier=per,total=math.prod(per.values()),minimum_p_unilateral=1/math.prod(per.values()))
print(out)
assert [d['total'] for d in out.values()]==[32,4,1]
(here/'repartitions.json').write_text(json.dumps(out,indent=2)+'\n')

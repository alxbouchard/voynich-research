"""Post-result error classification. Does not change rules or gate."""
from pathlib import Path
from collections import Counter
import json
from model import assignments,regular,units
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text())


def reachable(word,target,model,minimum):
    states={0}
    for u in units(word):
        values=[u] if regular(u) else [v for v,info in model['rules'].get(u,{}).items() if len(info['groups'])>=minimum]
        states={i+len(v) for i in states for v in values if target[i:i+len(v)]==v}
    return len(target) in states


def main():
    model=read(ROOT/'development/MODEL.json');rows=read(ROOT/'results/EVALUATED.json');counts=Counter();cases=[]
    for r in rows:
        if r['prediction'] is None or r['prediction']==r['target']:continue
        assert not reachable(r['source'],r['target'],model,2)
        paths=assignments(r['source'],r['target'])
        if paths is None:reason='formal_parse_overflow'
        elif not paths:reason='reference_outside_visible_letter_model'
        elif reachable(r['source'],r['target'],model,1):reason='attested_value_below_two_group_threshold'
        else:reason='needed_rule_not_observed_in_training'
        counts[reason]+=1;cases.append({**r,'diagnosis':reason})
    out={'post_hoc':True,'scope':'Diagnostic only; formal incompatibility may reflect transcription/editorial changes or token alignment, not proven absence of historical meaning.',
         'counts':dict(counts),'cases':cases}
    (ROOT/'results/diagnosis.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(dict(counts))


if __name__=='__main__':main()

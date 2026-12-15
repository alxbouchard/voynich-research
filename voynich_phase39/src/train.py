from pathlib import Path
import json
from model import fit,anchored_pairs,assignments,expand
ROOT=Path(__file__).resolve().parents[1]
def save(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')


def main():
    # Only the training records are sent to fitting or printed during development.
    rows=[r for r in json.loads((ROOT/'sources/records.json').read_text()) if r['split']=='train' and r['lang'] in ['Latin','French']]
    model,evidence,alignment=fit(rows)
    save(ROOT/'development/MODEL.json',model);save(ROOT/'development/EVIDENCE.json',evidence)
    save(ROOT/'development/ALIGNMENT.json',alignment)
    print({'fit_records':len(rows),'fit_groups':model['fit_groups'],'rules':len(model['rules']),
           'evidence_pairs':len(evidence),'dictionary_forms':len(model['words'])})
    print({u:{v:len(s['groups']) for v,s in values.items()} for u,values in model['rules'].items() if u in ['ꝑ','ꝓ','ꝰ','⁊','\uf1ac','qͥ','ũ']})


if __name__=='__main__':main()

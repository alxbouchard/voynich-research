"""R16 C. Compare already coded drawings. This module does not identify iconography."""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / 'results'

def rows(fn):
    with open(fn, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def write(fn, data):
    (OUT/fn).write_text(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False)+'\n',encoding='utf8')

def compare(first, second):
    assert len(first)==9 and set(first)==set(second)
    same, different, unknown = [], [], []
    for key, v in first.items():
        w=second[key]
        assert v and w
        if '?' in (v,w):
            unknown.append(key)
        elif v==w:
            same.append(key)
        else:
            different.append(key)
    return dict(agree=same, disagree=different, unknown=unknown,
                n_agree=len(same), n_disagree=len(different), n_unknown=len(unknown))

def calibrate():
    data=rows(HERE/'series_controls.csv')
    assert len(data)==9
    assets={r['item'] for name in ['libraries.csv','zodiac.csv'] for r in rows(OUT/name)}
    book={}
    for k in ['MC','VC','MP','VP','Y']:
        book[k]={r['sign']:r[k] for r in data}
        assert all(set(r[k+'_item'].split('|'))<=assets for r in data)
    paired={a+'_'+b:compare(book[a],book[b]) for a,b in [('MC','VC'),('MP','VP')]}
    contrast={a+'_'+b:compare(book[a],book[b]) for a,b in [('MP','MC'),('VP','VC')]}
    ok=(all(r['n_agree']>=7 for r in paired.values()) and
        all(r['n_disagree']>=3 for r in contrast.values()))
    write('series_controls.json',dict(homologous=paired, different_scenes=contrast, passed=ok))
    if not ok:
        raise SystemExit('Stop before checking the candidate')
    return book['Y']

def check(expected):
    scenes=rows(HERE/'heidelberg.csv')
    assert len(scenes)==12
    assert {r['item'] for r in scenes}=={r['item'] for r in rows(OUT/'libraries.csv') if r['library']=='hd'}
    key={r['sign']:r['value'] for r in scenes}
    if set(key)!=set(expected)|{'Capricorn','Aquarius','Sagittarius'} or key['Sagittarius']!='human_crossbow':
        raise SystemExit('Candidate not eligible')
    out=compare(expected,{k:key[k] for k in expected})
    out['decision']=('incompatible' if out['n_disagree']>=3 else
                     'follow_up' if out['n_agree']>=7 else 'undetermined')
    write('series.json',out)

if __name__=='__main__':
    forecast=calibrate()
    if sys.argv[1:]==['check']:
        check(forecast)
    elif len(sys.argv)>1:
        raise SystemExit('series.py [check]')

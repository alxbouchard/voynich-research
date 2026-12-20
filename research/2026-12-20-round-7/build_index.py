from pathlib import Path
import json, csv, base64,hashlib
def js(p):return json.loads(Path(p).read_bytes())
def rows(f):
    with Path(f).open(encoding='utf8',newline='')as z:return list(csv.DictReader(z))
x=rows('results/B/effects.csv');s=rows('results/B/sensitivity.csv')
panels={}
for c in ['I','E']:
    for mask in ['full','odd','even','drop_quire_T']:
        selected=[r for r in (x if mask=='full'else s)if r['contrast']==c and r.get('sample','full')==mask]
        assert len(selected)==102
        def observed(r):
            return {'source':r['source'],'adequate':r['adequate']=='True',**{k:float(r[k])for k in ['a','b','u','v','sheets','strata','gap','adj1','adj2']}}
        panels[c+'/'+mask]={'true':list(map(observed,selected[:2])),'books':[[float(r['gap']) if r['gap']else None,r['adequate']=='True',int(r['seed'])]for r in selected[2:]]}
data=dict(entries=js('results/D/index.json'),panels=panels,themes=js('data/themes.json'),hypotheses=js('data/hypotheses.json'))
src=json.dumps(data,ensure_ascii=True,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
code=Path('app.js').read_text(encoding='utf-8').replace('__DATA__',src)
assert all(p not in code.lower()for p in ('</script','eval(','innerhtml','document.write(','fetch(','localstorage','xmlhttprequest'))
digest=base64.b64encode(hashlib.sha256(code.encode('utf-8')).digest()).decode()
html=Path('layout.html').read_text(encoding='utf-8').replace('__JS__',code).replace('__HASH__',digest)
p=Path('Voynich-Round-7-2026-12-20.html')
p.write_text(html,encoding='utf8')
print(p.name,p.stat().st_size)

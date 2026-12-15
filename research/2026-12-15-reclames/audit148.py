"""Join the visual audit to IIIF links and test exclusions. No inferred readings."""
from margins148 import *

def audit():
    def get(name):return read(OUT/(name+'.csv'))
    notes=read(HERE/'details.csv')
    shots=get('details')
    frames=get('yale')
    tops=get('tops')
    assert len({v['oid'] for v in frames+tops})==129
    assert len(shots)==len(notes)==44
    assert len({v['tag'] for v in shots})==39
    assert all(v['id']==d['id'] and None not in v and v['note'] and v['decision'] for v,d in zip(notes,shots))
    assert {s['url'] for s,v in zip(shots,notes) if v['decision']=='marque'}=={r['photo'] for r in get('gatherings') if r['seen']=='1'}
    assert {v['next'] for v in get('gatherings') if v['bridge']=='1'}<={v['page'] for v in tops}
    assert len({q['scan'] for q in get('openings')})==14 and len(get('munich_versos'))==26
    assert [v['scan'] for v in read(HERE/'munich.csv')]==[v['scan'] for v in get('munich_versos')]
    assert all(v['correct']=='1' for v in get('transfer'))
    assert len(get('registration'))==2
    for r in get('registration'):
        assert float(r['right_base'])>max(float(v) for k,v in r.items() if k.startswith('right_') and k!='right_base' and v)
    save('annotated',[dict(**s,decision=v['decision'],note=v['note']) for s,v in zip(shots,notes)])
    L=['# Détails examinés au format natif','','Les liens ouvrent les régions du MS 408 de Yale. Les vues d30 et d31 se lisent après un demi-tour. Le mot « marque » désigne ici la numérotation des cahiers.','','| Zone | Décision | Vérification |','|---|---|---|']
    for v in get('annotated'):
        L.append(f"| [{v['id']} · {v['page']}]({v['url']}) | {v['decision']} | {v['note']} |")
    (OUT/'PHOTOS.md').write_text('\n'.join(L)+'\n',encoding='utf8')
if __name__=='__main__':audit()

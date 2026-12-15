"""Find a numerical candidate, then keep only integer-verifiable statements."""
from pages140 import *
from tarif140 import witness


def tables_for_pages():
    a,b,gates=verify_controls()
    assert gates['allow_rejection']
    lines=rows()
    assert len(lines)==937
    bank=dissect(lines)
    chosen=[r for r in bank if not r['recurrent']]
    assert len(chosen)==1052 and complexity(texts(chosen))==5615
    write(OUT/'segments.csv',bank)
    write(OUT/'attaches.csv',endpoints(lines))
    store={}
    for tag,group in scopes(bank):
        key=tag.split('-')[1]
        if not key.startswith('f') or key=='fit':continue
        wc=witness(texts(group),12)
        store[tag]=wc
        if len(store)%20==0: print('faces',len(store),tag,tally(tag,group,wc)['lower'],flush=True)
    save(store,'preuves/faces')
    sample=[tally(k,g,store[k]) for k,g in scopes(bank) if k in store]
    write(OUT/'par_face.csv',sample)
    for n in [0,1]:
        sel=[q for q in sample if q['recurrent']==n]
        print(n,len(sel),sum(q['reject'] for q in sel),max(q['lower'] for q in sel))


def pools(tags):
    assert verify_controls()[-1]['allow_rejection']
    bank=dissect(rows())
    for tag,group in scopes(bank):
        if tag not in tags:continue
        wc=witness(texts(group),0)
        print(tally(tag,group,wc),flush=True)
        save(wc,'preuves/'+tag)


def confirm():
    logs=[]
    store=restore('preuves/faces')
    for name,group in scopes(dissect(rows())):
        item=store[name] if name in store else restore('preuves/'+name)
        logs.append(tally(name,group,item))
    write(OUT/'bornes.csv',logs)
    verify_cases()


if __name__=='__main__':
    if sys.argv[1]=='pages':tables_for_pages()
    elif sys.argv[1]=='pools':pools(sys.argv[2:])
    elif sys.argv[1]=='check':confirm()
    else:raise ValueError('pages, pools or check')

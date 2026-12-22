"""Feasibility counts only. No transcript body is used as a predictor."""
import csv, hashlib, itertools, json, re, sys
from collections import defaultdict, Counter
from pathlib import Path

BASE=Path(sys.argv[1])
OUTPUT=Path(__file__).resolve().parent
def get_file(name,sha):
    data=(BASE/name).read_bytes()
    if hashlib.sha256(data).hexdigest()!=sha: raise ValueError('Version inattendue pour '+name)
    return data.decode('utf8')
colors=json.loads(get_file('research/2026-12-09-mots-et-couleurs/COULEURS.json',
                            '4a9bf70874c2d0a5799c9e176c6bbf3717f765465d71de0a936db67a44576b49'))
photos={r['page']:r for r in csv.DictReader(get_file('research/2026-12-15-feuilles-et-ombelles/resultats/yale.csv',
                 'e03e76f21221e1706ed554e8f82a4c148a81707c824dc72b4cbed1f805bdecb9').splitlines())}
def directory(name,sha):
    meta={}; prose=set()
    for line in get_file('voynich_20261028/data/'+name,sha).splitlines():
        m=re.match(r'<(f\w+)>\s+<!(.*)>',line)
        if m: meta[m[1]]=dict(re.findall(r'\$(\w)=(\w+)',m[2]))
        locus=re.match(r'<(f\w+)\.\d+\w*,.P[^>]*>',line)
        if locus:prose.add(locus[1])
    ok={p for p in prose if p in colors and meta[p].get('I')=='H'}
    return {p:tuple(meta[p].get(k) for k in 'QBHL') for p in sorted(ok)}
pages=directory('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc')
assert pages==directory('IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')
assert set(pages)==set(photos)-{'f65r'}
def blue(p): return colors[p]['bleu']>=0.0003
def red(p): return colors[p]['rouge']>=0.001
def index(p):return (int(p[1:-1]),p[-1])
by=defaultdict(list)
for p,(q,b,h,l) in pages.items():
    assert q+b==photos[p]['sheet'] and (h or '?')+(l or '?')==photos[p]['stratum']
    by[q+b].append(p)
pairs=[]; all_rows=[]; stages=Counter()
for sheet,faces in sorted(by.items()):
    groups=[(a,b) for a,b in itertools.combinations(sorted(faces,key=index),2)
            if all(pages[a]) and pages[a]==pages[b] and blue(a)!=blue(b)]
    strict=[(a,b) for a,b in groups if red(a)==red(b) and a[-1]==b[-1]]
    for label,mask in [('bleu_different',groups),('meme_rouge',[1 for a,b in groups if red(a)==red(b)]),
                       ('meme_cote',[1 for a,b in groups if a[-1]==b[-1]]),('les_deux',strict)]:
        stages[label]+=bool(mask)
    for p in sorted(faces,key=index):
        all_rows.append(dict(feuille=sheet,page=p,main=pages[p][2],classe=pages[p][3],
                            bleu_pct=round(100*colors[p]['bleu'],7),rouge_pct=round(100*colors[p]['rouge'],7),
                            bleu=int(blue(p)),rouge=int(red(p)),yale=photos[p]['url']))
    for a,b in strict:
        pairs.append(dict(feuille=sheet,cahier=sheet[0],main=pages[a][2],classe=pages[a][3],
                          cote=a[-1],page_1=a,page_2=b,bleu_1_pct=round(100*colors[a]['bleu'],7),
                          bleu_2_pct=round(100*colors[b]['bleu'],7),rouge_sur_les_deux=int(red(a)),
                          nb_paires_sur_feuille=len(strict),photo_1=photos[a]['url'],photo_2=photos[b]['url']))
for f,rows in [('paires_candidates.csv',pairs),('inventaire_119.csv',all_rows)]:
    with (OUTPUT/f).open('w',newline='',encoding='utf8') as h:
        writer=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
# A different, stronger question: could both pages carry both colours?
# Answering it requires a separate inventory. A pixel count cannot assign a
# colour to an organ or show whether the two drawings invert a relation.
both=[p for p in pages if blue(p) and red(p)]
dual_pairs=[(a,b) for a,b in itertools.combinations(sorted(both,key=index),2)
            if all(pages[a]) and pages[a]==pages[b] and a[-1]==b[-1]]
dual=dict(pages=len(both),sheets=len({pages[p][:2] for p in both}),
          quires=len({pages[p][0] for p in both}),same_side_pairs=dual_pairs)
assert dual==dict(pages=16,sheets=14,quires=6,same_side_pairs=[('f44r','f45r')])
# Upper bound only. Matching by quire instead of sheet still permits very few
# comparisons. We do not check, or assume, a colour contrast between organs.
looser=Counter((pages[p][0],pages[p][2],pages[p][3],p[-1]) for p in both if all(pages[p]))
dual['max_disjoint_by_quire_hand_class_side']=sum(n//2 for n in looser.values())
assert dual['max_disjoint_by_quire_hand_class_side']==4
counter=dict(both_colours=dual,pages=len(pages),sheets=len(by),blue=sum(map(blue,pages)),red=sum(map(red,pages)),
             stages=dict(stages),number_pairs=len(pairs),number_sheets=len({r['feuille'] for r in pairs}),
             number_quires=len({r['cahier'] for r in pairs}),number_hands=len({r['main'] for r in pairs}),
             by_quire=dict(Counter(k[0] for k in sorted({r['feuille'] for r in pairs}))),
             pairs_per_sheet=dict(Counter(r['feuille'] for r in pairs)))
print(json.dumps(counter,indent=2))
assert len(pages)==119 and len(by)==33 and len(pairs)==21 and counter['number_sheets']==18
(OUTPUT/'effectifs.json').write_text(json.dumps(counter,indent=2)+'\n')

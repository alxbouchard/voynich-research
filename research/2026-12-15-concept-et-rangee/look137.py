"""Fixed single-turn compatibility. Missing, multiple and forced cases stay distinct."""
from model137 import iv, OLD, OUT, assess, checked, code, inverse
from table136 import text, strict
from collections import Counter, defaultdict
from itertools import product
import sys
import json
import re


def plant_keys():
    checked('comparer.py')
    sys.path.insert(0,str(OLD))
    import comparer as c
    assert c.HERE.resolve()==OLD
    ed={}
    for name in ('IT','ZL'):
        iv.read_pin(iv.IVT/iv.FNS[name])
        for mode in ('separe','joint'):
            ed[name+'_'+mode]=c.load_edition(iv.IVT/iv.FNS[name],mode=='separe')
    full=json.loads(checked('registre/registre.json'))
    index={r['fragment']:r for r in full['fragments']}
    pairs,log=c.select_records(full,ed)
    assert len(pairs)==19 and len(index)==40
    assert pairs==json.loads((OLD/'RESULTATS.json').read_text())['couples']
    iv.write_csv(OUT/'selection.csv',[dict(fragment=r['fragment'],reason=r['decision']) for r in log])
    return index,pairs,ed


def meta(tr):
    page={}
    hands=defaultdict(set)
    for raw in text(tr):
        if m:=iv.PAGE.match(raw):
            data=dict(iv.META.findall(m[2]))
            page[m[1]]=data
            current=data.get('H','?')
        if m:=iv.LINE.match(raw):
            if z:=iv.HAND.search(m[5]):
                current=z[1]
            if m[4] in ('P0','Pt'):
                hands[m[1]].add(current)
    return {p:dict(sheet=r['Q']+r['B'], lang=r.get('L','?'), hand='/'.join(sorted(hands[p])) or '?')
            for p,r in page.items() if 'Q' in r and 'B' in r}


def overlap(a,b,joint):
    return joint.get(a,{}).keys() & joint.get(b,{}).keys()


def build(tag, pages, index, pairs, joint):
    data=meta(tag.split('_')[0])
    labels=[]
    for r in pairs:
        k, w, g=r['fragment'],r['label'],r['page']
        entry=index[k]
        forms=pages[g]['positions']
        assert pages[g]['classe']==data[g]['lang']
        n_plain=sum(bool(re.fullmatch('[a-z]+',u)) for _,_,u in forms)
        n_readable=sum(u in joint for _,_,u in forms)
        rows=joint.get(w,{})
        source=entry['source_page']
        labels.append(dict(edition=tag, fragment=k, quire=entry['quire'],att=entry['attachment'],
                           strict=int(r['strict']), locus=entry['loci'][0], label=w, panel=data[source]['sheet'],
                           target=g, **data[g], row_n=len(rows), rows=' '.join(sorted(map(code,rows))),
                           slots=len(forms), opaque=len(forms)-n_plain, plain=n_plain, supported=n_readable))
    groups=defaultdict(list)
    for row in labels:
        groups[row['quire'],row['lang']].append(row)
    hits=[]
    for key,block in groups.items():
        for r in block:
            tagword=r['label']
            legal=[]
            own=[]
            for b in block:
                pg=b['target']
                for s,(loc,j,w) in enumerate(pages[pg]['positions'],1):
                    common=overlap(tagword,w,joint)
                    if not common:
                        continue
                    z=dict(edition=tag,fragment=r['fragment'],label=tagword,locus=r['locus'],target=r['target'],
                           page=pg,own=int(r is b),rank=s,loc=loc,word_index=j,word=w,
                           n_rows_label=r['row_n'],n_rows_reading=len(joint[w]),
                           compatible=' '.join(sorted(code(a) for a in common)),
                           required=int(len(joint[w])==r['row_n']==1),literal=int(tagword==w))
                    legal.append(pg)
                    hits.append(z)
                    if b is r:
                        own.append(z)
            r.update(peers=len(block)-1, pages=' '.join(sorted(set(legal))), pages_n=len(set(legal)),
                     matches=len(own),forced=sum(z['required'] for z in own),
                     exact=sum(z['literal'] for z in own),
                     unique_win=int(len(block)>1 and bool(own) and len(set(legal))==1))
    return labels,hits


def given(labels, same_hand=False):
    d=defaultdict(list)
    for r in labels:
        d[(r['quire'],r['lang'],r['hand'] if same_hand else '')].append(r)
    return [[{j for j,t in enumerate(g) if t['target'] in r['pages'].split()} for r in g]
            for g in d.values()]


def coherent(labels,hits,joint):
    # A single row per observed spelling. Optimise coverage of actual proposed pairs
    # only. Disconnected components can be solved independently.
    label_index={r['fragment']:r for r in labels}
    candidates=defaultdict(list)
    for h in hits:
        if h['own']:
            candidates[h['fragment']].append(h['word'])
    variables={k:{label_index[k]['label'], *words} for k,words in candidates.items()}
    partial=[]
    used=set()
    for k in sorted(variables):
        if k in used:
            continue
        keys={k}
        names=variables[k].copy()
        while True:
            more={i for i in variables.keys()-keys if variables[i] & names}
            if not more:
                break
            for i in more:
                names.update(variables[i])
            keys.update(more)
        used.update(keys)
        names=sorted(names)
        totals=Counter()
        for assigned in product(*(sorted(joint[w]) for w in names)):
            choice=dict(zip(names,assigned))
            matched=sum(any(choice[label_index[i]['label']]==choice[w] for w in candidates[i])
                        for i in keys)
            totals[matched]+=1
        partial.append((min(totals),max(totals)))
    return dict(min_coherent=sum(x for x,y in partial),max_coherent=sum(y for x,y in partial))


def main():
    _,joint=inverse()
    ix,pairs,ed=plant_keys()
    all_rows=[]
    witnesses=[]
    coverage=[]
    checks=[]
    small=[]
    for tag,(pages,_) in ed.items():
        rows,hits=build(tag,pages,ix,pairs,joint)
        all_rows.extend(rows)
        witnesses.extend(hits)
        info=coherent(rows,hits,joint)
        for att in ('all','strict','sure','faible','pilote_non_cotee'):
            group=[r for r in rows if att=='all' or (att=='strict' and r['strict']) or r['att']==att]
            coverage.append(dict(edition=tag,attachment=att,n=len(group),labels=sum(r['row_n']>0 for r in group),
                                 plain=sum(r['plain'] for r in group),opaque=sum(r['opaque'] for r in group),
                                 supported=sum(r['supported'] for r in group), own=sum(bool(r['matches']) for r in group),
                                 forced=sum(bool(r['forced']) for r in group),
                                 own_exact=sum(bool(r['exact']) for r in group),
                                 no_opaque_supported_label=sum(not r['opaque'] and r['row_n']>0 for r in group),
                                 **(info if att=='all' else dict.fromkeys(info,''))))
        for same in (False,True):
            d=given(rows,same)
            for unique in (True,False):
                checks.append(dict(edition=tag, matched_hand=int(same), only_one=int(unique), **assess(d,unique)))
        for key in ['sheet','panel']:
            for k in sorted({r[key] for r in rows}):
                remaining=[r for r in rows if r[key]!=k]
                d=given(remaining)
                for unique in [True,False]:
                    small.append(dict(edition=tag,removed=key,block=k,only_one=int(unique),
                                      **assess(d,unique)))
    iv.write_csv(OUT/'paires.csv',all_rows)
    iv.write_csv(OUT/'intersection.csv',witnesses,header=('edition fragment label locus target page own '
                 'rank loc word_index word n_rows_label n_rows_reading compatible required literal').split())
    iv.write_csv(OUT/'couverture.csv',coverage)
    iv.write_csv(OUT/'choix.csv',checks)
    iv.write_csv(OUT/'retraits.csv',small)
    print(*[r for r in coverage if r['attachment']=='all'],sep='\n')
    print(*[r for r in checks if r['edition']=='IT_separe'],sep='\n')


if __name__=='__main__':
    main()

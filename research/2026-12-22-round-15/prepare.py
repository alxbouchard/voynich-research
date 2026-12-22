"""Rebuild anonymous, local equality/count sufficient statistics from pinned files."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
from statistics import median
from english import folger, cambridge
from inputs import HERE, manifest, read, save
from sample import (graz, DEV, background, select, candidate, group, identity, make_blind,
                    shingles, digest, card)


def constants(entries):
    profiles = [Counter() for _ in range(5)]
    for e in entries:
        v = e.tokens
        for i,j in enumerate((0,1,len(v)//2,len(v)//2+1)):
            profiles[i][v[j]] += 1
        profiles[4].update(set(v))
    return len(entries), median([len(e.tokens) for e in entries]) if entries else 0, profiles


def summarize(p, bg, cluster, match, repeated):
    n,mid,profiles=bg
    z=p.texts
    # Identifiers are local to one contrast, starting at 0 in first-seen order.
    keep=sorted({*range(6),*range(p.true-6,p.true+6),*range(p.cut-6,p.cut+6)})
    local={}
    windows={str(i):local.setdefault(z[i],len(local)) for i in keep}
    assert len(windows) <= 30
    return dict(source=p.src, group=group(p.src), family=cluster, pair=p.ident,
                match=match, role=p.role, dev=int(p.src in DEV), repeated=int(repeated),
                case=identity(p,'real'), lure=identity(p,'step'),
                true=p.true, step=p.cut, length=len(z), background=n, typical=mid,
                window=windows, counts=[[v[w] for v in profiles] for w in local])


def link(books, pairs):
    # A repeated phrase can link two manuscripts even away from the selected cases.
    parents={s:s for s in books}
    def find(x):
        while x!=parents[x]:
            x=parents[x]
        return x
    ix=defaultdict(set)
    by_pair=defaultdict(set)
    by_dev=set()
    for src,entries in books.items():
        for e in entries:
            for span in shingles(e.tokens):
                ix[span].add(src)
                if src in DEV:
                    by_dev.add(span)
    for p in pairs:
        for span in shingles(p.texts):
            by_pair[span].add(p.ident)
    intersections=Counter()
    for values in ix.values():
        for a,b in combinations(sorted(values),2):
            intersections[(a,b)]+=1
            x,y=sorted((find(a),find(b)))
            parents[y]=x
    repeated=set()
    for span,values in by_pair.items():
        if len(values)>1 or span in by_dev:
            repeated.update(values)
    return {s:find(s) for s in parents},repeated,intersections


def prepare(folder, dest, blind=None):
    stats, books, ledger, pairs, selected, profiles = {}, {}, [], [], {}, {}
    extra=[]
    for row in manifest():
        src=row['source']
        entries, events, report = {'G':graz,'F':folger,'C':cambridge}[group(src)](
            src, read(folder,row))
        mine, log=select(entries,events)
        if entries:
            books[src]=entries
        kept=background(entries,mine)
        profiles[src]=constants(kept)
        stats[src]=dict(source=src,group=row['group'],dev=int(src in DEV),**report,
                        entries=len(entries),events=len(events),background=len(kept),
                        selected_A=len(mine)//2,selected_N=len(mine)//2)
        ledger.extend(log)
        pairs.extend(mine)
        for k in range(0,len(mine),2):
            assert mine[k].role=='A' and mine[k+1].role=='N'
            for p in mine[k:k+2]:
                selected[p.ident]=mine[k].ident
        if src=='MS-ADD-02994':
            # Separate descriptive run on all adjacent pairs, with each test pair
            # removed from its local background. Never used for the primary gate.
            for a,b,k in events:
                p,why=candidate(a,b,k)
                if p:
                    extra.append((p,constants(background(entries,[p]))))
        assert len({location for q in mine for location in q.ids})==2*len(mine)
    clusters,repeated,edges=link(books,pairs)
    records=[summarize(p,profiles[p.src],clusters[p.src],selected[p.ident],
                       p.ident in repeated) for p in pairs]
    exploratory=[summarize(p,prof,clusters[p.src],'overlap',True) for p,prof in extra]
    for name,rows in [('sample',records),('add2994_all',exploratory)]:
        (dest/(name+'.jsonl')).write_text(''.join(
            json.dumps(r,sort_keys=True,separators=(',',':'))+'\n' for r in rows), encoding='utf-8')
    save(dest/'screening.csv', ledger)
    summary=[]
    for src,stat in stats.items():
        stat['family']=clusters.get(src,'')
        summary.append(stat)
    cols=list(dict.fromkeys(k for stat in summary for k in stat))
    save(dest/'inventory.csv',({k:v.get(k,0) for k in cols} for v in summary),cols)
    save(dest/'links12.csv', (dict(first=a,second=b,grams=n) for (a,b),n in sorted(edges.items())),
         ['first','second','grams'])
    for region in ('G','E'):
        take=[p for p in pairs if p.src not in DEV and (group(p.src)=='G')==(region=='G')]
        if blind:
            make_blind(take,blind/('blind'+region))
        if not take:
            raise ValueError(region)
    hashes=[]
    for p in pairs:
        if p.src in DEV:
            continue
        for mode in ('real','step'):
            hashes.append(dict(id=identity(p,mode),sha256=digest(card(p,mode))))
    assert len({r['id'] for r in hashes})==len(hashes)
    save(dest/'card_hashes.csv', sorted(hashes,key=lambda r:r['id']))
    print(len(stats),'sources,',len(pairs),'pairs including development,',len(hashes),'cards')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--private-cards',type=Path)
    a=parser.parse_args()
    a.output.mkdir(exist_ok=True,parents=True)
    prepare(a.sources,a.output,a.private_cards)

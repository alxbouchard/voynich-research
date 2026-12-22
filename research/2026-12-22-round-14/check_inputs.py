"""Integrity checks made before model scores. Run on private copies of the public editions."""
from collections import Counter
from pathlib import Path
import csv
import re
import json
import argparse
from inventory import sha, readcsv, HERE, require, writecsv, MONTHS, registry
from printed import control_input
from stimuli import (SCAFFOLDS, PADS, CUES, OTHER, MARKS, word, FAMILIES, NBOOK,
                     seed, training, scene, card, is_same_inventory, NEGATIVE)
from random import Random


def check_vocabulary(folder):
    # All 64 books plus all single-word strings that can appear in generated examples.
    # This is deliberately a superset of the input vocabulary.
    from printed import WORD
    import ast
    tree=ast.parse((HERE/'stimuli.py').read_text(encoding='utf-8'))
    stock=set()
    for g in ast.walk(tree):
        if isinstance(g,ast.Constant) and isinstance(g.value,str):
            stock.update(g.value.split())
    for row in registry():
        text=(folder/(row['id']+'.txt')).read_text(encoding='utf-8-sig')
        stock.update(WORD.findall(text))
    groups={}
    for item in sorted(stock):
        code=word(item)
        groups.setdefault(code,set()).add(item.casefold())
    coll=[v for v in groups.values() if len(v)>1]
    require(not coll,'word category collision')
    return len(groups)


def check_source_rows(folder):
    # Different record traversal from the selection code. Rebuild each cited excerpt
    # from the unedited byte stream, rather than splitting by the paragraph regex.
    from printed import intervals
    n=0
    files={}
    for r in registry():
        raw=(folder/(r['id']+'.txt')).read_bytes()
        require(sha(raw)==r['sha256'] and len(raw)==int(r['bytes']),'input integrity')
        files[r['id']]=raw.decode('utf-8-sig').split('\n')
    def get(b,l,r):
        return re.sub(r'\s+', ' ', '\n'.join(files[b][l-1:r])).strip()
    texts={}
    for row in readcsv(HERE/'controls/screening.csv'):
        excerpt=get(row['book'],int(row['line']),int(row['last']))
        require(sha(excerpt.encode())==row['sha256'],'paragraph excerpt')
        texts[row['case']]=excerpt
    labels=readcsv(HERE/'controls/anchors.csv')
    for r in labels:
        t=texts[r['case']]
        for k in ['0','1']:
            a=intervals(r['s'+k])
            require(all(t[i:j].strip() and any(c.isalpha() for c in t[i:j]) for i,j in a),'anchor')
            require(re.search(r'\b'+MONTHS[int(r['month'+k])-1]+r'\b',t),'month')
        n+=1
    joined=readcsv(HERE/'controls/joins.csv')
    for r in joined:
        for k in ['0','1']:
            t=get(r['book'],int(r['line'+k]),int(r['last'+k]))
            u,v=int(r['start'+k]),int(r['end'+k])
            require(t[u:v].strip() and MONTHS[int(r['month'+k])-1] in t,'join')
        n+=1
    for r in readcsv(HERE/'controls/times.csv'):
        t=get('69425',int(r['line']),int(r['end']))
        require(sha(t.encode())==r['sha256'],'timing passage')
        n+=int(r['result']=='exploratory')
    return n


def check_design():
    seeds=set()
    for split,num in NBOOK.items():
        for family in FAMILIES:
            if family=='twin':
                continue
            for j in range(num):
                ix=seed(split,family,j)
                require(ix not in seeds,'duplicated book')
                seeds.add(ix)
    examples=training()
    require(Counter(t for x,t in examples)=={0:56,1:56},'training balance')
    # Neither generation domain is the evaluation seed schedule.
    checks=Counter()
    rg=Random(14013333)
    for stage in (1,2):
        for family in FAMILIES:
            for _ in range(30):
                frame=scene(stage,family,rg)
                for truth in (0,1):
                    base=card(family,frame,truth,1-truth)
                    rev=card(family,frame,1-truth,1-truth)
                    require(rev==base[2:]+base[:2],'inverted registry')
                    for v in (0,1):
                        x,z=base[v],base[v+2]
                        require(sorted(w for w in x if w<4)==list(range(4)),'markers')
                        if family in NEGATIVE:
                            require(x==z,'blind producer changes its text')
                            checks['blind_same']+=1
                        elif family!='direct':
                            require(x!=z and is_same_inventory(x,z),'adjacent pairs')
                            require([(i,w) for i,w in enumerate(x) if w<4]==
                                    [(i,w) for i,w in enumerate(z) if w<4],'positions')
                            checks['matched_flip']+=1
                        else:
                            require(Counter(x)==Counter(z) and x!=z,'direct')
                            checks['paired_flip']+=1
    return dict(book_streams=len(seeds),training=len(examples),**checks)


def run(folder):
    records=control_input(folder)
    n=check_source_rows(folder)
    require(n==len(records),'retained cases')
    return dict(sources=len(registry()),confirmatory_human_annotations=0,
                input_tiers=dict(Counter(t[0] for t in records)),word_types_checked=check_vocabulary(folder),
                **check_design())


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    print(json.dumps(run(p.parse_args().folder),indent=2,sort_keys=True))

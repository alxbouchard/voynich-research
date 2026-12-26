"""Additional herbals, without changing the first comparison."""
import argparse
from pathlib import Path
from extraire import addition, inventory, csvrows
from plantes import table, ranks, features, write, checks, gate, selection, test

KEYS = ['l46','it149','pa1078']
PAIRS = [
    (32,82,'boucles rouges et feuilles en étages'),
    (33,81,'serpent seul à droite de deux fleurs'),
    (36,49,'mandragore, chien à gauche, personnage à droite'),
    (73,77,'six fleurs à lobes sombres et tige en plume'),
    (79,87,'trois rameaux, racine grise en lacet'),
    (84,14,'deux fleurs rouges, trois groupes trilobés, étoile sur la racine'),
    (86,21,'deux racines rouges torsadées en V'),
    (95,101,'éventail de lames rouges et petites étoiles aux extrémités')
]


def unordered(data,cache):
    a, b = table(data,'l46'),table(data,'fi')
    v,w = features(a,cache),features(b,cache)
    ab, ba = ranks(v,w),ranks(w,v)
    for i,j,detail in PAIRS:
        s = [int(r['order']) for r in a].index(i)
        t = [int(r['order']) for r in b].index(j)
        yield dict(penn=i,florence=j,detail=detail,rank_in_96=ab[s,t],rank_in_104=ba[t,s])


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache',type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('stage',choices=['controls','select','test'])
    a=parser.parse_args()
    out=a.output
    out.mkdir(exist_ok=True,parents=True)
    rows=inventory()+addition()
    controls=checks(rows,a.cache,KEYS)
    if a.stage=='controls':
        write(out/'controles.csv',controls)
        write(out/'motifs.csv',list(unordered(rows,a.cache)))
    gate(controls)
    if a.stage=='controls':
        return
    locked=selection(rows,a.cache,KEYS)
    if a.stage=='select':
        write(out/'choix.csv',locked)
        return
    if [{k:str(v) for k,v in row.items()} for row in locked]!=csvrows(out/'choix.csv'):
        raise ValueError("selection changed")
    test(rows,a.cache,out,locked,KEYS,tests=12)


if __name__=='__main__':
    run()

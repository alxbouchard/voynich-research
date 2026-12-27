"""Rejouer le tirage unique du pilote, sans dépendance ni accès réseau."""
import json
import random
from pathlib import Path
from string import ascii_uppercase

HERE=Path(__file__).resolve().parent


def tirer():
    fiches=json.loads((HERE/'fiches.json').read_text(encoding='utf-8'))
    rng=random.Random(2026122620)
    retirees=set(rng.sample(range(10),5))
    lots=[]
    for k,ref in enumerate(fiches[:10]):
        site=k+1
        n1,n2,n3=ref['voisins']
        assert len({site,n1,n2,n3}) == 4
        # Ordre de départ verrouillé. 0 code le montage du site.
        numeros=[n3 if k in retirees else site, n1,n2,0]
        rng.shuffle(numeros)
        choix={}
        for key,num in zip(ascii_uppercase[:4],numeros,strict=True):
            texte=fiches[num-1]['texte'] if num else ref['montage']
            nb=fiches[num-1]['bains'] if num else ref['bains_montage']
            choix[key]=dict(source=num,texte=texte,n=[nb,0])
        lots.append(dict(site=site,n=[ref['vue'],0],choix=choix,
                         attendu=next((q for q,item in choix.items() if item['source']==site),'X'),
                         piege=ascii_uppercase[numeros.index(0)]))
    rng.shuffle(lots)
    return {f'L{i:02}':x for i,x in enumerate(lots,1)}


if __name__=='__main__':
    print(json.dumps(tirer(),ensure_ascii=False,indent=2))

"""Inventaire de faisabilité. Aucun modèle appris, aucune prédiction, aucun texte du Voynich."""
import argparse
from collections import Counter
from hashlib import sha256
import csv
import json
from math import comb, fsum
from pathlib import Path
import re
from zipfile import ZipFile

from lxml import html

HERE = Path(__file__).resolve().parent
MOIS = "January February March April May June July August September October November December".split()
RX = re.compile(r"\b(?:" + "|".join(MOIS) + r")\b")
REED = {'archive': 'https://www.gutenberg.org/cache/epub/45676/pg45676-h.zip', 'sha256': '07564b8aee63e9a33fbfb14d304af6124e48456c61667178b0ba916c67d83244', 'bytes': 5077110, 'entries': 199, 'html_sha256': '1574b7391100bd860bf75ddf2ebdbb6747fb526641de91660e27981c18cad3e5'}

def texte(zipfile):
    if zipfile.stat().st_size != REED['bytes'] or sha256(zipfile.read_bytes()).hexdigest() != REED['sha256']:
        raise ValueError("Version de Reed inattendue")
    with ZipFile(zipfile) as z:
        raw = z.read('pg45676-images.html')
        if sha256(raw).hexdigest() != REED['html_sha256']:
            raise ValueError('HTML différent')
        return html.fromstring(raw.decode("utf8"), parser=html.HTMLParser(no_network=True))

def pages(root):
    figures = root.xpath('//div[@class="imgr"]')
    if len(figures)!=192: raise ValueError('Nombre de figures')
    for i, fig in enumerate(figures, 17):
        if fig.xpath('img/@src')!=[f'images/p{i:03}.jpg']:raise ValueError(i)
        sections = {}
        current = None
        for p in fig.itersiblings():
            if p.tag == 'div' and p.get('class') in ('pb','imgr'):break
            if p.tag != 'p' or p.get('class') != 'genus':continue
            para = ' '.join(p.text_content().split())
            marker = re.match(r'^\(([A-C])\)',para)
            if marker:
                current=marker[1]
                sections.setdefault(current,[])
            if current:sections[current].extend(RX.findall(para))
        if not {'A','B'} <= sections.keys():continue
        x,y=sections['A'],sections['B']
        yield dict(page=i,entree_c=int('C' in sections),a=' '.join(x),b=' '.join(y),c=' '.join(sections.get('C',[])),
                   mois_dans_les_deux=int(bool(x and y)),
                   sans_mois_ecrit_commun=int(bool(x and y and set(x).isdisjoint(y))),
                   source=f'https://www.gutenberg.org/cache/epub/45676/pg45676-images.html#Page_{i}')

def queuedeproba(n,k,p):
    return fsum(comb(n,t)*p**t*(1-p)**(n-t) for t in range(k,n+1))

def dimension(n):
    k=next((i for i in range(n+1) if queuedeproba(n,i,.5)<=.05),n+1)
    return dict(n=n,succes_min_si_hasard=k if k<=n else None,
                risque_sous_hasard=round(queuedeproba(n,k,.5),9),
                puissance_si_70_pct=round(queuedeproba(n,k,.7),9))

def main(root):
    items=list(pages(texte(root/'source/45676.zip')))
    with (HERE/'pages.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(items[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(items)
    data={'sha256':REED['sha256'],'pages_ab':len(items),
          'pages_abc':sum(r['entree_c'] for r in items),
          'abc_avec_trois_mois':sum(bool(r['a'] and r['b'] and r['c']) for r in items),
          'mois_dans_les_deux':sum(r['mois_dans_les_deux'] for r in items),
          'sans_mois_ecrit_commun':[r['page'] for r in items if r['sans_mois_ecrit_commun']],
          'illustration_binomiale':[dimension(n) for n in (6,18,40,80)]}
    cache=root/'work/words.json'
    if cache.exists() and (root/'round13/results/eligibility.csv').is_file():
        words=json.loads(cache.read_text())
        months={x.casefold() for x in MOIS}-{'may'}
        with (root/'round13/results/eligibility.csv').open(encoding='utf8') as g:
            keys=[r['key'] for r in csv.DictReader(g) if r['status'] in ('selected','past_first_21','no_match')]
        data['notices']=len(keys)
        data['notices_avec_mois_sauf_may']=dict(Counter(k.split('-')[0] for k in keys if set(words[k]) & months))
    (HERE/'effectifs.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(json.dumps(data,ensure_ascii=False))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dossier',nargs='?',type=Path,default=HERE.parent/'Voynich-Round-13-2026-12-22')
    main(p.parse_args().dossier)

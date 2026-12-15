"""Source links to the exact crops including a smaller overview of long strips."""
from fold150 import read,OUT,HERE

def gallery():
    data={r['page']:r for r in read(OUT/'margins.csv')}
    notes=read(HERE/'notes.csv')
    text=['# Les deux côtés de la couture',
          '', 'Beinecke Rare Book and Manuscript Library, Yale University, MS 408. Les liens ouvrent les détails chez Yale. Les bandes de 640 pixels peuvent inclure le bord de la page qui fait face dans le volume relié. Ce bord ne compte pas parmi les marques de la feuille examinée.',
          '', '## Vingt marges','','| Vue | Deux conduits | Points en haut | Observation |','|---|---|---|---|']
    for a in notes:
        f=a['page']
        r=data[f]
        small=r['detail'].replace('/full/0/', '/300,/0/')
        text.append(f"| [{f}]({small}) · [taille native]({r['detail']}) | {a['branches']} | {a['points']} | {a['observation']} |")
    text+=['','## Vingt-cinq détails','','Les vues c22 et c23 donnent le contexte. Les autres détails sont examinés à leur taille native. Les recadrages sont emboîtés et ne constituent pas des répétitions indépendantes.','','| Repère | Vue | Sujet | Source |','|---|---|---|---|']
    for x in read(OUT/'details.csv'):
        text.append(f"| [{x['id']}]({x['detail']}) | {x['page']} | {x['purpose']} | [Yale {x['oid']}]({x['source']}) |")
    text+=['', '## Autre numérisation','', 'Les quatre autres vues utilisent les [47 tuiles du visualiseur](tiles.csv). Ouvrir une région agrandie de la visionneuse avec les commandes de zoom. Les assemblages exacts sont produits par [fold150.py](../fold150.py).','']
    for f in ('f76v','f83r','f78v','f81r'):
        text.append(f'- [{f}](https://www.jasondavies.com/voynich/#{f}/0.5/0.5/2.00)')
    (OUT/'PHOTOS.md').write_text('\n'.join(text)+'\n',encoding='utf8')
if __name__=='__main__':
    gallery()

"""Data-driven comparison of the two minimizing paths and the out-of-sheet check."""
from html import escape
from xml.etree import ElementTree
from data154 import read,OUT

def draw():
    ink='#122d35'
    muted='#48636b'
    green='#066453'
    dark='#065040'
    rust='#99401f'
    paper='#fffcf5'
    s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 1090" width="1160" height="1090" role="img" aria-labelledby="title desc">',
       '<title id="title">Deux découpages à égalité sur le feuillet 76r</title>',
       '<desc id="desc">Le découpage qui suit la marge donne 187, 128, 127, 186, 187, 187, 260, 187 et 306 caractères EVA. Inverser les longueurs quatre et cinq produit le même écart total. Le comptage par trois lignes ne se confirme pas sur vingt autres faces.</desc>']
    def box(x,y,w,h,c,r=0):
        s.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{c}" rx="{r}"/>')
    def txt(x,y,t,size=20,bold=0,c=ink,font='Arial, sans-serif',pos='start'):
        weight='700' if bold else '400'
        s.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" fill="{c}" font-family="{font}" text-anchor="{pos}">{escape(str(t))}</text>')
    rows=read('page')
    best=[o for o in read('orders') if o['universe']=='all' and o['ZL_distance']==o['IT_distance']=='2']
    assert [o['order'] for o in best]==['322333435','322333534']
    box(0,0,1160,1090,paper)
    txt(60,54,'BEINECKE MS 408     /     76r     /     ÉTUDE 154',17,1,green)
    txt(57,122,'Deux découpages à égalité',54,1,ink,'Georgia, serif')
    txt(60,173,'Sur 1 512 ordres possibles, deux minimisent les écarts entre blocs de même longueur.',23)
    txt(60,209,'La largeur indique le nombre de lignes. Le nombre inscrit donne le total de caractères EVA.',22)
    for y,o,title in zip([292,432],best,('A    D’après les marques de la marge','B    En échangeant les blocs de quatre et de cinq lignes'),strict=True):
        txt(60,y-18,title,21,1)
        start=0
        for size in map(int,o['order']):
            block=rows[start:start+size]
            total=sum(int(r['ZL']) for r in block)
            assert total==sum(int(r['IT']) for r in block)
            x=58+start*36
            w=size*36
            color=dark if total==187 else '#f5d8be' if size==3 else '#e3ebe8'
            box(x+2,y,w-4,82,color,5)
            txt(x+w/2,y+35,total,26,1,paper if total==187 else ink,pos='middle')
            txt(x+w/2,y+63,str(size)+' l.',17,0,paper if total==187 else ink,pos='middle')
            start+=size
        box(1068,y,34,82,'#f2eee6',5)
        txt(1085,y+35,30,17,1,muted,pos='middle')
        txt(1085,y+63,'1 l.',15,0,muted,pos='middle')
    txt(60,553,'Les six premières coupures coïncident. La dernière ligne courte reste hors du score.',21,0,muted)
    txt(60,585,'Après correction pour les 36 mesures essayées, 16 ordres sur 1 512 font aussi bien ou mieux.',21,0,muted)
    box(60,623,1040,2,'#ccd8d3')
    txt(59,685,'La régularité se retrouve-t-elle ailleurs ?',37,1,ink,'Georgia, serif')
    txt(60,729,'Paires de triplets de même total dans 32 autres paragraphes, du début à la dernière série complète.',20)
    for x,title in [(60,'Cahier'),(264,'Édition'),(451,'Comparaisons'),(705,'Attendu¹'),(924,'Observé')]:
        txt(x,787,title,19,1,muted)
    for i,row in enumerate(read('other')):
        y=831+42*i
        if i%2==0:box(52,y-29,1049,40,'#edf1eb',3)
        for x,v in [(60,13 if row['quire']=='M' else 20),(264,row['edition']),
                    (451,row['pairs']),(705,f"{float(row['expected']):.2f}".replace('.',',')),(924,row['equal'])]:
            txt(x,y,v,21,1 if x==924 else 0,rust if x==924 else ink)
    txt(60,1012,'¹ Moyenne après redistribution des troisièmes lignes dans chaque paragraphe.',18,0,muted)
    txt(60,1047,'Aucune des quatre comparaisons ne franchit le seuil de 5 %. ZL et IT transcrivent les mêmes pages.',18,1,green)
    text='\n'.join(s+['</svg>',''])
    ElementTree.fromstring(text)
    (OUT/'deux.svg').write_text(text,encoding='utf8')

if __name__=='__main__':draw()

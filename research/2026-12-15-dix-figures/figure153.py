"""Draw the mutually supported and edition-specific whole-word links."""
from data153 import *
from html import escape

def matrix():
    data=read('copies')
    first=read('labels')[:10]
    common=defaultdict(set)
    for r in data:
        if r['mode']=='words':
            for b in r['block'].split():common[int(r['rank']),int(b)].add(r['edition'])
    assert len(common)==7 and sum(len(v)==2 for v in common.values())==6
    assert all(i!=j for i,j in common)
    ink='#122d35'
    muted='#42616a'
    green='#086453'
    red='#aa3d21'
    paper='#fffdf7'
    s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1150 1030" width="1150" height="1030" role="img" aria-labelledby="title desc">',
       '<title id="title">Quel bloc reprend une ligne de la légende ?</title>',
       '<desc id="desc">Les dix légendes sont en rangées et les dix blocs en colonnes. En lecture directe, aucun point de correspondance sur la diagonale. Les légendes quatre, six et sept se retrouvent dans des blocs différents. Une reprise supplémentaire de la septième est propre à la transcription IT.</desc>']
    def box(x,y,w,h,c,r=0):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{r}"/>')
    def txt(x,y,t,size=20,bold=0,c=ink,font='Arial, sans-serif',pos='start'):
        weight='700' if bold else '400'
        s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{c}" font-family="{font}" text-anchor="{pos}">{escape(t)}</text>')
    def dot(x,y,r,c,fill=True):
        a=c if fill else paper
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{c}" fill="{a}" stroke-width="3"/>')
    box(0,0,1150,1030,paper)
    txt(58,55,'MS 408     /     75v  ×  76r     /     ÉTUDE 153',17,1,green)
    txt(55,123,'Dix légendes, dix blocs de texte',50,1,ink,'Georgia, serif')
    txt(57,172,'Une case colorée marque le bloc attendu dans une lecture de gauche à droite.',23)
    txt(57,204,'Un point indique qu’une ligne complète de la légende s’y lit comme un mot entier.',23)
    txt(59,267,'RANG',16,1,muted)
    txt(145,267,'HAUT',16,1,muted)
    txt(280,267,'BAS',16,1,muted)
    txt(439,267,'BLOC DU PREMIER PARAGRAPHE SUR 76r',16,1,muted)
    X,Y=443,327
    for j in range(10):txt(X+64*j+30,Y-16,str(j+1),21,1,muted,pos='middle')
    for i,r in enumerate(first,1):
        y=Y+52*(i-1)
        txt(82,y+32,str(i),22,1,muted,pos='middle')
        for j,k in enumerate(['top_flat','bottom_flat']):txt(145+j*135,y+32,r[k],22,1,ink,'Courier New, monospace')
        for j in range(1,11):
            x=X+(j-1)*64
            box(x,y,60,48,('#f3d6be' if i==j else '#eaf0ec'),4)
            if (i,j) in common:dot(x+30,y+24,10,green,len(common[i,j])==2)
    dot(72,882,9,green)
    txt(93,889,'ZL et IT',20)
    dot(247,882,9,green,False)
    txt(268,889,'IT seule',20)
    box(403,870,30,24,'#f3d6be',4)
    txt(444,889,'Bloc attendu',20)
    txt(1089,891,'0 sur 10 dans l’ordre direct',23,1,red,pos='end')
    txt(58,951,'Les espaces des petites lignes ont été réunis. Les variantes signalées dans la prose sont admises.',19,0,muted)
    txt(58,987,'Sources  ·  Beinecke MS 408, Yale University  ·  Zandbergen–Landini et Takahashi  ·  EVA',17,0,muted)
    s.append('</svg>')
    (OUT/'matrice.svg').write_text('\n'.join(s)+'\n',encoding='utf8')
if __name__=='__main__':matrix()

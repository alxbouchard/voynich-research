"""Draw observed proportions and the full set of same-line paired measurements."""
from sites146 import read,OUT
from xml.sax.saxutils import escape
from xml.etree import ElementTree
from math import log2
from statistics import median
bg='#fdfaf1'
ink='#172e37'
green='#086a60'
red='#a54429'
gray='#53666b'
muted='#d9d6c6'
p=['<svg xmlns="http://www.w3.org/2000/svg" width="1220" height="820" viewBox="0 0 1220 820" role="img" aria-labelledby="name detail">',
   '<title id="name">Les signes et le blanc au-dessus de la ligne</title>',
   '<desc id="detail">Les signes p et f représentent 13,7 pour cent sous le texte et 30,9 après sa fin. Sur une même ligne, le trait horizontal du k et du t est souvent plus haut après la fin du texte au-dessus. Les mesures portent sur 21 pages du dernier cahier du manuscrit Voynich.</desc>',
   f'<rect width="1220" height="820" fill="{bg}"/>',
   '<g font-family="Helvetica,Arial,sans-serif">']
def label(x,y,t,size=18,col=ink,bold=False,anc='start'):
    p.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{col}" text-anchor="{anc}">{escape(t)}</text>')
def line(a,b,c,d,col=muted,w=1,dash=False):
    dots=' stroke-dasharray="5,5"' if dash else ''
    p.append(f'<path d="M{a} {b} L{c} {d}" fill="none" stroke="{col}" stroke-width="{w}"{dots}/>')
def rect(x,y,w,h,colour,tip=''):
    p.append(f'<rect x="{x}" y="{y}" width="{w:.3f}" height="{h:.3f}" fill="{colour}"><title>{escape(tip)}</title></rect>')
def fmt(n):return f'{n:.1f}'.replace('.',',')
label(52,48,'YALE  /  MS 408      ·      CAHIER 20      ·      21 PAGES',16,green,True)
label(52,102,'Là où la ligne du dessus s’arrête',44,ink,True)
label(52,142,'Dans 186 débuts de paragraphe, la place disponible varie selon la longueur de la ligne précédente.',21)
line(52,167,1165,167,ink,2)
label(52,206,'1    Quelle forme voit-on ?',25,ink,True)
label(52,236,'Part des p et f parmi les quatre signes simples p, f, k et t en notation EVA. Premier groupe exclu.',18,gray)
stats={int(r['side']):r for r in read('descriptive') if r['glyph']=='all'}
for j,(s,title,col) in enumerate([(-1,'Sous la ligne',red),(0,'Bande incertaine',gray),(1,'Après sa fin',green)]):
    t=stats[s]
    y=263+48*j
    value=int(t['pf'])/int(t['n'])
    label(52,y+21,title,20,col,True)
    rect(284,y,648,25,'#ece9dd')
    rect(284,y,648*value/.4,25,col)
    label(952,y+21,fmt(100*value)+' %',22,col,True)
    label(1165,y+21,t['pf']+' / '+t['n'],19,ink,False,'end')
for i in [0,10,20,30,40]:
    x=284+i*16.2
    label(x,411,str(i)+' %',15,gray,False,'middle')
line(52,435,1165,435)
label(52,474,'2    À quelle hauteur le scribe relie-t-il les deux montants ?',25,ink,True)
label(52,505,'Chaque barre compare le même signe sur la même ligne. La mesure part de la base des petites lettres.',18,gray)
a=read('crossbar_pairs')
for start,g in [(52,'k'),(632,'t')]:
    rs=sorted([r for r in a if r['glyph']==g and r['measure']=='px'],key=lambda r:float(r['ratio']))
    vals=[float(t['ratio']) for t in rs]
    positive=sum(v>1 for v in vals)
    label(start,549,g+'     '+str(positive)+' sur '+str(len(rs))+' plus hauts',20,ink,True)
    label(start+526,549,'Médiane   +'+fmt((median(vals)-1)*100)+' %',17,green,True,'end')
    step=524/len(rs)
    line(start,650,start+524,650,ink,1.2)
    for i,t in enumerate(rs):
        q=vals[i]-1
        amount=abs(q)*66
        assert amount<=90,amount
        rect(start+i*step+1,650-max(0,66*q),step-2,amount,green if q>0 else red,
             t['loc']+'   '+g+'   '+fmt(100*q)+' %')
label(52,718,'En vert, traverse plus haute après la fin du texte supérieur. En brun, plus basse. Les rapports sont triés.',18,gray)
label(52,745,'Même échelle dans les deux graphiques. Les barres mesurent la variation relative en pixels.',17,gray)
line(52,765,1165,765)
label(52,795,'Étude 146   ·   Zandbergen–Landini   ·   Ryan Allen, Voynich glyph map, CC BY 4.0   ·   Yale, Beinecke Library',16,gray)
p.extend(['</g>','</svg>'])
svg='\n'.join(p)+'\n'
ElementTree.fromstring(svg)
(OUT/'blanc.svg').write_text(svg,encoding='utf8')

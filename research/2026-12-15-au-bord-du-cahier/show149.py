"""Vector diagram of measured displacements. No facsimile pixels."""
from xml.sax.saxutils import escape
from xml.etree import ElementTree
from join149 import read,pts,HERE,OUT
bg='#fffaf0'
ink='#192b38'
teal='#07695c'
gray='#4f6069'
red='#a4371f'
faint='#dcd9cc'
nodes=['<svg xmlns="http://www.w3.org/2000/svg" width="1130" height="742" viewBox="0 0 1130 742" role="img" aria-labelledby="title desc">',
       '<title id="title">Le trait de droite tombe-t-il au bon endroit ?</title>',
       '<desc id="desc">Schéma calculé sur les repères de Yale. Une fois le premier point aligné, la distance au second est de 3,6 pixels au troisième cahier, de 7,6 pixels en employant le quatrième et de 10 pixels au premier. Le rayon retenu est de 6 pixels.</desc>',
       f'<rect width="1130" height="742" fill="{bg}"/>','<g font-family="Helvetica,Arial,sans-serif">']
def label(x,y,t,size=18,col=ink,bold=False,anc='start'):
    nodes.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{col}" text-anchor="{anc}">{escape(t)}</text>')
def circle(x,y,r,col,fill='none',w=2,dash=False):
    dots=' stroke-dasharray="3,4"' if dash else ''
    nodes.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{col}" stroke-width="{w}"{dots}/>')
def line(x,y,u,v,color,w=1,dash=False):
    dots=' stroke-dasharray="6,4"' if dash else ''
    nodes.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{dots}/>')
def trace(row,x,y,scale,s,color,above):
    p=pts(row,s)
    a,b=p[0]
    if len(p)>1:
        i,j=p[1]
        line(x,y,x+scale*(i-a),y+scale*(j-b),color,7)
    if above:
        circle(x,y,6,color,bg,3)
    else:
        circle(x,y,5,color,color,1)
label(44,43,'MS 408     /     LES MARQUES DE CAHIER     ·     YALE, 2014',16,teal,True)
label(44,94,'Où devrait commencer le second trait ?',39,ink,True)
label(44,131,'On déplace tout le numéro pour faire coïncider le point de gauche. Le point de droite reste libre.',21)
line(44,155,1086,155,ink,2)
circles=read(HERE/'points.csv')
pairs=read(OUT/'pairs.csv')
def pick(n,kind):
    return next(r for r in circles if r['version']=='Y' and int(r['quire'])==n and r['kind']==kind)
for j,(a,b,caption,sub) in enumerate([(3,3,'24v et 23v','Cahier 3'),(4,3,'32v et 23v','Leurre du cahier 4'),(1,1,'8v et 7v','Cahier 1')]):
    x=44+j*360
    m=next(r for r in pairs if r['version']=='Y' and int(r['top_n'])==a and int(r['bottom_n'])==b)
    label(x,191,caption,24,ink,True)
    label(x,218,sub,18,gray)
    dx,dy=int(m['error_x']),int(m['error_y'])
    X,Y=x+150,379
    scale=6.55
    xp,yp=X+scale*dx,Y+scale*dy
    circle(X,Y,6*scale,gray,'none',1.75,True)
    line(X,Y,xp,yp,gray,1.7)
    trace(pick(a,'top'),X,Y,scale,'r',teal,True)
    trace(pick(b,'under'),xp,yp,scale,'r',red,False)
    label(x+150,566,('%.1f'%float(m['distance'])).replace('.',',')+' px',29,teal if int(m['main']) else ink,True,'middle')
    if j<2:
        line(x+334,182,x+334,574,faint,1)
line(44,596,1086,596,ink,2)
circle(53,629,6,teal,bg,3)
label(70,635,'Fin du numéro déplacé',18,teal,True)
circle(359,629,5,red,red)
label(375,635,'Début du trait inférieur',18,red,True)
circle(711,628,11,gray,'none',1.5,True)
label(735,635,'Tolérance de 6 pixels',18,gray)
label(44,678,'Chaque vignette agrandit la seconde jonction à la même échelle. Les segments donnent la pente mesurée.',18)
label(44,709,'Un décalage de deux pixels par axe peut faire changer le résultat du 24v ou de son leurre.',18,gray)
nodes.extend(['</g>','</svg>'])
doc='\n'.join(nodes)+'\n'
ElementTree.fromstring(doc)
(OUT/'jonction.svg').write_text(doc,encoding='utf8')

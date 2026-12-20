"""Render the two-page research note from the archived counts and three pixel diagrams."""
import json
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit

BASE = Path(__file__).resolve().parent
RES = BASE / 'results'
W,H=595,842
DARK='#142F35'
MUTED='#475E60'
BG='#FCFAF5'
INK='#122B2E'
RUST='#A23924'
TEAL='#00685F'
BLUE='#0058B3'
PALE='#E9E3D6'
RULE='#C6CEC5'
WHITE='#FFFFFF'
FONT={}
for alias,name,alt in [('bold','OpenSans_Bold','Helvetica-Bold'),
                       ('text','OpenSans_Regular','Helvetica'),
                       ('title','Merriweather_Bold','Times-Bold'),
                       ('serif','Merriweather_Regular','Times-Roman'),
                       ('mono','RobotoMono_Bold','Courier-Bold')]:
    p=Path('/Library/Fonts')/(name+'.ttf')
    if p.is_file():
        pdfmetrics.registerFont(TTFont(alias,str(p)))
        FONT[alias]=alias
    else:
        FONT[alias]=alt

def line(x,y,t,f='text',s=10,color=INK,right=False,maxw=540):
    n=pdfmetrics.stringWidth(t,FONT[f],s)
    if right:
        x-=n
    assert 0<=x and n<=maxw and x+n<=W-.01 and 0<y<H-2,(n,maxw,t)
    c.setFont(FONT[f],s)
    c.setFillColor(HexColor(color))
    c.drawString(x,H-y,t)
    return n

def para(x,y,w,t,s=10.3,dy=15,col=INK,f='text'):
    for st in simpleSplit(t,FONT[f],s,w):
        line(x,y,st,f,s,col,maxw=w+.1)
        y+=dy
    return y

def rect(x,y,w,h,col):
    c.setFillColor(HexColor(col))
    c.rect(x,H-y-h,w,h,fill=1,stroke=0)

def link(x,y,t,url,size=8.4):
    n=line(x,y,t,'bold',size,TEAL)
    rect(x,y+2,n,.45,TEAL)
    c.linkURL(url,(x,H-y-4,x+n,H-y+size+1),relative=0,thickness=0)
    return x+n

def page(num,subtitle):
    rect(0,0,W,H,BG)
    rect(34,26,18,3,TEAL)
    line(34,47,'VOYNICH    /    MS 408     +     ROUND 10','mono',9.3,TEAL)
    line(560,47,subtitle,'mono',8.7,MUTED,True)
    rect(34,59,526,.7,RULE)
    rect(34,789,526,.7,RULE)
    line(34,809,'BEINECKE  MS 408    /    YALE UNIVERSITY    ·    20 DÉC. 2026','mono',8,MUTED)
    line(560,809,str(num).zfill(2)+'   /   02','mono',8.5,TEAL,True)

def png(key,x,top,width):
    h=width*144/224
    c.drawImage(str(BASE/'figures'/(key+'.png')),x,H-top-h,width,h,mask=None)

def row(y,no,name,col,detail):
    rect(34,y+8,526,.5,RULE)
    line(34,y,no,'title',16.5,col)
    line(80,y,name,'bold',10.7,INK,maxw=181)
    line(265,y,detail,'text',9.45,MUTED,maxw=295)

def read(name):
    return json.loads((RES/(name+'.json')).read_text(encoding='utf-8'))

def build():
    v=read('verdict')
    s=read('test_summary')
    m=read('check_gate')['measurements']
    assert v['decision']=='abstain' and v['kept_sheets']==['A2']
    assert v['flow']==dict(retained=62,free=16,wide=11,multiple=10,drawing=10,recipient=10,donors=10)
    assert len(v['kept'])==3 and len(v['prefilter_sheets'])==5
    assert s['resume']['status']==dict(uncertain=43,contact=3,free=16,excluded=20)
    assert s['contact_pairs']['pairs']==42 and s['contact_pairs']['p']==.125
    assert m['positive']==[35,53] and m['challenge_cross_free']==[0,54]
    page(1,'NOTE DE RECHERCHE   /   GÉOMÉTRIE')
    line(34,100,'Y avait-il la place ?','title',31,INK)
    assert para(34,130,522,'Quand une tige coupe une ligne du Voynich, certains grands signes disparaissent du début du premier groupe après le dessin. Le dessin ou la ligne du dessus auraient-ils empêché de les tracer ?',12.3,18,MUTED,'serif')<=187
    rect(34,196,526,85,DARK)
    line(49,219,'RÉSULTAT   /   LA CAUSE RESTE OUVERTE','mono',9.5,'#99D5C9')
    assert para(49,244,495,'Les trois passages retenus se trouvent sur un seul bifeuillet. Pour conclure, il fallait des exemples sur au moins quatre bifeuillets.',12.6,18,WHITE,'bold')<=284
    line(34,313,'Ce qui a motivé le test','title',16)
    assert para(34,335,524,'Sur 263 lignes hors début de paragraphe où deux transcriptions concordent, les formes notées k, t, p ou f ouvrent le deuxième groupe 29 fois et le premier, jamais. Ces formes peuvent apparaître à l’intérieur du premier groupe. Leur sens reste inconnu.',10.3,15,MUTED)<=395
    line(34,410,'82 reprises réservées dans l’herbier','title',16)
    items=[(16,TEAL,'libres'),(43,'#98815A','incertaines'),(3,RUST,'contacts'),(20,'#CFD5CC','exclues')]
    left=34
    for n,color,what in items:
        w=526*n/82
        rect(left,426,w,13,color)
        left+=w
    for i,(n,color,what) in enumerate(items):
        x=[34,151,315,429][i]
        rect(x,453,7,7,color)
        line(x+13,460,str(n)+' '+what,'bold',10.3,DARK)
    assert para(34,485,523,'Pour chaque position mesurable, on pose la partie haute d’un à trois vrais signes du même panneau, à leur taille d’origine. Un seul contact sur les 117 décalages d’un signe suffit à perdre le statut libre. On conserve les cas incertains dans les totaux.',10.25,15,MUTED)<=546
    line(34,556,'Du calcul à la vérification des images','title',16)
    row(586,'62','positions mesurables',DARK,'Sur 29 panneaux de 15 bifeuillets.')
    row(616,'16','passages libres',TEAL,'Toutes les silhouettes passent au premier réglage.')
    row(646,'10','cas à vérifier',TEAL,'Au moins deux silhouettes et une marge élargie.')
    row(676,'3','cas retenus',TEAL,'Sept réserves sur les traits ou les masques.')
    row(706,'1','bifeuillet représenté',RUST,'f2r et f7r appartiennent au même bifeuillet, A2.')
    assert para(34,739,520,'Les trois contacts ne suffisent pas non plus à expliquer la règle. Dans 42 paires comparables, l’excès moyen de contacts par bifeuillet atteint 4,7 points. Le seuil fixé était de 20 points et seuls trois bifeuillets présentent un écart.',9.4,13.4,MUTED)<=784
    c.showPage()
    page(2,'TROIS EXEMPLES   /   LECTURE DES TRACÉS')
    line(34,98,'Quand le masque trompe','title',26,INK)
    assert para(34,123,523,'Ces schémas sont calculés à partir des scans de Yale. Ils montrent uniquement le haut du signe déplacé au bord du groupe, à la position centrale.',10.5,15,MUTED)<=157
    for x,col,t in [(34,'#2E494E','Encre et dessin'),(165,'#C1CBCB','Groupe retiré'),(295,BLUE,'Partie haute ajoutée'),(461,RUST,'Contact')]:
        rect(x,161,7,7,col)
        line(x+12,168,t,'bold',8.5,INK)
    refs=[
        ('f2r.10.w6',1006078,'A   /   f2r, ligne 10','Passage retenu',TEAL,
         'La tige reste à gauche. Les deux silhouettes passent. Le grand trait barré visible en gris fait partie du groupe remplacé. L’essai ne dit rien de la largeur d’un mot entier.','f2r.9.w2'),
        ('f27r.8.w7',1006126,'B   /   f27r, ligne 8','Contact visible',RUST,
         'Les trois silhouettes rencontrent du pigment ou de l’encre au-dessus du groupe. Pour le signe en bleu, même le décalage le plus favorable laisse 177 pixels de chevauchement.','f27r.9.w2'),
        ('f30r.10.w5',1006132,'C   /   f30r, ligne 10','Exemple écarté',RUST,
         'L’espace semble libre sur la photo intacte. Pourtant, la boucle empruntée touche la ligne du dessus à son emplacement d’origine. Une partie de ce trait a été emportée avec elle.','f30r.9.w4')]
    for i,(wid,oid,title,verdict,col,body,donor) in enumerate(refs):
        top=188+i*134
        png(wid,34,top,184)
        line(236,top+10,title,'mono',9.2,MUTED)
        line(236,top+33,verdict,'title',14,col)
        assert para(236,top+52,320,body,9.4,13,INK)<=top+107
        link(236,top+117,'Voir la page de Yale','https://collections.library.yale.edu/iiif/2/'+str(oid)+'/full/full/0/default.jpg',8)
        line(560,top+117,'Signe emprunté  '+donor,'mono',8.1,MUTED,True)
    rect(34,591,526,.6,RULE)
    line(34,616,'Ce que les témoins permettent de dire','title',14.6)
    assert para(34,638,522,'Sur 53 places déjà occupées par un grand signe, une autre silhouette passe dans 35 cas. Sur 54 passages libres barrés artificiellement, aucun ne reste classé libre. Les traits anciens, pâles ou entremêlés, restent plus difficiles à séparer. La relecture par IA est interne.',9.8,14.2,MUTED)<=697
    assert para(34,708,524,'Aucune lecture, intention du scribe ou chronologie du dessin ne découle de ce test.',10.2,14,INK,'bold')<=738
    assert para(34,739,522,'Crédits graphiques · Ryan Allen, Voynich glyph map, ryanallen.com/voynich, CC BY 4.0. Adaptation des masques et couleurs. Transcriptions de René Zandbergen, Gabriel Landini et Takeshi Takahashi.',8.2,11,MUTED)<=765
    repo='https://github.com/alxbouchard/voynich-research/'
    a=link(34,776,'Fiche 23',repo+'issues/23')
    a=link(a+22,776,'Protocole figé',repo+'blob/4d494aa1ab7f399da90e355c6b1fa4af5f05a220/research/2026-12-20-round-10/PROTOCOL.md')
    a=link(a+22,776,'Décisions sur les images',repo+'blob/c6a80a7011436714929c7380b5966ffa394ede4f/research/2026-12-20-round-10/results/visual_review.csv')
    a=link(a+22,776,'Carte des signes','https://ryanallen.com/voynich/glyph-map.html')
    link(a+22,776,'Licence','https://creativecommons.org/licenses/by/4.0/')
    c.showPage()
    c.save()

if __name__=='__main__':
    c=Canvas(str(BASE/'Voynich-Round-10-2026-12-20.pdf'),pagesize=(W,H),invariant=1,pageCompression=1)
    c.setTitle('Voynich | Round 10 | Y avait-il la place ?')
    c.setAuthor('Voynich Research | Analyse interne assistée par IA')
    build()

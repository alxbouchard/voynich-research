"""Optional editorial graphics. Use with ReportLab 4.4 and Georgia / Arial fonts."""
from pathlib import Path
import argparse
import json
from fractions import Fraction
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

P=Path(__file__).resolve().parent
ink='#122F36'
blue='#166760'
bronze='#8B3B21'
light='#E1E3DA'
muted='#455B5B'
gold='#CEAD6E'
linen='#FBF9F1'
white='#FFFFFF'
pale='#B9DCD1'
mist='#E0EDE6'
urlcam='https://medieval.lib.cam.ac.uk/catalogue/University%20Library/MS-ADD-09308'
url2994='https://medieval.lib.cam.ac.uk/catalogue/University%20Library/MS-ADD-02994'
graz='https://gams.uni-graz.at/context:corema'
folger='https://folgerpedia.folger.edu/Recipe_books_at_the_Folger_Shakespeare_Library'
src='https://github.com/alxbouchard/voynich-research/tree/ede45616b12ff41143d2e4c6f02e0cee43d2c3dc/research/2026-12-22-round-15'
v=json.loads((P/'results/verdict.json').read_text())
assert v['strict']==dict(blocks=116,sources=14,localized=108,ties=3,label_A=58,
                         found_A=7,false_N=4)
expect=[100*float(Fraction(v['exact_sensitivity'][k])) for k in ('A_A','copy2_N','copy6_N')]
assert [round(n,3) for n in expect]==[.031,8.523,88.951]


def fontload(folder):
    for name,basename in [('S','Arial'),('B','Arial Bold'),('G','Georgia'),
                          ('I','Georgia Italic'),('D','Georgia Bold')]:
        pdfmetrics.registerFont(TTFont(name,str(folder/(basename+'.ttf'))))


def rect(x,y,w,h,color):
    c.setFillColor(HexColor(color))
    c.rect(x,H-y-h,w,h,fill=1,stroke=0)


def text(x,y,value,font='S',size=11,color=ink,right=False,limit=None,url=None):
    width=pdfmetrics.stringWidth(value,font,size)
    if right:
        x-=width
    if x<0 or x+width>W or (limit and width>limit):
        raise ValueError((round(width,1),limit,x,y,value))
    c.setFillColor(HexColor(color))
    c.setFont(font,size)
    c.drawString(x,H-y,value)
    if url:
        c.linkURL(url,(x,H-y-3,x+width,H-y+size),relative=0,thickness=0)
        rect(x,y+2,width,.45,color)
    return width


def para(x,y,s,width,font='S',size=11,lead=15,color=ink):
    line=''
    for w in s.split():
        if pdfmetrics.stringWidth((line+' '+w).strip(),font,size)>width:
            text(x,y,line,font,size,color,limit=width)
            y+=lead
            line=''
        line=(line+' '+w).strip()
    if line:
        text(x,y,line,font,size,color,limit=width)
    return y


def dots(x,y,n,k,tie,r,dx,dy,main,other,neutral):
    for j in range(n):
        col=main if j<k else neutral if j<k+tie else other
        c.setFillColor(HexColor(col))
        c.circle(x+dx*(j%29),H-y-dy*(j//29),r,stroke=0,fill=1)


def page(n,label):
    rect(0,0,W,H,linen)
    rect(0,0,W,6,blue)
    text(40,36,'VOYNICH    /    CARNET DE RECHERCHE','B',9,blue)
    text(W-40,36,'22 DÉC. 2026      /      ROUND 15','B',9,blue,True)
    rect(40,49,W-80,.65,gold)
    rect(40,H-48,W-80,.55,gold)
    text(40,H-28,'ASTRA   /   '+label,'B',8.4,muted)
    text(W-40,H-28,f'{n}   /   2','B',8.4,muted,True)


def pageone():
    page(1,'TÉMOINS HISTORIQUES')
    c.bookmarkPage('results')
    c.addOutlineEntry('Le résultat', 'results')
    text(40,89,'Où commence la recette ?','G',29)
    text(40,124,'Et à quoi sert-elle ?','I',29,blue)
    stop=para(41,154,'Les titres sont masqués. Pour chaque passage, le programme doit choisir entre deux coupures, puis dire si la nouvelle préparation vise le même but que la précédente.',506,'S',12.1,16,muted)
    assert stop<=187,stop
    rect(40,202,515,231,ink)
    text(57,228,'01     RETROUVER LE DÉBUT','B',10,pale)
    text(537,228,'116 passages','S',10,pale,True)
    text(57,278,'108','G',38,white)
    dots(189,247,116,108,3,4.15,12.15,12.4,'#93DDC5','#637479',gold)
    text(57,307,'108 choix corrects, 3 égalités et 5 erreurs','S',11.4,white)
    rect(57,321,480,.55,'#527273')
    text(57,345,'02     RECONNAÎTRE UNE AUTRE SOLUTION','B',10,pale)
    text(537,345,'58 alternatives','S',10,pale,True)
    text(57,390,'7','G',38,white)
    dots(189,369,58,7,0,4.15,12.15,12.4,'#FFB886','#637479',gold)
    text(57,412,'7 reconnues, 40 classées comme nouveau sujet et 11 comme étape','S',11.2,white)
    text(40,465,'Dans un vrai livre de remèdes','G',19)
    text(40,490,'CAMBRIDGE  /  MS ADD. 9308  /  F. 18R ET 18V','B',9.3,bronze,
         url='https://cudl.lib.cam.ac.uk/view/MS-ADD-09308/50')
    stop=para(40,513,'Deux rubriques décrivent des façons de préparer de l’huile de rose. Une fois les rubriques retirées, la méthode trouve le début de la seconde recette. Elle conclut pourtant à un changement de sujet.',514,'S',11.7,16)
    assert stop<565,stop
    rect(40,575,515,.55,gold)
    text(40,603,'Pourquoi la règle échoue','G',19)
    stop=para(40,627,'Dans 50 cas sur 58, les six premiers mots retenus de chaque recette ne partagent aucun terme assez rare pour la règle. Or deux recettes peuvent viser le même but avec des ingrédients et des formulations différents.',509,'S',11.7,15.5)
    assert stop<=675,stop
    rect(40,691,515,54,mist)
    text(54,713,'Décision du round 15','B',11.4,blue)
    text(54,732,'Arrêt avant toute application au texte du Voynich.','G',13.3,ink)
    text(40,770,'14 recueils retenus. Deux relectures par IA, sans confirmation humaine indépendante.','S',10.2,muted)
    c.showPage()


def pagetwo():
    page(2,'RÈGLES ET LIMITES')
    c.bookmarkPage('test')
    c.addOutlineEntry('Les témoins et les limites','test')
    text(40,89,'Ce que la copie peut imiter','G',26.5)
    stop=para(40,118,'Chaque lot contient huit passages issus de cinq recueils, répartis en 4 + 1 + 1 + 1 + 1. Chaque recueil a le même poids. Il faut identifier le rôle et la coupure dans au moins 80 % des cas ainsi pondérés.',511,'S',11.75,15.6,muted)
    assert stop<=152,stop
    text(40,180,'PROBABILITÉ QUE LE LOT SOIT DÉCLARÉ POSITIF','B',9.5,blue)
    text(555,180,'SEUIL','B',9.5,blue,True)
    for j,(v,label,shown,th,caption) in enumerate(zip(expect,
            ['Vraies alternatives','Copie de deux mots','Copie de six mots'],
            ['0,031 %','8,52 %','88,95 %'],[80,5,5],['min. 80 %','max. 5 %','max. 5 %'])):
        y=207+j*41
        text(40,y,label,'B',10.3,ink)
        rect(196,y-9,208,9,light)
        rect(196,y-9,2.08*v,9,blue if j==0 else bronze)
        rect(196+2.08*th-1,y-13,1.6,17,ink)
        text(481,y,shown,'B',11,blue if j==0 else bronze,True)
        text(555,y,caption,'S',10.2,muted,True)
    stop=para(40,318,'Les barres vont de 0 à 100 %. Le trait indique le seuil fixé avant le test. Pour les imitations, on remplace simplement les premiers mots d’une autre recette par ceux de la précédente. Le sujet d’origine est différent.',511,'S',10.3,14,muted)
    assert stop<362,stop
    rect(40,367,515,.6,gold)
    text(40,397,'Trois collections, une même difficulté','G',18.5)
    for x,title_,right in [(40,'Collection',False),(330,'Recueils',True),(434,'Alternatives',True),(555,'Reconnues',True)]:
        text(x,423,title_,'B',10.3,blue,right)
    for j,r in enumerate([('CoReMA, Graz','6','15','2'),('Cambridge, Add. 9308','1','15','2'),
                           ('Folger Shakespeare Library','7','28','3')]):
        y=447+j*23
        rect(40,y-15,515,.5,light)
        for i,(x,v) in enumerate(zip((40,330,434,555),r)):
            text(x,y,v,'S' if i!=3 else 'B',10.7,ink,i>0)
    rect(40,505,515,.5,gold)
    text(40,533,'La limite de la preuve','G',18.5)
    stop=para(40,558,'Les 5 000 tirages réutilisent les mêmes recueils. Les pourcentages du graphique sont calculés exactement sur ce jeu de données. Au mieux, il fournit deux lots sans livre commun. Aucun ne reproduit deux marques dans un même paragraphe.',513,'S',11.5,15.6)
    assert stop<=610,stop
    stop=para(40,631,'Le protocole teste une règle précise sur des textes lisibles. Il laisse ouvertes la fonction des étoiles, la présence d’un message et la langue éventuelle du Voynich.',511,'S',11.5,15.6)
    assert stop<681,stop
    text(40,704,'SOURCES ET VÉRIFICATION  /  LIENS CLIQUABLES','B',9.2,blue)
    for x,label,link in [(40,'Cambridge 9308',urlcam),(154,'Cambridge 2994',url2994),(269,'CoReMA',graz),
                         (345,'Folger',folger),(408,'Données et calculs',src)]:
        text(x,727,label,'S',10.5,blue,url=link)
    stop=para(40,751,'Les 117 alternatives présumées et leurs comparaisons ont donné 58 ensembles complets après contrôle. Les témoins vont de la fin du Moyen Âge au XVIIIe siècle.',514,'S',10.4,14,muted)
    assert stop<780
    c.showPage()


def english():
    rect(0,0,W,H,ink)
    rect(0,0,W,8,'#93DDC5')
    text(54,55,'VOYNICH RESEARCH     /     ROUND 15','B',15,pale)
    text(W-54,55,'22 DEC 2026','B',15,pale,True)
    text(54,134,'Where does the next recipe begin?','G',45,white,limit=938)
    text(54,191,'Does it serve the same purpose?','I',45,'#A6E5D1',limit=935)
    text(54,243,'Two possible breaks. Headings hidden. Fourteen historical recipe books.','S',21,white)
    rect(54,272,936,1,'#527273')
    text(54,319,'FOUND THE BREAK','B',16,pale)
    text(54,391,'108 / 116','G',43,white)
    dots(370,314,116,108,3,7,21.4,21.4,'#93DDC5','#627B80',gold)
    text(54,435,'108 correct, 3 ties, 5 errors. A simple opening cue alone got 105 right.','S',19.5,white)
    rect(54,469,936,1,'#527273')
    text(54,515,'RECOGNIZED AN ALTERNATIVE','B',15.3,'#FFB886')
    text(54,580,'7 / 58','G',43,white)
    dots(370,539,58,7,0,7,21.4,21.4,'#FFB886','#627B80',gold)
    text(54,625,'For 40 alternatives the rule inferred a new topic. For 11 it inferred a next step.','S',19.5,white)
    rect(54,663,936,1,'#527273')
    text(54,712,'The method failed validation. We stopped before testing the Voynich.','B',21.6,white,limit=940)
    text(54,757,'CoReMA, Cambridge and Folger collections. Two AI readers. No independent human review.','S',17,pale)
    c.showPage()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('font_folder',type=Path)
    p.add_argument('destination',type=Path)
    opts=p.parse_args()
    fontload(opts.font_folder)
    opts.destination.mkdir(parents=True,exist_ok=True)
    W,H=595,842
    c=canvas.Canvas(str(opts.destination/'Voynich-Round-15-FR.pdf'),pagesize=(W,H),invariant=1)
    c.setAuthor('Voynich Research / Astra')
    c.setTitle('Voynich | Round 15 | Le sens des transitions')
    pageone()
    pagetwo()
    c.save()
    W,H=1044,800
    c=canvas.Canvas(str(opts.destination/'en.pdf'),pagesize=(W,H),invariant=1)
    c.setTitle('Voynich | Round 15 | Recipe boundaries')
    c.setAuthor('Voynich Research / Astra')
    english()
    c.save()

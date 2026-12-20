"""Optional figures. ReportLab, Poppler. Uses local fonts or stdlib substitute fonts."""
import calendar,csv,json,os,subprocess,tempfile
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

ROOT=Path(__file__).resolve().parent
R=ROOT/'results'
NAME='Voynich-Round-9-2026-12-20.pdf'
DEC=json.loads((R/'decision.json').read_text())
ROWS={r['family']:r for r in csv.DictReader((R/'totals.csv').open())
      if r['layout']=='full' and r['method']=='choice' and r['version']=='clean'}
POS=DEC['joint']
PAIR=list(csv.DictReader((R/'paired.csv').open()))
assert POS=={'blocks':2,'exchange':4,'formula':66,'planted':80,'pool':3,'source':2}
assert len(PAIR)==80 and sum(v['source_joint']=='1' and v['formula_joint']=='1' for v in PAIR)==2
assert not DEC['manuscript_scored']
FONTS={}
for k,f,alt in [('book','Merriweather_Regular','Times-Roman'),('display','Merriweather_Bold','Times-Bold'),
                ('body','OpenSans_Regular','Helvetica'),('bold','OpenSans_Bold','Helvetica-Bold'),
                ('mono','RobotoMono_Regular','Courier'),('strong','RobotoMono_Bold','Courier-Bold')]:
    path=Path('/Library/Fonts')/(f+'.ttf')
    if path.exists():
        pdfmetrics.registerFont(TTFont(k,str(path)))
        FONTS[k]=k
    else:
        FONTS[k]=alt

INK='#112C33'; BG='#FAF8F1'; PAPER='#FFFEFA'; GREY='#445E60'; RULE='#CBD1C8'
TEAL='#006960'; RUST='#A23921'; SAND='#EEE5D3'; FADE='#DDE8E1'; GOLD='#ECD097'
REPO='https://github.com/alxbouchard/voynich-research/blob/'
REL='/research/2026-12-20-round-9/'
REFS=[('Protocole','f04a3642d1a1065c69d893d47b9a891a1bc5752f','PROTOCOL.md'),
      ('Méthode','917040a6a7fbe969d4c6cec1973661f99dc07d94','FREEZE.md'),
      ('Prédictions','7c2763a69927dd21a9644b047313c42037cd552e','public/manifest.json'),
      ('Résultats','14e36be519e76eb06e8255052baab2ce5743495f','results/decision.json')]

def width(t,f,s):return pdfmetrics.stringWidth(t,FONTS[f],s)
def text(x,y,t,f='body',s=11,col=INK,align='left'):
    w=width(t,f,s)
    xx=x-({'left':0,'right':w,'center':w/2}[align])
    assert xx>=0 and xx+w<W+.1 and s*.62<=y<=H-1,(x,y,t,w)
    C.setFillColor(HexColor(col)); C.setFont(FONTS[f],s)
    C.drawString(xx,H-y,t)
    return w
def para(x,y,t,w,f='body',s=11,dy=16,col=INK):
    for ln in simpleSplit(t,FONTS[f],s,w):
        text(x,y,ln,f,s,col);y+=dy
    return y
def rule(x,y,r,color=RULE,lw=.6):
    C.setLineWidth(lw);C.setStrokeColor(HexColor(color));C.line(x,H-y,r,H-y)
def rect(x,y,w,h,col):
    C.setFillColor(HexColor(col));C.rect(x,H-y-h,w,h,fill=1,stroke=0)
def dot(x,y,r,col):
    C.setFillColor(HexColor(col));C.circle(x,H-y,r,stroke=0,fill=1)
def url(x,y,t,link):
    length=text(x,y,t+'  +','bold',9,TEAL)
    C.linkURL(link,(x,H-y-3,x+length,H-y+10),relative=0)
def form(n):
    rect(0,0,W,H,BG)
    rect(42,30,12,12,RUST)
    text(63,40,'VOYNICH     /     CARNET DE RECHERCHE','strong',9,INK)
    text(W-42,40,'ROUND 09     /     20 DÉC. 2026','mono',8.6,GREY,'right')
    rule(42,56,W-42)
    rule(42,788,W-42)
    text(42,809,'PIÈCES VÉRIFIABLES','strong',8.1,GREY)
    for x,(title,commit,p) in zip([156,244,326,420],REFS):
        url(x,809,title,REPO+commit+REL+p)
    text(W-42,809,f'{n} / 2','strong',9,INK,'right')
def group(x,y,n,col):
    for j in range(80):
        dot(x+(j%20)*10.45,y+(j//20)*10.4,3.65,col if j<n else '#D8DDD5')
def big(x,y,k,t,col):
    text(x,y,t,'bold',11,col)
    text(x,y+48,str(POS[k]),'display',40,col)
    dx=width(str(POS[k]),'display',40)
    text(x+dx+9,y+47,'sur 80','book',16,GREY)
    group(x+4,y+69,POS[k],col)
def measure(x,y,w,t,p,maxlines):
    end=para(x,y,t,w,s=11.2,dy=17,col=p)
    assert end<=y+17*maxlines+.01,(t,end)
def p1():
    form(1)
    text(42,86,'01    /    ÉPREUVE À L’AVEUGLE','strong',9.1,RUST)
    text(42,129,'Une formule suffit à','display',31)
    text(42,169,'tromper le test','display',31)
    measure(42,201,513,'Deux débuts, deux fins. Après avoir caché le milieu des paragraphes, peut-on retrouver les bonnes paires en apprenant quels mots vont ensemble dans le reste du livre ?',INK,3)
    rule(42,255,553)
    text(42,280,'Livres qui franchissent le seuil dans les deux graphies','bold',13)
    big(43,311,'source','Paragraphes authentiques',TEAL)
    big(317,311,'formula','Imitations à formules',RUST)
    text(43,440,'Chaque point représente un titre. Les deux groupes reprennent les mêmes 80 ouvrages.','body',9.75,GREY)
    rule(42,458,553)
    text(42,487,'Pourquoi le leurre réussit','display',16.2)
    measure(42,514,511,'Dans environ la moitié des paragraphes artificiels, un mot du début appelle toujours le même mot de la fin. Le programme peut apprendre ces huit associations arbitraires sans connaître la langue.',INK,3)
    text(42,591,'Changer le seuil suffirait-il ?','display',16.2)
    measure(42,618,510,'Assouplir le seuil garderait au moins 66 imitations, pour un maximum de 4. Le durcir laisserait au mieux 2 originaux, pour un minimum de 64. Les deux livres qui passent avec leur texte d’origine passent aussi avec les formules.',INK,3)
    rect(42,680,511,85,INK)
    text(58,704,'DÉCISION   /   ARRÊT AVANT LE MANUSCRIT','strong',9.6,GOLD)
    end=para(58,728,'Ce test repère une règle arbitraire. Il ne permet pas de savoir si les répétitions du Voynich avaient un sens pour les scribes.',475,'body',11,16,PAPER)
    assert end<764
    C.showPage()
def p2():
    form(2)
    text(42,86,'02    /    CONTRÔLES ET LIMITES','strong',9.1,RUST)
    text(42,128,'Ce que mesure le score','display',25.5)
    measure(42,159,514,'Chaque livre fournit 42 choix. Une réponse juste vaut un point, une abstention un demi-point. Les douze groupes de pages ont le même poids. Dans la seconde version, une occurrence sur dix en moyenne change de graphie.',INK,3)
    rect(42,215,511,30,INK)
    text(52,235,'Condition','bold',9.6,PAPER)
    for x,t in [(335,'Score moyen'),(435,'Seuil atteint'),(542,'Objectif brut')]:
        text(x,235,t,'bold',9.2,PAPER,'right')
    groups=[('source','Paragraphes authentiques','64 ou plus'),
            ('exchange','Fins réattribuées au hasard','4 ou moins'),
            ('blocks','Blocs recopiés localement','4 ou moins'),
            ('pool','Mots du paragraphe mélangés','4 ou moins'),
            ('formula','Formules artificielles','4 ou moins'),
            ('planted','Règle systématique imposée','76 ou plus')]
    for j,(k,name,goal) in enumerate(groups):
        y=265+j*29
        if k in ('source','formula'):
            rect(42,y-19,511,28,FADE if k=='source' else '#F4E4DB')
        col=TEAL if k=='source' else RUST if k=='formula' else INK
        text(52,y,name,'bold' if k in ('source','formula') else 'body',9.7,col)
        text(335,y,(f"{100*float(ROWS[k]['score']):.1f} %").replace('.',','),'mono',9.8,col,'right')
        text(435,y,str(POS[k])+' / 80','strong',10,col,'right')
        text(542,y,goal,'body',9.8,col,'right')
        rule(42,y+9,553)
    end=para(42,440,'Le score moyen concerne la graphie de base. Le seuil doit être franchi dans les deux graphies. Avec les bornes d’incertitude prévues, il fallait au moins 71 vrais livres et aucune fausse alerte par type de leurre.',514,'body',9.8,14,GREY)
    assert end<=485
    text(42,508,'Sur les 3 360 choix des vrais livres','display',15.3)
    vals=[int(ROWS['source'][n]) for n in ('correct','wrong','ties')]
    cols=[TEAL,RUST,'#667470']
    left=42
    for v,color in zip(vals,cols):
        w=511*v/sum(vals)
        rect(left,527,w-.8,9,color);left+=w
    for x,n,t,color in zip([42,221,392],vals,['justes','erreurs','abstentions'],cols):
        text(x,559,format(n,',').replace(',',' ')+' '+t,'bold',10.55,color)
    end=para(42,585,'Dans la graphie de base, les vrais paragraphes obtiennent 52,1 %. Le simple repérage des mots répétés atteint 52,6 %. Avec les deux graphies, la nouvelle méthode gagne sur 39 livres et perd sur 41.',512,'body',10.8,15.6)
    assert end<635
    rule(42,645,553)
    text(42,670,'La limite de l’expérience','display',15.3)
    end=para(42,694,'Inverser les mots du milieu dans 14 000 paragraphes laisse intact tout ce que le programme reçoit. Il peut reconnaître un raccord entre deux extrémités sans rien apprendre sur ce qui se passe entre les deux.',513,'body',10.7,15.5)
    assert end<749
    text(42,767,'80 ouvrages anglais  /  65 de cuisine et 15 de santé ou de botanique  /  vérification interne','body',9.65,GREY)
    C.showPage()

def en():
    rect(0,0,W,H,BG)
    rect(56,48,14,14,RUST)
    text(82,61,'VOYNICH   /   ROUND 9','strong',14,INK)
    text(W-56,61,'BLIND CONTROL STUDY     ·     DEC 20, 2026','mono',12,GREY,'right')
    rule(56,85,W-56)
    text(56,148,'The imitation fooled the test.','display',41.5)
    text(56,195,'Could we match paragraph openings to their endings with the middle hidden?','body',20.2)
    text(56,254,'Books meeting the cutoff in both spelling conditions','bold',17,GREY)
    for y,label,key,col in [(311,'Real paragraphs','source',TEAL),(406,'Artificial formulas','formula',RUST)]:
        text(56,y,label,'bold',21.3,col)
        text(W-55,y,f"{POS[key]} / 80",'strong',24,col,'right')
        for j in range(80):
            rect(56+j*(W-112)/80,y+18,(W-112)/80-2.1,19,col if j<POS[key] else '#D8DDD5')
    rule(56,478,W-56)
    text(56,521,'The test picked up arbitrary word pairings. We stopped before scoring','body',20)
    text(56,550,'the Voynich manuscript. Whether its repetitions carry meaning remains open.','body',20)
    text(56,595,'80 source books     /     42 pairs per book     /     github.com/alxbouchard/voynich-research','mono',13,GREY)
    C.showPage()

def main():
    global W,H,C
    os.environ["SOURCE_DATE_EPOCH"]=str(calendar.timegm((2026,12,20,10,26,0)))
    W,H=595,842
    C=Canvas(str(ROOT/NAME),pagesize=(W,H),invariant=1)
    C.setTitle('Voynich • Round 9 • Une formule suffit à tromper le test')
    C.setAuthor('Voynich Research')
    C.setSubject('80 livres témoins et quatre procédés concurrents. Aucun score sur le manuscrit.')
    C.setCreator('Voynich Research · report_fr.py')
    p1();p2();C.save()
    with tempfile.TemporaryDirectory() as td:
        W,H=1100,630
        p=Path(td)/'en.pdf'
        C=Canvas(str(p),pagesize=(W,H),invariant=1)
        C.setTitle('Voynich • Round 9 • Control results')
        C.setAuthor('Voynich Research')
        en();C.save()
        subprocess.run(['pdftoppm','-png','-r','120','-singlefile',str(p),str(ROOT/'controls-en')],check=True)

if __name__=='__main__':
    main()

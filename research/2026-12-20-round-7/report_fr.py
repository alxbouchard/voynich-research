"""Typeset the French report with the original source photograph and vector data."""
from pathlib import Path
import sys,os,math,csv,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ledger import BASE,COMMIT,EXT,PAPER,CROP,FOLIO,js
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from hashlib import sha256
from statistics import median
W=612
H=816
P='Voynich-Round-7-2026-12-20'
photo=Path('data/1006262.jpg')
assert sha256(photo.read_bytes()).hexdigest()=='eb97d7b784be55eaa92781031d3ccefc3e37f9eda41314a9ed996e711a041a58'
def rows(f):
    with (Path('results')/f).open(encoding='utf8',newline='') as x:return list(csv.DictReader(x))
refs={r['key']:r for r in js(Path('results/D/index.json'))}
archive=BASE+'blob/'+COMMIT+'/'
refs.update({k:{'code':c,'url':u}for k,c,u in [
 ('Y','Yale, f. 107r',FOLIO),('Y4','Détail de la ligne',CROP),
 ('G','Gaskell et Bowern, 2022',PAPER),('T','Table des 42 mesures',EXT+'results/metrics_paperv1.csv'),
 ('R','Réglages v4',archive+'research/2026-12-19-fabrication/REGLAGES4.json'),
 ('D','Catalogue du dépôt',archive+'sources/research.json'),
 ('L','Étude 104, rectification',archive+'research/2026-12-14-codes-et-passages/PARATEXTE.md'),
 ('M','Mesures archivées',archive+'research/2026-12-15-blanc-au-dessus/resultats/crossbar_pairs.csv'),
 ('Z','Transcription ZL',archive+'voynich_20261028/data/ZL3b-n.txt'),
 ('F','Transcription IT',archive+'voynich_20261028/data/IT2a-n.txt')
]})
A=js(Path('results/A/decisions.json'))
B=js(Path('results/B/decisions.json'))
C=js(Path('results/C/audit.json'))
bo=rows('B/effects.csv')
by=rows('C/by_sheet.csv')
assert not A['A1']['eligible_for_transfer'] and not A['A2']['eligible_for_transfer']
assert B['E']['all_pass']and not B['I']['all_pass']and B['I']['supported']==46
assert C['rank_rechecked']==536 and C['physical']['by_glyph']=={'k':[61,72],'t':[27,38]}
def fonts():
    choices=[('/System/Library/Fonts/Supplemental',['Georgia','Georgia Italic','Georgia Bold','Arial','Arial Bold','Courier New']),
    ('/usr/share/fonts/truetype/liberation2',['LiberationSerif-Regular','LiberationSerif-Italic','LiberationSerif-Bold','LiberationSans-Regular','LiberationSans-Bold','LiberationMono-Regular'])]
    for path,f in choices:
        if all((Path(path)/(name+'.ttf')).exists()for name in f):
            for code,name in zip('SIBANO',f):fm.registerFont(TTFont(code,str(Path(path)/(name+'.ttf'))))
            return
    raise ValueError('Select local TrueType fonts.')
fonts()
out=Canvas(P+'.pdf',pagesize=(W,H),pageCompression=1,invariant=1)
out.setTitle('Voynich | Ce que la ligne révèle')
out.setAuthor('Astra • Voynich Research | Alex Bouchard')
out.setSubject('Round 7 • Confrontation de cinq hypothèses et vérification des contrôles')
paper='#FAF8F0';ink='#142F32';green='#087061';clay='#A53D26';gold='#D19A51';fog='#526460';line='#CBD2C9';pale='#E4ECE5';lite='#E4CC99';cream='#FFFEF6';dark='#102A2E'
X=44;R=568;TW=R-X
width=lambda t,f,s:fm.stringWidth(t,f,s)
def box(x,y,w,h,col):
    out.setFillColor(HexColor(col));out.rect(x,H-y-h,w,h,stroke=0,fill=1)
def rule(x,y,x2,y2,col=line,lw=.65):
    out.setStrokeColor(HexColor(col));out.setLineWidth(lw);out.line(x,H-y,x2,H-y2)
def dot(x,y,r,col):
    out.setFillColor(HexColor(col));out.circle(x,H-y,r,stroke=0,fill=1)
def tx(x,y,t,f='A',s=11,col=ink,align='L',bound=None):
    t=str(t)
    if not t:return
    w=width(t,f,s)
    start=x-(w if align=='R' else w/2 if align=='C' else 0)
    assert start>=-.1 and start+w<W+.2 and y<=H+1,(pg,t,x,w)
    if bound is not None:assert w<=bound+.08,(pg,t,w,bound)
    assert all(ord(z) in fm.getFont(f).face.charWidths for z in t),[z for z in t if ord(z)not in fm.getFont(f).face.charWidths]
    out.setFillColor(HexColor(col));out.setFont(f,s);out.drawString(start,H-y,t)
def para(x,y,t,w=TW,f='A',s=11.4,dy=16,col=ink,limit=None):
    ll=simpleSplit(t,f,s,w)
    for i,j in enumerate(ll):tx(x,y+dy*i,j,f,s,col,bound=w)
    end=y+dy*(len(ll)-1)
    if limit and end>limit+.01:raise ValueError((pg,'over',end,limit,t[:40]))
    return end
def caps(x,y,t,col=green,s=8.5):tx(x,y,t.upper(),'N',s,col)
def source(x,y,keys,col=green,size=9.0):
    x0=x
    for k in keys.split():
        r=refs[k];t=r['code']
        w=width(t,'N',size)
        assert x+w<=R+1,(pg,k,x,w)
        tx(x,y,t,'N',size,col)
        rule(x,y+2.2,x+w,y+2.2,col,.38)
        out.linkURL(r['url'],(x-1,H-y-4,x+w+1,H-y+size+1),relative=0,thickness=0)
        x+=w+14
    return x-x0
def base(n,title,label='',sub=''):
    global pg
    pg=n
    out.bookmarkPage('p'+str(n));out.addOutlineEntry(title,'p'+str(n),0)
    box(0,0,W,H,paper if n!=1 else dark)
    if n!=1:
        caps(X,35,'VOYNICH    /    ROUND 7',green,9)
        tx(R,35,label.upper(),'N',8.8,fog,'R')
        rule(X,49,R,49,ink,1)
        tx(X,88,title,'S',27,ink,bound=TW)
        if sub:para(X,114,sub,TW,'A',12.4,17,fog,150)
def end(keys=None):
    if keys:source(X,748,keys)
    if pg>1:
        rule(X,764,R,764)
        tx(X,785,'BEINECKE MS 408     /     20 DÉCEMBRE 2026','N',8.0,fog)
        tx(R,785,f'{pg:02}    /    08','N',8.5,green,'R')
    out.showPage()
def tip(y,title,detail,h=84,fill=pale):
    box(X,y,TW,h,fill);box(X,y,3.5,h,green)
    tx(X+14,y+22,title,'N',11.6,green,bound=TW-26)
    para(X+14,y+42,detail,TW-30,'A',10.9,15,ink,y+h-9)
def photo_box(x,y,w,h,sx,sy,sw):
    # A viewport into the original Yale JPEG. No source raster edited.
    k=w/sw
    out.saveState()
    clip=out.beginPath();clip.rect(x,H-y-h,w,h)
    out.clipPath(clip,stroke=0,fill=0)
    out.drawImage(str(photo),x-sx*k,H-y-(3787-sy)*k,width=2641*k,height=3787*k,mask=None)
    out.restoreState()
    out.linkURL(FOLIO,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def fr(z,n=1):return ('%.*f'%(n,float(z))).replace('.',',').replace('-','−')
def p100(z):return fr(100*float(z))
def pct(z):return p100(z)+' %'
def pair(x,y,w,amount,label,expl):
    tx(x,y,amount,'S',25,green,bound=w)
    tx(x,y+21,label,'N',10.5,ink,bound=w)
    para(x,y+39,expl,w,'A',10.2,14,fog,y+84)

base(1,'Ce que la ligne révèle')
caps(X,44,'VOYNICH    /    DOSSIER DE RECHERCHE',lite,9.5)
tx(R,44,'ROUND 7','N',10,lite,'R')
rule(X,59,R,59,'#567470')
tx(X,129,'Ce que la ligne','S',47,cream)
tx(X,184,'révèle','I',50,lite)
para(X,223,'Quand un paragraphe continue, certains signes de fin de ligne deviennent plus fréquents. Jusqu’où cet indice nous mène-t-il ?',492,'A',14.5,20,'#E1EAE6',271)
photo_box(0,279,W,220,118,91,2374)
tx(X,517,'Beinecke Rare Book and Manuscript Library, Yale University   •   MS 408, f. 107r','N',8.6,lite,bound=390)
tx(R,517,'Photographie originale','A',8.5,lite,'R')
caps(X,565,'VERDICT',lite,9.1)
tx(X,599,'Aucun mot traduit avec certitude.','S',24.5,cream)
para(X,628,'La forme des signes varie avec l’espace libre. Un procédé d’imitation échoue à reproduire un contraste de fin de ligne. Une langue naturelle, une langue construite et une imitation sans message restent possibles.',500,'A',13.1,19,'#E1EAE6',698)
rule(X,730,R,730,'#567470')
tx(X,754,'51 phases    /    161 études    /    5 compléments    /    46 comptes rendus GitHub','N',9.8,cream,bound=TW)
tx(X,782,'ASTRA     •     ALEX BOUCHARD','N',8.3,lite)
tx(R,782,'20 DÉCEMBRE 2026','N',8.3,lite,'R')
end()

base(2,'Une page, trois observations','Les faits','Le feuillet 107 recto réunit trois indices. Ils portent en partie sur les mêmes lignes. On ne peut donc pas les additionner comme trois preuves indépendantes.')
photo_box(X,156,TW,86,160,91,2240)
for i,(sx,tag) in enumerate([(941,'1'),(1997,'2'),(2146,'3')]):
    x=X+(sx-160)*TW/2240
    y=256
    dot(x,y,7.3,dark)
    tx(x,y+3,tag,'N',8.6,cream,'C')
    rule(x,y-7,x,156+((426 if i==0 else 387 if i==1 else 380)-91)*TW/2240,dark,.8)
tx(X,291,'LIGNE 4    /    Les trois repères indiquent les signes transcrits k.','N',9,fog)
tx(X,328,'01','O',12,clay);tx(X+32,328,'Un geste lié à la place libre','S',17.5)
para(X+32,351,'Sous la ligne du dessus, la traverse du premier k se trouve à 33,3 pixels de sa base. Dans l’espace dégagé, la médiane des deux autres atteint 45,9 pixels. Sur 21 pages du cahier, la traverse est plus haute du côté dégagé dans 61 comparaisons sur 72 pour k et 27 sur 38 pour t.',TW-32,'A',11.2,15.8,ink,411)
rule(X,417,R,417)
tx(X,442,'02','O',12,clay);tx(X+32,442,'Une régularité entre voisins','S',17.5)
para(X+32,465,'Sur cette page, dans la transcription ZL, la suite kaiin est précédée de o ou qo dans 6 cas sur 6 après un mot finissant en n, contre 2 sur 4 après l. Dans IT, le second dénominateur passe à 5. Il s’agit de groupes de signes, sans sens attribué.',TW-32,'A',11.2,15.8,ink,518)
rule(X,525,R,525)
tx(X,551,'03','O',12,clay);tx(X+32,551,'Une différence en fin de ligne','S',17.5)
para(X+32,574,'Les deux transcriptions donnent ici le même décompte. La ligne se termine par m ou g 10 fois sur 34 quand le paragraphe continue, et une fois sur 14 quand il se termine. La page suivante étend le contrôle au groupe B.',TW-32,'A',11.2,15.8,ink,624)
tip(642,'Pourquoi cet exemple ?', 'Cette ligne avait déjà été publiée dans l’étude 146. Elle illustre les mesures. Le nom des signes suit la transcription EVA et n’indique aucune prononciation.',76)
end('Y Y4 S146 M Z F 7862998252')

base(3,'Ce que l’imitation manque','Le test décisif','Le groupe B de Currier rassemble des pages au profil d’écriture proche. On compare les deux types de fins au sein d’une même zone de page, appelée panneau.')
caps(X,164,'FINS EN M OU G    /    Groupe B, transcription ZL')
for y,label,v in [(202,'Le paragraphe continue',.2463745337),(238,'Le paragraphe se termine',.08372732981)]:
    tx(X,y,label,'N',10.5)
    box(211,y-12,275,14,'#DFE4DB')
    box(211,y-12,275*v/.3,14,green)
    tx(R,y,pct(v),'N',13,green,'R')
para(X,268,'Taux ajustés sur 67 panneaux comparables parmi 78. Avant appariement, on compte 312 cas sur 1 438 et 33 sur 399. L’ajustement donne davantage de poids aux panneaux bien représentés dans les deux groupes.',TW,'A',10.6,14,fog,304)
rule(X,315,R,315)
caps(X,339,'Écart entre les deux taux    /    points de pourcentage')
ll=151;rr=537
def pos(v):return ll+(float(v)*100+7)*(rr-ll)/26
for p0 in (-5,0,5,10,15):
    x=pos(p0/100)
    rule(x,360,x,478,'#8BA29B' if not p0 else line,.9 if not p0 else .5)
    tx(x,494,str(p0).replace('-','−'),'A',9,fog,'C')
for y,t in [(377,'ZL'),(409,'IT'),(453,'100 imitations')]:tx(X,y+3,t,'N',10)
for y,z in [(377,B['E']['ZL']),(409,B['E']['IT'])]:
    rule(pos(0),y,pos(z),y,green,2)
    dot(pos(z),y,4.7,green)
    tx(pos(z)+10,y+4,'+'+p100(z),'N',11,green)
sim=[(int(u['seed']),float(u['gap']))for u in bo if u['source']=='v4'and u['contrast']=='E']
for i,(seed,x) in enumerate(sim):dot(pos(x),453+((i*17)%11-5)*2.9,1.8,clay if seed!=42 else ink)
mx=max(z for _,z in sim)
tx(pos(mx)+9,457,'maximum +'+p100(mx),'N',10.5,clay)
tx(X,519,'Un point par livre simulé. La hauteur sépare les points. Le livre de référence est en foncé.','A',9.4,fog)
para(X,552,'Dans les deux transcriptions, 17 bifeuillets sur 19 vont dans ce sens. Les deux exceptions sont D2 et H1. Sans le cahier T, l’écart reste positif, mais tombe à +9,5 et +10,5 points. La fiche 21 ne trouve pas de contraste net dans le groupe A.',TW,'A',11.3,15.8,ink,619)
tip(635,'Ce que l’on écarte','Le modèle v4 imite le texte par copie et variation locales. Ses 100 essais manquent cet écart. D’autres procédés sans message restent possibles.',82)
end('7869559909 7869617096 7869645306 S79 R')

base(4,'Un indice que je garde','La limite des comparaisons','Le début d’un groupe dépend-il de la fin du voisin précédent, même à forme comparable et quand on retire le dernier mot de chaque ligne ?')
caps(X,164,'Exemple réel    /    f. 107r, ZL')
box(X,182,TW,100,'#E5E9DD')
for y,t,no,ba,pre in [(215,'après n','ligne 40','aiin','o'),(255,'après l','ligne 26','olcheol','')]:
    tx(X+15,y,no,'N',10,fog)
    tx(235,y,ba,'O',16,ink,'R')
    tx(271,y,pre,'O',16,clay,'R')
    tx(271,y,'kaiin','O',16,green)
    tx(R-17,y,t,'S',13,ink,'R')
para(X,304,'Pour les comparaisons, on garde un même panneau et une même suite commençant par k, t ou l après retrait éventuel de o ou qo. Cette opération définit un groupe de comparaison. Elle ne donne aucune valeur grammaticale à ces signes.',TW,'A',11,15,ink,345)
rule(X,362,R,362)
caps(X,385,'Part des groupes portant o ou qo    /    après n moins après l')
pair(X,425,157,'+39,3 pts','Transcription ZL','243 cas après n et 221 après l. Comparaisons au sein de 135 groupes.')
pair(X+183,425,153,'+34,6 pts','Transcription IT','240 cas après n et 208 après l. Comparaisons au sein de 131 groupes.')
pair(X+363,425,161,'13 sur 13','Bifeuillets comparables','L’écart garde le même sens sur chacun d’eux dans les deux éditions.')
rule(X,520,R,520)
tx(X,552,'Pourquoi je suspends le verdict sur v4','S',17.4)
para(X,576,'Seules 46 imitations sur 100 ont au moins 100 cas dans chaque groupe et cinq bifeuillets représentés. Leur maximum est de +13,9 points. Les 54 autres ont trop peu de cas. Sur les bifeuillets pairs, la comparaison réelle manque aussi de cas après l, avec 87 en ZL et 78 en IT.',TW,'A',11.2,15.6,ink,633)
tip(648,'Deux degrés de confiance','L’association est nette sur les pages observées. Le contrôle prévu ne permet pas de compter ce résultat comme un deuxième échec confirmé du procédé v4.',75)
end('7857380139 7869617096 P9 S155 Z F')

base(5,'Le piège des bonnes moyennes','Contrôles sur textes connus','Pour chaque essai, j’ai retiré de l’apprentissage toute la langue ou tout le groupe d’auteurs examiné, ainsi que les versions identifiées d’une même œuvre.')
caps(X,162,'Premier contraste    /    pseudo-texte ou texte porteur de sens')
tx(X,196,'75,2 %','S',27,green)
para(X+122,183,'La moyenne des deux taux de réussite dépasse le seuil de 75 %. Mais la règle exige aussi de reconnaître au moins 70 % de chaque classe.',TW-122,'A',11,15.4,ink,219)
def chart(r,c,y,caption):
    tx(X,y,caption,'N',10.4)
    box(253,y-12,221,13,'#E0E4DC')
    box(253,y-12,221*r/c,13,green if r/c>=.7 else clay)
    tx(R,y,f'{r} / {c}','N',12,ink,'R')
chart(63,72,250,'Textes porteurs de sens reconnus')
chart(22,35,280,'Pseudo-textes reconnus')
rule(253+221*.7,229,253+221*.7,286,ink,1)
tx(253+221*.7,298,'seuil 70 %','A',8.5,fog,'C')
para(X,326,'Treize des 35 imitations sont prises pour des textes porteurs de sens. Aucune des 199 permutations d’étiquettes n’atteint la moyenne réelle. Le signal est utilisable pour décrire cet ensemble, mais sa fiabilité est insuffisante pour décider du cas Voynich.',TW,'A',11.1,15.4,ink,371)
rule(X,390,R,390)
caps(X,413,'Taux équilibré    /    une voix égale pour chaque classe')
for x,t in [(X,'Comparaison'),(321,'Table publiée'),(433,'Cas communs'),(R,'160 mots')]:
    tx(x,444,t,'N',10.5,fog,'L' if x==X else 'R')
for y,task,name in [(473,'A1','Pseudo-texte ou texte porteur de sens'),(503,'A2','Langue naturelle ou construite')]:
    rule(X,y-19,R,y-19)
    tx(X,y,name,'A',11)
    for x,v in zip((321,433,R),('published','subset','raw160')):
        tx(x,y,pct(A[task][v]['balanced']),'N',11.6,ink,'R')
para(X,534,'Sur les mêmes 99 documents, le premier score passe de 73,0 % à 63,4 % avec des extraits de 160 mots et des mesures plus simples. La longueur et les mesures changent ensemble. La baisse ne peut être attribuée à la longueur seule.',TW,'A',11,15,ink,586)
tip(606,'Un contre-exemple parlant','Pour la seconde question, ma règle appliquée aux 42 mesures publiées classe la Vulgate en langue naturelle et sa version dite abrégée en langue construite. Le classement de Pline reste stable. Ces versions du corpus n’attestent aucun usage médiéval particulier.',103)
end('G T 7834264055 7829374277')

base(6,'Cinq hypothèses, trois questions','Le bilan comparé','La question du sens, la technique des scribes et l’usage social du livre peuvent recevoir des réponses différentes. Les cinq scénarios se recouvrent.')
def entry(y,h,n,name,status,desc,src):
    rule(X,y,R,y)
    tx(X,y+24,n,'O',11,clay)
    tx(X+30,y+24,name,'S',15.7,ink,bound=342)
    tx(R,y+23,status.upper(),'N',8.5,green,'R',158)
    para(X+30,y+46,desc,TW-30,'A',10.9,14.8,ink,y+h-32)
    source(X+30,y+h-13,src,green,8.3)
entry(154,115,'01','Langue naturelle, écriture inconnue','Ouverte','Le résultat obtenu pour une langue particulière dépend des conventions de transcription et des témoins. Sur 30 imitations, le classement examiné dans S125 place lui aussi l’hébreu en tête.','S125 S127 P38 P48')
entry(269,124,'02','Notation de métier abrégée','Version rigide affaiblie','Une formule de qualités revient dans 46 notices latines sur 87. Dans IT, même un choix favorable plafonne à 20 sur 95, pour 48 attendues au minimum. Un manuel plus libre reste possible.','S22 S129 S141 S65 P39')
entry(393,110,'03','Langue construite','Ouverte','Ma règle reconnaît 7 textes en langues construites sur 15 avec les mesures publiées. La régularité des signes pourrait venir de conventions propres à plusieurs scénarios.','G S125 P19 P24')
entry(503,121,'04','Imitation sans message','Procédé v4 insuffisant','Trois imitations sur vingt passent ensemble douze critères. Un texte au contenu connu manque un des douze critères. La capacité d’imiter une partie du livre ne fournit pas une preuve que tout le livre est dépourvu de sens.','7829374277 S79 S95 S133 S139')
entry(624,119,'05','Livre de prestige ou récit oral','Intention inconnue','Un livre peut servir à impressionner même si son texte a un sens. La lettre de Baresch de 1639 éclaire une recherche tardive d’interprète. Il manque une pièce liée à la commande ou à l’usage initial.','Prague-Rome 7857648132 S148')
end()

base(7,'Pourquoi les dessins résistent','Trois prédictions','Une association entre un mot et une plante peut venir de sa position, du sujet de la page ou de la fréquence du mot. Une lecture convaincante doit aussi marcher ailleurs.')
tx(X,172,'01','O',12,clay);tx(X+32,172,'Un nom permettrait de retrouver la bonne notice','S',16.2)
para(X+32,198,'Dans un texte latin connu, 17 noms réservés sur 20 désignent à eux seuls la bonne notice. Dans le Voynich, aucune des dix étiquettes comparables ne désigne seule la page attendue. Ce résultat affaiblit la reprise littérale du nom. Il reste compatible avec un autre système de renvoi.',TW-32,'A',11.2,15.3,ink,257)
source(X+32,273,'S31 S90 P25 P26')
rule(X,291,R,291)
tx(X,321,'02','O',12,clay);tx(X+32,321,'Une couleur aurait un marqueur fréquent','S',16.2)
para(X+32,346,'Sur 119 pages de plantes, le test ne trouve aucun mot étroitement lié au rouge ou au bleu. Il aurait retrouvé dans 96 à 100 % des simulations un signal fort, présent sur 60 % des pages portant cette couleur et 10 % des autres. Un lien plus faible reste possible.',TW-32,'A',11.2,15.3,ink,409)
source(X+32,422,'S69 S32 S112')
rule(X,440,R,440)
tx(X,470,'03','O',12,clay);tx(X+32,470,'Deux Taureaux porteraient le même nom','S',16.2)
para(X+32,495,'La forme transcrite okeodaly apparaît une fois dans chacun des deux diagrammes du Taureau et nulle part ailleurs dans les décomptes ZL et IT de la fiche 13. Elle appartient au texte des anneaux extérieurs. Rien, dans sa position, ne garantit qu’elle nomme le Taureau.',TW-32,'A',11.2,15.3,ink,562)
source(X+32,573,'7828501984 P31 S105 S159')
tip(606,'Ce qui me ferait reprendre la recherche','Une règle tirée d’une source indépendante devrait prédire à l’avance plusieurs correspondances sur d’autres feuillets. Une figure seule laisse trop de choix entre le nom, une action, une propriété, une date ou une instruction.',100)
end('S49 S54 S70 S71 S85')

base(8,'La décision d’arrêt','Méthode et provenance','Je conserve les deux régularités du groupe B. Je suspends la recherche d’une traduction tant qu’une donnée nouvelle ne permet pas de départager les lectures.')
def segment(y,head,txt,below):
    tx(X,y,head,'S',15.9)
    para(X,y+21,txt,TW,'A',10.95,15.15,ink,below)
segment(165,'Une observation qui changerait la décision','Un témoin indépendant, par exemple un glossaire rattaché au livre ou un second exemplaire annoté, permettrait de fixer une règle puis de prévoir plusieurs lectures avant d’ouvrir les passages de contrôle. Des résultats comparables avec de faux rapprochements feraient abandonner cette règle.',246)
rule(X,258,R,258)
segment(284,'Ce que couvre ce bilan','Le catalogue contient 51 phases, 161 études et cinq compléments, soit 215 rapports distincts car les études 158 à 160 partagent le même fichier. J’ai contrôlé les empreintes et relié 46 comptes rendus à dix fiches GitHub. Les anciennes expériences sont synthétisées à partir des archives. Seuls les calculs précisés dans le dossier technique ont été repris.',374)
rule(X,384,R,384)
segment(410,'Ce qui a été vérifié','Les deux transcriptions ZL et IT portent sur les mêmes pages. Un bifeuillet réunit deux feuillets solidaires. Les 100 imitations reprennent la même méthode et le format des lignes ZL. Un second calcul retrouve les contrastes et les 536 décisions sur des textes connus, essais répétés compris. Les contrôles simulés vérifient la mesure. Ils ne valident aucune cause historique.',507)
rule(X,514,R,514)
segment(540,'Repères pour vérifier','Le protocole local a été fixé avant les nouveaux calculs, après lecture des résultats historiques. Certaines dates internes du dépôt dépassent celle du relevé, dont celle de S83. La révision et les empreintes identifient les fichiers. La chronologie de ces mentions reste incertaine.',610)
tx(X,646,'alxbouchard/voynich-research','N',11,green)
tx(X,665,COMMIT,'O',9.4,ink)
tx(X,686,'Relevé des fiches du 20 décembre 2026 à 02 h 35 UTC. Les références soulignées sont cliquables.','A',9.7,fog,bound=TW)
source(X,713,'D S79 S83 S146 G')
source(X,738,'Prague-Rome L 7857380139 7869559909 7869617096 Y')
end()
out.save()
print('Saved',P+'.pdf')

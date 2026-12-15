"""A static, deterministic vector plot from the published line values."""
import csv
from pathlib import Path
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET
from statistics import median

out=Path(__file__).resolve().parent/'resultats'
with (out/'line.csv').open(encoding='utf-8') as f:
    table=list(csv.DictReader(f))
with (out/'target_boxes.csv').open(encoding='utf-8') as f:
    boxes=[r for r in csv.DictReader(f) if r['contrast']]
p=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 624" width="1120" height="624" role="img" aria-labelledby="title alt">',
   '<title id="title">Contraste des signes, feuillets 115 recto et 104 verso</title>',
   '<desc id="alt">La médiane de contraste de f115r reste proche de 130 avant de baisser autour de la dix-septième ligne. Sur f104v, elle augmente autour de la quinzième ligne. Les points indiquent des lignes et les rectangles des intervalles de comparaison.</desc>',
   '<rect width="1120" height="624" fill="#fffdf8"/>',
   '<g font-family="Helvetica,Arial,sans-serif" fill="#262d34">']
def txt(x,y,s,size=17,bold=400,anchor='start',color='#262d34'):
    p.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{bold}" text-anchor="{anchor}" fill="{color}">{escape(s)}</text>')
def line(a,b,c,d,col='#d4d3c9',thick=1,extra=''):
    p.append(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="{col}" stroke-width="{thick}" {extra}/>')
def X(i):
    return 96+21*(i-1)
def Y(v):
    return 455-(v-60)*3.4
txt(60,43,'MS 408    /    CAHIER 20                                     BIFEUILLET 104 + 115',15,700,color='#6a6058')
txt(60,87,'Le contraste évolue en sens opposé sur les deux pages',34,700)
txt(60,119,'Médiane par ligne de la différence entre tons clairs et sombres dans les rectangles de signes',19)
for a,b,col,label in [(1,12,'#f3f0e6','1 – 12'),(13,18,'#fae5c8','13 – 18'),(19,30,'#f3f0e6','19 – 30'),(31,45,'#fdfbf6','Suite des pages')]:
    p.append(f'<rect x="{X(a-.5)}" y="164" width="{21*(1+b-a)}" height="291" fill="{col}"/>')
    txt(X((a+b)/2),156,label,16,700,'middle','#655347')
for v in [60,80,100,120,140]:
    line(X(.5),Y(v),X(45.5),Y(v))
    txt(72,Y(v)+5,str(v),16,400,'end')
for i in (12.5,18.5,30.5):
    line(X(i),164,X(i),455,'#897c6a',1,'stroke-dasharray="4 5"')
for i in [1,5,10,12,15,18,20,25,30,35,40,45]:
    txt(X(i),480,str(i),16,400,'middle')
for page,col,dx,dy in [('f104v','#136e73',0,5),('f115r','#a93822',0,6)]:
    values=[]
    for r in table:
        if r['page']!=page:continue
        n=int(r['rank'])
        val=float(r['median'])
        q=[int(t['contrast']) for t in boxes if t['page']==page and int(t['rank'])==n]
        assert len(q)==int(r['boxes']) and median(q)==val and n==len(values)+1
        values.append((X(n),Y(val),n,val,len(q)))
    assert len(values)==(45 if page=='f115r' else 44)
    points=' '.join(f'{x},{y:.2f}' for x,y,*_ in values)
    p.append(f'<polyline points="{points}" fill="none" stroke="{col}" stroke-width="2.6" stroke-linejoin="round"/>')
    for x,y,i,v,n in values:
        tip=f'<title>{page}, ligne {i} · {v:g} pour {n} signes</title>'
        if page=='f104v':
            p.append(f'<rect x="{x-3.7}" y="{y-3.7:.2f}" width="7.4" height="7.4" fill="{col}">{tip}</rect>')
        else:
            p.append(f'<circle cx="{x}" cy="{y:.2f}" r="4.1" fill="{col}">{tip}</circle>')
    txt(1040,round(values[-1][1]+dy),page,18,700,color=col)
txt(60,520,'Rang de la ligne dans la transcription ZL. Les trois intervalles colorés servent à comparer les signes.',17)
txt(60,551,'Lecture du graphique',17,700)
txt(250,551,'Les valeurs sont brutes par ligne. Le tableau du rapport équilibre les types de signes.',17)
line(60,570,1060,570)
txt(60,597,'Yale, Beinecke Library, MS 408   ·   Carte des signes de Ryan Allen, CC BY 4.0   ·   Étude 144',15,400,color='#6a6058')
p.extend(['</g>','</svg>'])
s='\n'.join(p)+'\n'
ET.fromstring(s)
(out/'contraste.svg').write_text(s,encoding='utf8')

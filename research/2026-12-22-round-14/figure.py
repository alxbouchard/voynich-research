"""Render optional print figures for the repository. Numbers read from the CSV evidence."""
import csv
from pathlib import Path
import argparse
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
from matplotlib.lines import Line2D

ROOT=Path(__file__).resolve().parent
INK='#132e36'
DARK='#173a42'
PAPER='#fbfaf5'
ALGA='#00695c'
MID='#455f66'
GOLD='#a34c15'
GRID='#c7d3cb'


def data(filename):
    with (ROOT/'results'/filename).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def make(out,lang):
    fr=lang=='fr'
    def tr(a,b):
        return a if fr else b
    actual=[r for r in data('printed.csv') if r['tier']=='natural']
    reserve={row['family']:row for row in data('reserve_summary.csv')}
    assert len(actual)==35
    plt.rcParams.update({'font.family':'DejaVu Sans','text.color':INK})
    f=plt.figure(figsize=(14,9),dpi=140,facecolor=PAPER)
    ax=f.add_axes([0,0,1,1],frameon=False)
    ax.set_xlim(0,1400);ax.set_ylim(900,0);ax.axis('off')
    def label(x,y,t,size=14,c=INK,bold=False,serif=False,align='left'):
        return ax.text(x,y,t,fontsize=size,color=c,fontweight='bold' if bold else 'normal',
                       fontfamily='DejaVu Serif' if serif else 'DejaVu Sans',va='center',ha=align)
    def rule(y):ax.add_line(Line2D([58,1342],[y,y],lw=.85,color=GRID))
    def box(x,y,w,h,c):ax.add_patch(Rectangle((x,y),w,h,facecolor=c,edgecolor='none'))
    box(0,0,1400,9,ALGA)
    label(60,51,'VOYNICH    /    ROUND 14                                     '+tr('CONTRÔLES BOTANIQUES','BOTANICAL CONTROLS'),12,ALGA,True)
    label(1340,51,tr('22 DÉC. 2026','22 DEC 2026'),11,MID,True,align='right')
    label(57,116,tr('Quelle plante fleurit à quel mois ?','Which plant flowers in which month?'),31,INK,True,True)
    label(60,172,tr('Chaque colonne représente une comparaison dans le texte d’origine. Les colonnes suivent le même ordre sur les trois lignes.',
                    'Each column is one comparison in the original text. The same case appears in the same column on all three rows.'),13,MID)
    rule(205)
    label(60,242,tr('35 passages dans 13 titres','35 passages across 13 publications'),17,INK,True)
    def mark(x,y,kind,scale=1):
        if kind==1:
            ax.add_patch(Circle((x,y),8.1*scale,facecolor=ALGA,edgecolor='none'))
        elif kind==0:
            for sign in (1,-1):
                ax.add_line(Line2D([x-5.5*scale,x+5.5*scale],[y-5.5*sign*scale,y+5.5*sign*scale],lw=2.3*scale,color=GOLD,solid_capstyle='round'))
        else:
            ax.add_line(Line2D([x-6*scale,x+6*scale],[y,y],lw=2.1*scale,color=MID,solid_capstyle='round'))
    for x,k,msg in [(815,1,tr('Juste','Correct')),(963,0,tr('Erreur','Wrong')),(1112,-1,tr('Abstention','Abstained'))]:
        mark(x,242,k,.85);label(x+18,242,msg,12,MID)
    x0=323;step=26.1
    for i,r in enumerate(actual):
        if i and actual[i-1]['book']!=r['book']:
            x=x0+(i-.5)*step
            ax.add_line(Line2D([x,x],[280,422],lw=.75,color=GRID))
    for j,(col,head) in enumerate((('full',tr('Lecteur','Reader')),('rank',tr('Ordre des mentions','Mention order')),('proximity',tr('Proximité','Nearest pairing')))):
        y=302+j*50
        label(60,y,head,15,INK,j==0)
        for i,r in enumerate(actual):
            mark(x0+step*i,y,-1 if r[col]=='NA' else int(r[col]==r['truth']))
        n=sum(r[col]==r['truth'] for r in actual)
        label(1337,y,f'{n} / 35',16,INK,True,align='right')
    rule(446)
    label(60,480,tr('Le lecteur et l’ordre donnent les mêmes réponses, jusque dans les quatre erreurs.',
                    'The reader and mention order agree on every answer, including the four mistakes.'),15,INK,True)
    label(60,516,tr('Les noms et les mois possibles sont déjà balisés. Les traits verticaux séparent les publications.',
                    'Both names and both candidate months were marked in advance. Vertical rules separate publications.'),12,MID)
    box(0,549,1400,246,DARK)
    label(60,587,tr('Simulation distincte   /   Mêmes textes, deux corrigés','Separate simulation   /   Same texts, two answer keys'),16,PAPER,True)
    for j,(arm,description) in enumerate((('reference',tr('Fait connu du rédacteur','Writer given the fact')),('twin',tr('Autre fait tiré au hasard','Independent random fact')))):
        n=int(reserve[arm]['full']);total=int(reserve[arm]['cases']);pct=n/total
        y=647+j*54
        label(60,y,description,14,PAPER)
        box(425,y-9,614,18,'#426069');box(425,y-9,614*pct,18,'#89e0c8' if j==0 else '#f5c579')
        value=format(n,',')+' / '+format(total,',')
        label(1338,y,value.replace(',',' ') if fr else value,16,PAPER,True,align='right')
    label(60,756,tr('Une règle mécanique qui reçoit le bon fait réussit également les 40 000 choix.',
                    'A mechanical rule supplied with the right fact also answers all 40,000 choices correctly.'),13,'#cfe3dc')
    label(60,835,tr('Validation insuffisante pour le Voynich. Aucun score du manuscrit.',
                    'Insufficient validation for the Voynich. No manuscript score.'),16,INK,True)
    label(60,871,'github.com/alxbouchard/voynich-research    /    research/2026-12-22-round-14',11,MID)
    f.savefig(out/f'validation-{lang}.png',metadata={'Software':'Round 14 research figure'})
    plt.close(f)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('folder',type=Path)
    out=ap.parse_args().folder
    out.mkdir(exist_ok=True,parents=True)
    for lang in ('fr','en'):
        make(out,lang)

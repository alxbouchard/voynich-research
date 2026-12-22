"""Optional static scientific figures from the frozen validation table only."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

ROOT=Path(__file__).resolve().parent
ORDER=['R_direct','R_varied','P_explicit','R_distant','N_position','M_palette']
INK='#192F3D'
SUB='#465C65'
PAPER='#FAF9F4'
TEAL='#007568'
GOLD='#B5521C'
FAINT='#CBD4D1'
def figure(fr):
    with (ROOT/'results/reserved_summary.csv').open(encoding='utf8') as f:
        data={r['family']:r for r in csv.DictReader(f)}
    def txt(a,b):return a if fr else b
    def number(a):return f'{a:.1f}'.replace('.',',' if fr else '.')
    labels=txt(['Relation simple','Formulations variées','Couleur explicite','Relation à distance','Effet de position','Imitation mécanique'],
               ['Simple relation','Varied wording','Explicit colour','Distant relation','Position effect','Mechanical imitation'])
    fig=plt.figure(figsize=(13.0,7.35),facecolor=PAPER)
    fig.subplots_adjust(0,0,1,1)
    def label(x,y,s,size,color=INK,weight='normal',ha='left',family='DejaVu Sans'):
        fig.text(x,y,s,fontsize=size,color=color,weight=weight,va='center',ha=ha,family=family)
    def line(x1,x2,y,color=FAINT,width=.7):
        fig.add_artist(Line2D([x1,x2],[y,y],lw=width,color=color,transform=fig.transFigure))
    label(.043,.944,txt('VOYNICH    /    ROUND 13      •      VALIDATION SUR SIMULATIONS','VOYNICH    /    ROUND 13      •      SIMULATED VALIDATION'),11,TEAL,'bold')
    label(.043,.867,txt('Quand le mélange préserve la réponse','When shuffling preserves the answer'),25,INK,'bold',family='DejaVu Serif')
    label(.043,.798,txt('Chaque scénario comprend 1 000 lots de 21 choix. Le test exige un gain d’au moins 10 points sur les témoins.',
                         'Each scenario has 1,000 sets of 21 choices. The test requires a gain of at least 10 points over the controls.'),12,SUB)
    line(.043,.96,.746,INK,1.3)
    label(.043,.697,txt('Scénario','Scenario'),11,INK,'bold')
    label(.323,.697,txt('Choix corrects, moyenne pondérée','Correct choices, weighted average'),11,INK,'bold')
    label(.946,.697,txt('Lots détectés sur 1 000','Sets passing out of 1,000'),11,INK,'bold',ha='right')
    label(.323,.65,txt('●  Ordre original','●  Original order'),10.5,TEAL,'bold')
    label(.511,.65,txt('◆  Après mélange','◆  Shuffled'),10.5,GOLD,'bold')
    ax=fig.add_axes([.328,.196,.38,.42],facecolor=PAPER)
    ax.set_xlim(0,100);ax.set_ylim(-.5,5.5)
    ax.set_xticks([0,25,50,75,100],labels=['0','25','50','75','100 %'])
    ax.set_yticks([]);ax.tick_params(colors=SUB,labelsize=9,length=0,pad=5)
    for spine in ax.spines.values():spine.set_visible(False)
    for x in (0,25,50,75,100):
        ax.axvline(x,color=FAINT if x!=50 else SUB,lw=.7,ls='-' if x!=50 else '--',zorder=0)
    for i,key in enumerate(ORDER):
        y=5-i;d=data[key]
        py=.196+.42*(y+.5)/6
        label(.043,py,labels[i],12,INK,'bold' if i==2 else 'normal')
        a=float(d['C'])*100;b=float(d['S'])*100
        ax.plot([a,b],[y+.116,y-.116],color=SUB,lw=1.3,zorder=1)
        ax.scatter([a],[y+.116],s=61,color=TEAL,edgecolors=PAPER,lw=.65,zorder=2,clip_on=False)
        ax.scatter([b],[y-.116],s=45,color=GOLD,edgecolors=PAPER,lw=.65,marker='D',zorder=2)
        ax.text(a+3.2,y+.12,number(a),va='center',ha='left',fontsize=10,color=TEAL,weight='bold',clip_on=False)
        ax.text(b-3.2,y-.12,number(b),va='center',ha='right',fontsize=10,color=GOLD,weight='bold')
        label(.944,py,format(int(d['detected']),',').replace(',',txt(' ',',')),14,INK,'bold',ha='right')
    line(.043,.96,.133,INK,1.15)
    label(.043,.089,txt('Il fallait détecter au moins 80 % des lots dans chacun des trois premiers scénarios.',
                        'The first three scenarios are required positive controls. Detection had to reach at least 80% in each.'),11,INK,'bold')
    label(.043,.042,txt('L’imitation suit la couleur par construction. Aucune prédiction sur le manuscrit.    •    Source  results/reserved_summary.csv',
                        'The imitation follows the colour by design. No manuscript prediction.    •    Source  results/reserved_summary.csv'),9.8,SUB)
    path=ROOT/('validation-fr.png' if fr else 'validation-en.png')
    fig.savefig(path,dpi=135,metadata={'Software':'Round 13 screening of simulated controls'})
    plt.close(fig)
if __name__=='__main__':
    figure(True)
    figure(False)

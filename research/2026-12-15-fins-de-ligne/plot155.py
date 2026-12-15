"""Draw both null distributions and the real decisions from the published tables."""
from html import escape
from xml.etree.ElementTree import fromstring
from audit155 import table,D

OUT=D/"resultats"
INK="#112f3b"
MUTED="#415b64"
GREEN="#005c52"
RED="#a23d1a"
WHITE="#fffcf5"
GRAY="#d4dfdf"
SVG=['<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="ttl desc" viewBox="0 0 1200 930" width="1200" height="930">',
     '<title id="ttl">Les finales communes ne permettent pas de remettre les lignes dans l’ordre</title>',
     '<desc id="desc">Les observations de 104 et 121 se situent dans les deux distributions du hasard. Les prédictions donnent 52 succès pour 46 erreurs dans ZL et 59 pour 51 dans IT, avec de nombreuses abstentions.</desc>']


def box(x,y,w,h,c):
    SVG.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}"/>')


def txt(x,y,s,size,c=INK,bold=False,pos="start",serif=False):
    family="Georgia, serif" if serif else "Arial, sans-serif"
    wt=700 if bold else 400
    SVG.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{c}" font-family="{family}" font-size="{size}" font-weight="{wt}" text-anchor="{pos}">{escape(str(s))}</text>')


def fmt(w):
    return str(w).replace(".",",")


def draw():
    box(0,0,1200,930,WHITE)
    box(0,0,1200,10,GREEN)
    txt(52,57,"VOYNICH     /     ÉTUDE 155      •      CURRIER B",18,GREEN,True)
    txt(52,121,"Les finales donnent-elles l’ordre des lignes ?",47,INK,True,serif=True)
    txt(52,167,"Dans chaque paragraphe, seules les lignes intérieures changent de place.",26,MUTED)
    txt(52,211,"Chaque barre compte les mélanges qui donnent ce nombre de finales communes.",22,MUTED)
    box(52,234,1096,2,GRAY)
    box(596,256,2,357,GRAY)
    for j,(key,title) in enumerate([("ZL_B_strict","Zandbergen et Landini"),("IT_B_strict","Takahashi")]):
        x=52+j*562
        d=next(r for r in table("orders") if r["data"]==key and r["pool"]=="paragraph")
        dist={int(r["score"]):int(r["frequency"]) for r in table("distribution")
              if r["data"]==key and r["pool"]=="paragraph"}
        assert sum(dist.values())==19999
        txt(x,285,("ZL" if j==0 else "IT")+"   /   "+title,24,INK,True)
        obs=int(d["real"])
        txt(x,325,f'{obs} observées, moyenne de {fmt(round(float(d["expected"]),1))} après mélange',20,MUTED)
        left=x+48
        xpos=lambda s:left+(s-70)*5.55
        for y,n in [(390,"1 000"),(468,"500"),(546,"0")]:
            txt(x+38,y+5,n,15,MUTED,pos="end")
            box(left,y,457,1,GRAY)
        for score,n in dist.items():
            h=n*.156
            box(xpos(score)-2.3,546-h,4.6,h,"#1b736b" if score>=obs else "#a7c0c0")
        box(xpos(obs)-1.7,366,3.4,181,RED)
        txt(xpos(obs),357,obs,21,RED,True,"middle")
        for k in range(70,151,10):
            txt(xpos(k),572,k,16,MUTED,pos="middle")
        txt(x,610,fmt(round(100*float(d["p_upper"]),1))+" % des tirages font aussi bien ou mieux.",22,GREEN,True)
        wins,loss,ties=[int(d[n]) for n in ("win","loss","abstain")]
        total=wins+loss+ties
        off=x
        for count,col in ((wins,GREEN),(loss,RED),(ties,GRAY)):
            width=510*count/total
            box(off,738,width,39,col)
            txt(off+width/2,765,count,21,INK if col==GRAY else WHITE,True,"middle")
            off+=width
        txt(x,811,f'{wins} bons choix, {loss} erreurs, {ties} égalités',21,INK,True)
    box(52,637,1096,2,GRAY)
    txt(52,682,"Quelle ligne vient ensuite ?",30,INK,True,serif=True)
    txt(52,717,"Par blocs de quatre, choisir entre l’ordre du manuscrit et l’inversion des deux lignes centrales.",21,MUTED)
    box(52,841,1096,2,GRAY)
    txt(52,877,"Deux transcriptions du même manuscrit.   •   19 999 mélanges par édition.   •   Une égalité entraîne une abstention.",18,MUTED)
    txt(52,906,"Beinecke MS 408, Yale University    /    IVTFF ZL3b et IT2a    /    Vérification du diagnostic Suf2 de la PR 7.",17,MUTED)
    SVG.append("</svg>")
    source="\n".join(SVG)+"\n"
    fromstring(source)
    (OUT/"ordre.svg").write_text(source,encoding="utf8")


if __name__=="__main__":
    draw()

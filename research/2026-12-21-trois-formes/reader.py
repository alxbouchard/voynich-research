"""Generate an offline ASCII reader and a plain-text register from the site log."""
from pathlib import Path
from collections import defaultdict
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import frame


def key(r):
    return r["edition"],r["panel"],r["core"]


def plain(directory,rows):
    lines = [
        "VOYNICH   /   REGISTRE DES TROIS FORMES           R7-oqo   /   MS 408",
        "====================================================================",
        "",
        "A. MEME LIGNE, MEME RESTE, DEUX FINALES",
        "---------------------------------------",
        "Un point uniformise ici le separateur. L'indice compte le groupe",
        "de droite a partir de 1. Une ligne peut avoir plus de deux exemples.",
        "La colonne * indique que toutes ces jonctions repondent au critere",
        "strict des deux transcriptions. Une absence de * ne dit pas pourquoi.",
        "",
        "Ed.  Lieu       Reste     Apres n ou l, dans l'ordre du texte",
    ]
    for r in frame.csvread(directory/"audit/same_line.csv"):
        lines.append("{:2} {} {:10} {:9} {}".format(r["edition"],"*" if int(r["strict"]) else " ",
                                                    r["locus"],r["core"],r["pairs"]))
    lines.extend([
        "",
        "B. TOUTES LES FORMES NUES APRES n",
        "---------------------------------",
        "M = meme panneau et meme reste egalement rencontre apres l.",
        "* = meme adresse et accord strict des deux lectures.",
        "Une ligne ZL et une ligne IT peuvent decrire le meme endroit.",
        "",
        "Ed.    Lieu/index   Ligne source   Exemple",
    ])
    for v in frame.csvread(directory/"audit/bare_after_n.csv"):
        lines.append("{} {}{} {:12} {:6}         {}.{}".format(
            v["edition"],"M" if int(v["matched"]) else " ","*" if int(v["strict_both"]) else " ",
            v["locus"]+"/"+v["index"],v["row"],v["left"],v["right"]))
    lines.extend([
        "",
        "C. TOUTES LES COMPARAISONS DU ROUND 7",
        "-------------------------------------",
        "Identifiant de feuille, panneau et reste. Chaque occurrence apparait",
        "sous sa finale, avec l'adresse ligne/index et les deux groupes. Les",
        "cas non apparies figurent aussi dans observed/sites.csv et LECTEUR.html.",
        "Les comptes bruts n'ont pas les poids de la comparaison ajustee.",
    ])
    cells = defaultdict(list)
    for v in rows:
        if int(v["matched"]):
            cells[key(v)].append(v)
    for (ed,panel,core),subset in sorted(cells.items(),key=lambda t:(t[0][0]!="ZL",t[0][1:])):
        lines.extend(["",f"{ed}  {subset[0]['sheet']}  {panel}  /  {core}"])
        for ending in "nl":
            for r in subset:
                if r["final"]==ending:
                    lines.append("   {}  {:12} {}.{}".format(ending,r["locus"]+"/"+r["index"],
                                                           r["left"],r["right"]))
    return "\n".join(lines)+"\n"


def render(directory,out):
    rows = frame.csvread(directory/"observed/sites.csv")
    estimates = frame.csvread(directory/"observed/estimates.csv")
    data = []
    for r in rows:
        data.append([int(r[k]) if k in ("index","row","strict_both","matched","conditional")
                     else r[k] for k in ("edition","panel","sheet","locus","index","row",
                                        "left","right","core","prefix","strict_both","matched","conditional")])
    facts = []
    for row in estimates:
        if row["outcome"] in ("bare","o","qo"):
            facts.append([row["edition"],row["sample"],row["outcome"],
                          *[float(row[k]) for k in ("adjusted_n","adjusted_l","difference_pp")]])
    raw = json.dumps([data,facts],ensure_ascii=True,separators=(",",":"))
    frame.check(not any(c in raw for c in "<>&"),"data cannot contain markup")
    page = (frame.BASE/"template.html").read_text("ascii").replace("/*REPLACE*/",raw)
    out.mkdir(exist_ok=False)
    (out/"LECTEUR.html").write_text(page,encoding="ascii")
    (out/"CAS.txt").write_text(plain(directory,rows),encoding="ascii")
    print("Reader",len(rows),"sites.")


if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("python3 -I -B reader.py DIRECTORY NEW_FOLDER")
    render(Path(sys.argv[1]),Path(sys.argv[2]))

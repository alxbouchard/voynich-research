"""Render a plain-text concordance and a standalone ASCII reader from derived rows."""
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def rows(path):
    with (HERE/path).open(encoding="ascii", newline="") as f:
        return list(csv.DictReader(f))


def oriented(r):
    a,b = r["left"],r["right"]
    return (a,b) if r["start_side"]=="L" else (b,a)


def write(dest):
    dest.mkdir(exist_ok=False)
    pairs = rows("results/observed/pairs.csv")
    bykey = {(r["edition"],r["group"],r["pair"]):r for r in pairs}
    if len(bykey)!=len(pairs) or len(pairs)!=362:
        raise ValueError("different comparison set")
    lines = [
        "VOYNICH   /   ROUND 12                                         21 DEC 2026 UTC",
        "LES 181 COMPARAISONS DANS LES DEUX TRANSCRIPTIONS ASCII",
        "="*78, "",
        "Dans la premiere ligne X ouvre la ligne. Dans l'autre X est a l'interieur.",
        "Les deux adresses indiquent le rang du Y qui suit X. f77r.28/4 = 4e groupe.",
        "ZL et IT donnent deux lettres chacune, d'abord l'initiale du Y en deuxieme",
        "position, ensuite l'initiale du Y interieur. On affiche ici les reponses.",
        "Ex. co signifie un c en deuxieme place et un o a l'interieur. Deux lettres",
        "identiques imposent une egalite. Dans les autres cahiers, une egalite peut",
        "aussi indiquer un desaccord entre les deux classements.", "",
        "Q = cahier teste. M applique T, T applique M. Les autres sont descriptifs.",
        "+ juste (1)    - erreur (0)    = egalite (1/2)   * lettres divergentes",
        "Les 181 verdicts coincident entre lectures. L et R partagent 60 lignes.",
        "Les listes et les deux lectures ne doivent pas etre additionnees.", "",
    ]
    for tag,label,title in (("L","L","Memes nombres de groupes sur les deux lignes"),
                            ("right","R","Memes nombres de groupes apres Y")):
        lines += [title.upper(), "-"*78,
                  "ID    Q   X              Y en 2e       Y interieur    ZL  IT    Test",
                  "-"*78]
        for r in pairs:
            if r["group"]!=tag or r["edition"]!="ZL":
                continue
            v = bykey["IT",tag,r["pair"]]
            if any(r[k]!=v[k] for k in r if k not in ("edition","left","right")):
                raise ValueError("different predictions or pairing")
            s, t = ["".join(oriented(a)) for a in (r,v)]
            h = r["start"]+"/"+r["start_field"]
            z = r["interior"]+"/"+r["interior_field"]
            mark = {"-1":"-","0":"=","1":"+"}[r["net"]]
            line = (f'{label}{int(r["pair"]):03d}  {r["target"]}   {r["x"]:<14} {h:<13} {z:<14}'
                    f' {s}  {t}     {mark}'+("   *" if s!=t else ""))
            lines.append(line)
        lines += ["-"*78, ""]
    lines += ["Scores par cahier et par liste dans CONSTAT.txt.",
              "Ordre reel de presentation et choix du modele dans results/observed/pairs.csv.",
              "Verifier d'abord L008, puis L090, L098 et R064."]
    if max(map(len,lines))>80:
        raise ValueError("80-column layout")
    (dest/"CAS.txt").write_text("\n".join(lines)+"\n",encoding="ascii",newline="\n")
    template = (HERE/"reader/template.html").read_text("ascii")
    payload = json.dumps(dict(pairs=pairs, ranks=rows("results/fit/table.csv")),
                         ensure_ascii=True,separators=(",",":")).replace("<",r"\u003c")
    if template.count("{{DATA}}")!=1:
        raise ValueError("template data slot")
    (dest/"LECTEUR.html").write_text(template.replace("{{DATA}}",payload),encoding="ascii",newline="\n")
    print("Wrote CAS.txt and LECTEUR.html. 181 examples per edition.")


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("python3 -I -B viewer.py NEW_FOLDER")
    write(Path(sys.argv[1]))

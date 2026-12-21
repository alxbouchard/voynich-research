"""Dessiner resultats/feuilles.svg à partir de resultats/feuilles.json."""
from html import escape
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent / "resultats"
PANNEAUX = (("ZL, mots", "Voynich", "transcription ZL"),
            ("latin, copié dans l'ordre : livre", "Témoin latin", "copié page après page"),
            ("latin, copié dans l'ordre : feuille", "Témoin latin", "copié feuille après feuille"))
RANGS = (("même feuille pliée", "Même feuille pliée"),
         ("face à face, autre feuille", "Pages face à face, autre feuille"),
         ("feuillet voisin, autre feuille", "Feuillets voisins, autre feuille"),
         ("autre paire", "Autres paires du cahier"))
ENCRE, GRIS, AXE, BANDE, BLEU, NEUTRE = "#191919", "#666666", "#c2c2c2", "#e7e7e7", "#257de0", "#8a8a8a"
GAUCHE, LARGEUR, MARGE, HAUT, PAS = 236, 176, 48, 104, 40
MIN, MAX = -.4, .6


def nombre(x):
    return f"{x:+.2f}".replace(".", ",").replace("-", "−")


def dessiner(donnees):
    bas = HAUT + PAS * len(RANGS)
    total = GAUCHE + len(PANNEAUX) * (LARGEUR + MARGE)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} {bas + 66}" role="img" '
         'font-family="system-ui,-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif" font-size="13">',
         '<title>Vocabulaire commun à deux pages selon leur place dans le cahier</title>',
         f'<rect width="100%" height="100%" fill="#ffffff"/>',
         f'<text x="16" y="28" font-size="16" font-weight="600" fill="{ENCRE}">'
         'Dans le Voynich, les deux moitiés d’une feuille pliée se ressemblent plus que deux feuillets voisins</text>',
         f'<text x="16" y="48" fill="{GRIS}">Vocabulaire commun à deux pages de feuillets différents. '
         'Écart à la moyenne du même cahier et du même scribe, en écarts-types</text>']
    for i, (_, nom) in enumerate(RANGS):
        o.append(f'<text x="{GAUCHE - 16}" y="{HAUT + PAS * i + PAS / 2 + 4.5}" text-anchor="end" '
                 f'fill="{ENCRE}" font-weight="{400 if i else 600}">{nom}</text>')
    for j, (cle, titre, sous) in enumerate(PANNEAUX):
        g = GAUCHE + j * (LARGEUR + MARGE)
        x = lambda v: g + (v - MIN) / (MAX - MIN) * LARGEUR
        o.append(f'<text x="{g}" y="78" font-weight="600" fill="{ENCRE}">{titre}</text>'
                 f'<text x="{g}" y="94" font-size="12" fill="{GRIS}">{sous}</text>')
        o.append(f'<line x1="{x(0):.1f}" x2="{x(0):.1f}" y1="{HAUT}" y2="{bas}" stroke="{AXE}"/>')
        for v in (-.4, 0, .4):
            o.append(f'<text x="{x(v):.1f}" y="{bas + 18}" font-size="12" text-anchor="middle" '
                     f'fill="{GRIS}">{nombre(v)[:4] if v else "0"}</text>')
        for i, (c, nom) in enumerate(RANGS):
            d, y = donnees[cle]["classes"][c], HAUT + PAS * i + PAS / 2
            a, b = d["hasard_95"]
            bulle = escape(f"{titre}, {sous}. {nom} : {nombre(d['ecart'])}, {d['n']} paires")
            o.append(f'<g><title>{bulle}</title>'
                     f'<rect x="{x(a):.1f}" y="{y - 7}" width="{x(b) - x(a):.1f}" height="14" rx="4" '
                     f'fill="{BANDE}"/><circle cx="{x(d["ecart"]):.1f}" cy="{y}" r="6" stroke="#ffffff" '
                     f'stroke-width="2" fill="{NEUTRE if i else BLEU}"/></g>')
            if not i or d["ecart"] > b:
                o.append(f'<text x="{x(max(d["ecart"], b)) + 9:.1f}" y="{y + 4.5}" fill="{ENCRE}">'
                         f'{nombre(d["ecart"])}</text>')
    y = bas + 46
    o.append(f'<circle cx="{GAUCHE + 6}" cy="{y - 4}" r="5" fill="{NEUTRE}"/>'
             f'<text x="{GAUCHE + 18}" y="{y}" font-size="12" fill="{GRIS}">valeur observée</text>'
             f'<rect x="{GAUCHE + 128}" y="{y - 11}" width="30" height="14" rx="4" fill="{BANDE}"/>'
             f'<text x="{GAUCHE + 166}" y="{y}" font-size="12" fill="{GRIS}">95 % des valeurs quand on '
             'redistribue les feuillets au hasard</text>')
    return "\n".join(o + ["</svg>"]) + "\n"


if __name__ == "__main__":
    d = json.loads((ICI / "feuilles.json").read_text(encoding="utf-8"))
    (ICI / "feuilles.svg").write_text(dessiner(d), encoding="utf-8")

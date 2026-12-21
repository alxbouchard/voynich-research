"""Les finales m et g annoncent-elles une ligne pleine ou un texte qui continue ?"""
import collections
import random
import statistics

import ivtff


def places(edition, langue):
    meta, _, lignes = ivtff.charger(edition)
    c = collections.defaultdict(lambda: [0, 0])
    for l in lignes:
        if meta[l["page"]].get("L") != langue:
            continue
        for i, s in enumerate(l["segments"]):
            for j, g in enumerate(s):
                if not ivtff.lisible(g) or len(g) < 2:
                    continue
                if j == len(s) - 1:
                    ou = ("devant un dessin" if i < len(l["segments"]) - 1 else
                          "retour à la ligne" if l["suite"] else "fin de paragraphe" if l["fin"] else None)
                else:
                    ou = "intérieur" if j else None
                if ou:
                    c[ou][0] += g[-1] in "mg"
                    c[ou][1] += 1
    return {k: dict(m_ou_g=v[0], n=v[1], pour_cent=100 * v[0] / v[1]) for k, v in sorted(c.items())}


def lignes_mesurees(edition):
    """Currier B, lignes sans dessin. Largeur rapportée à la médiane des lignes suivies de la page."""
    meta, _, lignes = ivtff.charger(edition)
    r = []
    for page, v in ivtff.grouper((l["page"], l) for l in lignes).items():
        repere = [ivtff.largeur(l) for l in v if l["suite"] and len(l["segments"]) == 1]
        if meta[page].get("L") != "B" or len(repere) < 4:
            continue
        mediane = statistics.median(repere)
        for l in v:
            g = ivtff.mots(l)
            if len(l["segments"]) == 1 and len(g) > 1 and ivtff.lisible(g[-1]) and len(g[-1]) > 1 \
                    and (l["suite"] or l["fin"]):
                r.append((ivtff.feuille(meta, page), page, bool(l["suite"]),
                          ivtff.largeur(l) / mediane, g[-1][-1] in "mg"))
    return r


def ecart(paires):
    """Différence de proportions appariée par page, poids de Mantel-Haenszel."""
    d = collections.defaultdict(lambda: [0, 0, 0, 0])
    for page, premier, m, poids in paires:
        i = 0 if premier else 2
        d[page][i] += m * poids
        d[page][i + 1] += poids
    haut = bas = 0
    for a, n, b, k in d.values():
        if n and k:
            w = n * k / (n + k)
            haut += w * (a / n - b / k)
            bas += w
    return 100 * haut / bas if bas else 0.0


def calculer_edition(edition, tirages=1999, graine=8):
    r, rng = lignes_mesurees(edition), random.Random(graine)
    suite = {}
    for nom, seuil in (("toutes les lignes", 0), ("lignes à 80 % et plus", .8), ("lignes à 90 % et plus", .9)):
        v = [x for x in r if x[3] >= seuil]
        par = ivtff.grouper((x[0], x) for x in v)
        noms, b = sorted(par), []
        for _ in range(tirages):
            k = collections.Counter(noms[int(rng.random() * len(noms))] for _ in noms)
            b.append(ecart((x[1], x[2], x[4], k[f]) for f in k for x in par[f]))
        suite[nom] = dict(points=ecart((x[1], x[2], x[4], 1) for x in v), intervalle_95=ivtff.quantiles(b),
                          lignes_suivies=sum(x[2] for x in v), fins=sum(not x[2] for x in v))
    # Parmi les seules fins de paragraphe : ligne pleine contre ligne courte, étiquettes mêlées par page.
    fins = [(x[1], x[3] >= .9, x[4]) for x in r if not x[2]]
    obs = ecart((p, f, m, 1) for p, f, m in fins)
    par, n = ivtff.grouper((p, (f, m)) for p, f, m in fins), 0
    for _ in range(tirages):
        z = []
        for p, v in par.items():
            m = [x[1] for x in v]
            rng.shuffle(m)
            z += [(p, x[0], y, 1) for x, y in zip(v, m)]
        n += ecart(z) >= obs - 1e-9
    taux = lambda f: [sum(m for _, g, m in fins if g == f), sum(g == f for _, g, _ in fins)]
    return dict(places={"Currier " + k: places(edition, k) for k in "AB"}, suite_moins_fin=suite,
                fins_de_paragraphe=dict(ligne_pleine=taux(True), ligne_courte=taux(False),
                                        points_meme_page=obs, p=(n + 1) / (tirages + 1)))


def calculer():
    return {ed: calculer_edition(ed) for ed in ("ZL", "IT")}

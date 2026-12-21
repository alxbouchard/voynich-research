"""Après un mot en y, le mot suivant commence souvent par q. Est-ce encore vrai de l'autre côté d'un dessin ?"""
import collections
import math
import random

import ivtff

LIGNE, DESSIN = "dans la ligne", "de part et d'autre du dessin"


def compter(evenements, ou):
    c = [0, 0, 0, 0]
    for _, k, apres_y, en_q in evenements:
        if k == ou:
            i = 0 if apres_y else 2
            c[i] += en_q
            c[i + 1] += 1
    return c


def log_cotes(c):
    y, n, a, m = c
    return math.log((y + .5) / (n - y + .5) * (m - a + .5) / (a + .5))


def dessins(edition, langue, virgule=".", tirages=9999, graine=9):
    """Témoin pris sur les mêmes lignes. Intervalle obtenu en retirant au sort des feuilles entières."""
    meta, _, lignes = ivtff.charger(edition, virgule)
    ev = []
    for l in lignes:
        if meta[l["page"]].get("L") != langue or len(l["segments"]) < 2:
            continue
        f, s = ivtff.feuille(meta, l["page"]), l["segments"]
        for ou, paires in ((LIGNE, [p for x in s for p in zip(x, x[1:])]),
                           (DESSIN, [(x[-1], z[0]) for x, z in zip(s, s[1:])])):
            ev += [(f, ou, a[-1] == "y", b[0] == "q") for a, b in paires
                   if ivtff.lisible(a) and ivtff.lisible(b)]
    par = {f: {ou: compter(v, ou) for ou in (LIGNE, DESSIN)}
           for f, v in ivtff.grouper((e[0], e) for e in ev).items()}
    def rapport(feuilles):
        t = {ou: [sum(par[f][ou][i] for f in feuilles) for i in range(4)] for ou in (LIGNE, DESSIN)}
        return log_cotes(t[LIGNE]) - log_cotes(t[DESSIN]), t
    noms, rng = sorted(par), random.Random(graine)
    r, t = rapport(noms)
    b = [rapport([noms[int(rng.random() * len(noms))] for _ in noms])[0] for _ in range(tirages)]
    return dict(feuilles=len(noms), affaiblissement=math.exp(r),
                intervalle_95=[math.exp(x) for x in ivtff.quantiles(b)],
                **{ou: dict(q_apres_y=t[ou][:2], q_apres_autre=t[ou][2:],
                            pour_cent=[100 * t[ou][0] / t[ou][1], 100 * t[ou][2] / t[ou][3]],
                            rapport_de_cotes=math.exp(log_cotes(t[ou]))) for ou in t})


def retour(edition):
    """Même règle au retour à la ligne, tout Currier B. Résultat déjà connu, donné comme repère."""
    meta, _, lignes = ivtff.charger(edition)
    c = collections.defaultdict(lambda: [0, 0])
    for l in lignes:
        if meta[l["page"]].get("L") != "B":
            continue
        cas = [("dans la ligne", a, b) for s in l["segments"] for a, b in zip(s[1:-1], s[2:-1])]
        if l["suite"]:
            cas.append(("d'une ligne à la suivante", ivtff.mots(l)[-1], ivtff.mots(l["suite"])[0]))
        for ou, a, b in cas:
            if ivtff.lisible(a) and ivtff.lisible(b):
                x = c[ou + (", après y" if a[-1] == "y" else ", après un autre signe")]
                x[0] += b[0] == "q"
                x[1] += 1
    return {k: dict(q=v[0], n=v[1], pour_cent=100 * v[0] / v[1]) for k, v in sorted(c.items())}


def calculer():
    r = {}
    for langue in "BA":
        for ed in ("ZL", "IT"):
            r[f"Currier {langue}, {ed}"] = dessins(ed, langue)
        r[f"Currier {langue}, ZL, espaces douteux réunis"] = dessins("ZL", langue, "")
    for ed in ("ZL", "IT"):
        r[f"retour à la ligne, Currier B, {ed}"] = retour(ed)
    return r

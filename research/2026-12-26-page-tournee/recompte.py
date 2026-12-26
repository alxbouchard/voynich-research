#!/usr/bin/env python3
"""Étude 179. Second programme : il relit lui-même les deux transcriptions et refait toutes les pesées, sans rien prendre à page_tournee.py.

    python3 -B recompte.py    comparé à RESULTAT.json

Il part de METHODS.md. Il compare les lignes mot à mot, morceau à morceau, au lieu de compter des morceaux ; il cherche les lignes du repère dans un
index ; il calcule lui-même la loi de Student.
"""
import importlib.util, json, math, os, sys
from collections import defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
SORTES = {"scribe 1, plantes": "1H", "scribe 2, plantes": "2H", "scribe 3, étoiles": "3S", "scribe 2, bains": "2B"}
REUNIS = {"plantes": ("scribe 1, plantes", "scribe 2, plantes"), "sans plante": ("scribe 3, étoiles", "scribe 2, bains")}
CADRANS = {"principal": (2, lambda k: 1 / math.sqrt(k)), "mots": (3, lambda k: 1 / k), "habitudes": (2, lambda k: 1)}


def programme(nom, dossier):
    s = importlib.util.spec_from_file_location(nom + dossier[:10].replace("-", ""), os.path.join(RACINE, "research", dossier, nom + ".py"))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


AVANT = programme("recompte", "2026-12-25-paragraphe")                       # second programme de l'étude 178 : mots gardés, rangement des lignes, Student
LECTEUR = AVANT.lecteur()                                                    # second lecteur, écrit pour l'étude 176


def sortes(nom):
    """La sorte de chaque page, lue dans son en-tête."""
    r = {}
    with open(os.path.join(RACINE, LECTEUR.TEXTES[nom]), encoding="utf-8") as f:
        for l in f:
            tete, _, reste = l.partition(">")
            if tete.startswith("<f") and "." not in tete and " $I=" in reste:
                r[tete[1:]] = reste.split(" $I=")[1][0]
    return r


def pages(nom):
    """{groupe : {page : lignes}}. Une page écrite par deux scribes est laissée de côté."""
    L, quoi, mains, r = LECTEUR.lire(nom), sortes(nom), defaultdict(set), {n: {} for n in SORTES}
    for x in L:
        mains[x["page"]].add(x["scribe"])
    for l in AVANT.ranger([x for x in L if len(mains[x["page"]]) == 1]):
        p = l[0].page; g = [n for n, c in SORTES.items() if c == "".join(mains[p]) + quoi.get(p, "?")]
        for i, x in enumerate(l):
            x.hauteur = next(h for h in range(8) if 8 * (i + .5) < (h + 1) * len(l))
        if g:
            r[g[0]][p] = l
    return r


def pesees(P, n, poids):
    """Liste des pesées : feuille, puis ressemblance vue et attendue avec la ligne de la même face, vue et attendue avec celle de l'autre face."""
    index, nombre, total, lignes = defaultdict(lambda: defaultdict(int)), defaultdict(int), defaultdict(int), defaultdict(int)
    for l in P.values():
        for x in l:
            x.m, x.ou = x.couper(n), (x.place, x.hauteur)
            lignes[x.ou, x.feuille] += len(x.m) > 0
            for m in x.m:
                index[m][x.ou, x.feuille] += 1; nombre[x.ou, x.feuille] += 1; total[m] += 1
    w = {m: poids(k) for m, k in total.items()}
    ailleurs = lambda d, ou, feuille: sum(k for (o, f), k in d.items() if o == ou and f != feuille)
    pareil = lambda x, y: sum(w[a] for a in x.m for b in y.m if a == b)
    r = []
    for p, recto in P.items():
        verso = P.get(p[:-1] + "v")
        if not (p[1:-1].isdigit() and p[-1] == "r" and verso):
            continue
        l = [(x, 0) for x in recto] + [(x, 1) for x in verso]; feuille = recto[0].feuille; assez, total_ou = {}, {}
        for ou in {x.ou for x, _ in l}:
            assez[ou], total_ou[ou] = ailleurs(lignes, ou, feuille) >= 5, ailleurs(nombre, ou, feuille)
        for i, (x, face) in enumerate(l):
            attendu = {}
            for d in range(1, len(l)):
                if i < d or i + d >= len(l):
                    break
                (y, fy), (z, fz) = l[i - d], l[i + d]
                if fy == fz or not (x.m and y.m and z.m and assez[y.ou] and assez[z.ou]):
                    continue
                if fz == face:
                    y, z = z, y
                for v in (y, z):
                    if v.ou not in attendu:
                        attendu[v.ou] = sum(w[a] * ailleurs(index[a], v.ou, feuille) for a in x.m) / total_ou[v.ou]
                a, b = len(y.m), len(z.m); s = a + b
                r.append((feuille, pareil(x, y) * b / s, a * b / s * attendu[y.ou], pareil(x, z) * a / s, a * b / s * attendu[z.ou]))
    return r


def bilan(V):
    """Mêmes nombres que « juger » dans l'autre programme. V : les pesées de chaque cadran."""
    F = sorted({x[0] for x in V["principal"]}); n = len(F); t = AVANT.student(n - 1)
    def marge(f):
        def valeur(sans=None):
            return f(*([math.fsum(x[i] for x in V[c] if x[0] != sans) for i in (1, 2, 3, 4)] for c in CADRANS))
        v = [valeur(s) for s in F]; m = sum(v) / n
        return valeur(), t * math.sqrt((n - 1) / n * sum((x - m) ** 2 for x in v))
    log = lambda a: math.log(a[0] / a[1]) - math.log(a[2] / a[3])
    trois = lambda x, d: [math.exp(x), math.exp(x - d), math.exp(x + d)]
    r, dr = marge(lambda a, b, c: log(a)); m, dm = marge(lambda a, b, c: log(b)); h, dh = marge(lambda a, b, c: log(c))
    p, dp = marge(lambda a, b, c: a[2] / a[3] - 1 - .5 * (a[0] / a[1] - 1)); s = [math.fsum(x[i] for x in V["principal"]) for i in (1, 2, 3, 4)]
    u, du = marge(lambda a, b, c: math.log(a[0] / a[1])); part = marge(lambda a, b, c: (a[0] / a[1] - a[2] / a[3]) / (a[0] / a[1] - 1))
    return {"pesées": len(V["principal"]), "feuilles": n, "même face": s[0] / s[1], "autre face": s[2] / s[3], "rapport": trois(r, dr),
            "moitié": [p, dp], "part qui s'arrête": list(part) if u > du else None, "la page compte": r > dr,
            "plus de la moitié passe": p > dp, "plus de la moitié s'arrête": p < -dp, "cadran des mots": trois(m, dm), "cadran des habitudes": trois(h, dh),
            "les mots changent": m > dm, "les habitudes changent": h > dh}


def main():
    r = {}
    for nom in ("ZL", "IT"):
        P = pages(nom); V = {c: {g: pesees(P[g], *CADRANS[c]) for g in SORTES} for c in CADRANS}
        r[nom] = {**{q: bilan({c: AVANT.reunir({g: V[c][g] for g in l}) for c in V}) for q, l in REUNIS.items()},
                  **{g: bilan({c: V[c][g] for c in V}) for g in SORTES}}
    return r


def reponses(r):
    """Une réponse doit être vraie dans les deux transcriptions."""
    a, b, d = r["ZL"], r["IT"], {}
    for q in a:
        compte, passe, arrete = (a[q][k] and b[q][k] for k in ("la page compte", "plus de la moitié passe", "plus de la moitié s'arrête"))
        d[q] = {"réponse": ("elle s'arrête" if arrete else "elle baisse") if compte else "elle passe" if passe else "indécis",
                **{k: a[q][k] and b[q][k] for k in ("les mots changent", "les habitudes changent")}}
    parts = {n: [r[n][q]["part qui s'arrête"] for q in ("plantes", "sans plante")] for n in ("ZL", "IT")}
    if any(x is None for l in parts.values() for x in l):
        return {"réponses": d, "la part qui s'arrête, avec ou sans plante": {"réponse": "rien à comparer"}}
    e = {n: [x - y, math.sqrt(dx ** 2 + dy ** 2)] for n, ((x, dx), (y, dy)) in parts.items()}; signes = {(x > m) - (x < -m) for x, m in e.values()}
    e["réponse"] = {1: "plus grande avec les plantes", -1: "plus petite avec les plantes", 0: "pas de différence sûre"}[signes.pop() if len(signes) == 1 else 0]
    return {"réponses": d, "la part qui s'arrête, avec ou sans plante": e}


if __name__ == "__main__":
    with open(os.path.join(ICI, "RESULTAT.json"), encoding="utf-8") as f:
        lui = json.load(f)
    moi = main(); moi.update(reponses(moi)); v = AVANT.comparer(moi, lui)
    for ou, a, b, ok in v:
        if not ok:
            print("différent :", ou, a, b)
    print("%d valeurs comparées, %d différentes" % (len(v), sum(not x[3] for x in v)))
    sys.exit(any(not x[3] for x in v))

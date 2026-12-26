#!/usr/bin/env python3
"""Étude 180 · Feuilles volantes, ou cahier déjà assemblé ?

    python3 -B feuille_ou_cahier.py --essais --recueils DOSSIER    fausses mains, livres connus, faux compagnons : écrit ESSAIS.json,
                                                                   sans comparer un feuillet à ses vrais compagnons
    python3 -B feuille_ou_cahier.py                                les vrais feuillets : écrit RESULTAT.json

LA BALANCE : dans un cahier, un feuillet a deux sortes de compagnons. L'un est l'autre moitié de sa feuille pliée. Les autres sont ses voisins dans le
livre, le feuillet d'avant et celui d'après, qui sont sur d'autres feuilles. Auxquels ressemble-t-il le plus ?
LA RESSEMBLANCE (étude 179) : les paires de signes que deux pages ont en commun. Chacune pèse un sur la racine de sa fréquence.
LE REPÈRE : les autres feuilles pliées. Même scribe, même sorte de page, même place dans le paragraphe. Autant qu'elles = 1.
L'ÉTALON : le recto et le verso du feuillet, écrits sur le même morceau de parchemin.
"""
import importlib.util, json, math, os, random, re, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))


def module(nom, dossier):
    s = importlib.util.spec_from_file_location(nom, os.path.join(RACINE, "research", dossier, nom + ".py"))
    m = importlib.util.module_from_spec(s); sys.modules[nom] = m; s.loader.exec_module(m)
    return m


B = module("page_tournee", "2026-12-26-page-tournee")                        # étude 179 : les pages, les cadrans, les mots battus
A, I, R = B.A, B.I, B.R                                                      # études 178 (livres connus), 177 (la main inventée) et 163 (le lecteur)

GRAINE, LIVRES, CADRANS, NOMS = 180, 40, B.CADRANS, B.NOMS                    # NOMS : (scribe, sorte de page) ; H plantes, S étoiles, B bains
GROUPES = {"tous les scribes": tuple(NOMS), "scribe 1": (("1", "H"),), "scribe 2": (("2", "H"), ("2", "B")), "scribe 3": (("3", "S"),)}
STRICTE = "tous les scribes, pages en regard"
QUESTIONS = "la feuille l'emporte", "le livre l'emporte", "plus de la moitié passe le pli", "plus de la moitié s'arrête au pli"


# ---------------------------------------------------------------- les feuillets et leurs compagnons

def feuillets(P):
    """{numéro : ses pages}. Les feuillets ordinaires seulement ; les dépliants du groupe ne servent que de repère."""
    F = defaultdict(list)
    for p in sorted(P):
        if re.fullmatch(r"f\d+[rv]", p):
            F[int(p[1:-1])].append(P[p])
    return F


def unites(F, stricte=False, alea=None):
    """Ce qui est pesé : (ses pages, celles de l'autre moitié de sa feuille, celles de ses voisins, celles de son feuillet). Un voisin est du même cahier,
    sur une autre feuille. Au milieu du cahier, l'autre moitié est aussi le voisin : rien n'est pesé. « stricte » : chaque page seule, contre la page du
    même côté de la feuille ouverte, et contre celle qui lui fait face dans le livre. « alea » : un témoin, aux compagnons tirés au sort."""
    f = {k: l[0][0]["feuille"] for k, l in F.items()}; dos = lambda pg: pg[0]["page"][-1]; r = []
    for k in F:
        moitie = [j for j in F if j != k and f[j] == f[k]]; voisins = [j for j in (k - 1, k + 1) if j in F and f[j][0] == f[k][0] and f[j] != f[k]]
        if not (moitie and voisins) or abs(moitie[0] - k) == 1:
            continue
        l = moitie + voisins; qui = dict(zip(l, alea.sample([j for j in F if f[j] != f[k] and abs(j - k) > 1], len(l)) if alea else l))
        for a in [[pg] for pg in F[k]] if stricte else [F[k]]:
            c = dos(a[0]); m, v = ([b for j in q for b in F[qui[j]] if not stricte or dos(b) != c]
                                   for q in (moitie, [j for j in voisins if not stricte or (j > k) == (c == "v")]))
            if m and v:
                r.append((a, m, v, F[k]))
    return r


# ---------------------------------------------------------------- la balance

def compter(P, n):
    """Les morceaux de n signes, dans les mots de trois signes ou plus : par page, par place, puis par feuille pliée et par place."""
    c, places, T, D = {}, {}, defaultdict(Counter), defaultdict(lambda: defaultdict(Counter))
    for pg in P.values():
        c[id(pg)], places[id(pg)] = Counter(), Counter()
        for x in pg:
            m = Counter(m for w in x["mots"] if len(w) > 2 for m in A.morceaux(w, n)); o = x["place"]
            c[id(pg)].update(m); places[id(pg)][o] += sum(m.values()); T[o].update(m); D[x["feuille"]][o].update(m)
    return c, places, T, D, sum(T.values(), Counter())


def peser(compte, U, p):
    """Par feuille pliée : ressemblance vue et attendue avec l'autre moitié, vue et attendue avec les voisins, vue et attendue avec l'autre face, puis le
    nombre de pesées."""
    c, places, T, D, tout = compte; somme = lambda d: {o: sum(v.values()) for o, v in d.items()}
    N, ND = somme(T), {f: somme(d) for f, d in D.items()}; deja, S = {}, defaultdict(lambda: [0.0] * 6 + [0])

    def commun(a, y, cle):
        """Ce que la page a partage avec la liste de morceaux y."""
        if (id(a), cle) not in deja:
            deja[id(a), cle] = sum(k * y[m] * tout[m] ** -p for m, k in c[id(a)].items() if m in y)
        return deja[id(a), cle]

    def paire(a, b):
        """Vu, attendu, et le nombre de morceaux de la page compagne."""
        f = {a[0]["feuille"], b[0]["feuille"]}; loin = 0                     # le repère : les mêmes places que dans b, sur toutes les autres feuilles
        for o, k in places[id(b)].items():
            if k:
                loin += k * (commun(a, T[o], o) - sum(commun(a, D[g][o], (g, o)) for g in f)) / (N[o] - sum(ND[g].get(o, 0) for g in f))
        return commun(a, c[id(b)], id(b)), loin, sum(c[id(b)].values())

    for a, *compagnes in U:
        s = [[sum(z) for z in zip((0, 0, 0), *(paire(x, b) for x in a for b in l if x is not b))] for l in compagnes]
        if s[0][2] and s[1][2]:
            h = s[0][2] * s[1][2] / (s[0][2] + s[1][2]); t = S[a[0][0]["feuille"]]; t[6] += 1
            for i, (vu, loin, m) in enumerate(s):                            # tout est ramené au même nombre de morceaux
                if m:
                    t[2 * i] += h * vu / m; t[2 * i + 1] += h * loin / m
    return dict(S)


def reunir(SS):
    """Des groupes réunis : chacun compte selon son nombre de pesées."""
    r = {}
    for g, S in SS.items():
        k = sum(t[6] for t in S.values()) / sum(t[1] + t[3] for t in S.values())
        r.update({(g, f): [k * x for x in t[:6]] + [t[6]] for f, t in S.items()})
    return r


def marge(f, S):
    """f appliquée aux totaux, et sa marge à 95 % : on retire une feuille pliée à la fois."""
    T = [sum(t[i] for t in S.values()) for i in range(7)]; J = [f([a - b for a, b in zip(T, t)]) for t in S.values()]; n = len(J); m = sum(J) / n
    return f(T), A.T95[n - 1] * math.sqrt((n - 1) / n * sum((j - m) ** 2 for j in J))


def juger(S):
    """S : pour chaque cadran, les sommes par feuille. Chaque nombre est suivi de sa marge."""
    P = S["principal"]; plus = lambda t, i: t[i] / t[i + 1] - 1; trois = lambda x, d: [math.exp(v) for v in (x, x - d, x + d)]
    seul = [trois(*marge(lambda t: math.log(t[i] / t[i + 1]), P)) for i in (0, 2, 4)]
    r = {c: trois(*marge(lambda t: math.log(t[0] * t[3] / (t[1] * t[2])), S[c])) for c in CADRANS}
    p, d = marge(lambda t: plus(t, 0) - plus(t, 4) / 2, P)
    return {"pesées": sum(t[6] for t in P.values()), "feuilles": len(P), "autre moitié": seul[0], "voisins": seul[1], "autre face": seul[2],
            "rapport": r["principal"], "pli": [p, d], **dict(zip(QUESTIONS, (r["principal"][1] > 1, r["principal"][2] < 1, p > d, p < -d))),
            "part qui passe le pli": list(marge(lambda t: plus(t, 0) / plus(t, 4), P)) if seul[2][1] > 1 else None,
            "cadran des mots": r["mots"], "cadran des habitudes": r["habitudes"]}


def reponse(*J):
    """La réponse commune à toutes les lectures."""
    feuille, livre, passe, _ = (all(j[q] for j in J) for q in QUESTIONS)
    return "feuille par feuille" if feuille and passe else "la feuille l'emporte" if feuille else "cahier assemblé" if livre else "indécis"


def tout_peser(D, alea=None):
    """D : par groupe, ses pages."""
    F = {g: feuillets(P) for g, P in D.items()}; U = {s: {g: unites(F[g], s, alea) for g in D} for s in (False, True)}
    C = {(g, n): compter(P, n) for g, P in D.items() for n in (2, 3)}; r = {}
    S = {s: {c: {g: peser(C[g, n], U[s][g], p) for g in D} for c, (n, p) in CADRANS.items()} for s in U}
    for nom, l in [*GROUPES.items(), (STRICTE, tuple(D))]:
        r[nom] = juger({c: reunir({g: S[nom == STRICTE][c][g] for g in l}) for c in CADRANS})
    return r


# ---------------------------------------------------------------- les façons d'écrire

ALLURES = {"moyenne": (.8, .95), "lente": (.95, .98), "rapide": (.65, .9)}   # ce qui reste des habitudes à la page suivante : avec plantes, sans plante
COMMUN = {("1", "H"): .147, ("2", "H"): .15, ("3", "S"): .123, ("2", "B"): .05}  # force commune au recto et au verso, réglée sur le manuscrit
PROPRE = {"H": .54, "S": .05, "B": .05}                                      # force propre à chaque page, en part de la précédente (étude 179)
FEUILLE, LIVRET, PLAT, CAHIER = "feuille par feuille", "feuille par feuille, en livret", "feuille par feuille, à plat", "cahier assemblé"
SUITE, MELANGE, DISPERSE = LIVRET + ", dans l'ordre du livre", "cahier assemblé, puis feuilles mélangées", "cahiers assemblés, puis feuilles dispersées"
FACONS = [(FEUILLE, None), *((f, a) for f in (LIVRET, CAHIER) for a in ALLURES), (SUITE, "moyenne"), (PLAT, "moyenne"), (MELANGE, "moyenne"),
          (DISPERSE, "moyenne"), (DISPERSE, "lente"), ("feuillet par feuillet", None), ("un style par cahier", None),
          ("habitudes fixes", None)]
BATTUS, FAUX = "mots du manuscrit, battus", "faux compagnons"


def ordre(F, facon, alea):
    """Les pages dans l'ordre où elles sont écrites."""
    Q = defaultdict(list)
    for k in sorted(F):
        Q[F[k][0][0]["feuille"]].append(k)
    q = list(Q); suite = lambda *l: [pg for k in l for pg in F[k]]
    if facon == CAHIER:
        return suite(*sorted(F))
    if facon in (LIVRET, SUITE, PLAT):
        if facon != SUITE:
            alea.shuffle(q)
        l = [suite(*Q[f]) for f in q]                                        # à plat : le dehors de la feuille, puis le dedans
        return [pg for x in l for pg in ((x[0], x[3], x[1], x[2]) if facon == PLAT and len(x) == 4 else x)]
    if facon == DISPERSE:
        alea.shuffle(q); C = [q[i:i + 4] for i in range(0, len(q), 4)]
    else:
        C = [[f for f in q if f[0] == c] for c in sorted({f[0] for f in q})]
        for l in C:
            alea.shuffle(l)
    return [pg for l in C for pg in suite(*[Q[f][0] for f in l], *[Q[f][1] for f in reversed(l) if len(Q[f]) > 1])]


def main_inventee(P, g, main, facon, allure, alea):
    """Une main imaginaire dans les pages du groupe g. Son goût pour chaque signe a une part propre à la page et une part qui suit la façon d'écrire,
    réglée pour que recto et verso se ressemblent, en moyenne, comme dans le manuscrit."""
    F = feuillets(P); signes = sorted({a for s, _ in main.c.values() for a in s}); tirer = lambda: A.gouts(alea, 1, signes)
    v = COMMUN[g]; propre = v * PROPRE[g[1]]; z, sait = {}, lambda pg, i: pg[0]["page"][:-1] if i else pg[0]["feuille"]
    if allure:                                                               # les habitudes glissent d'une page à la suivante, dans l'ordre d'écriture
        o = ordre(F, facon, alea); r = ALLURES[allure][g[1] != "H"]; e = tirer(); loin, pres = [], []
        for i, a in enumerate(o):
            z[id(a)] = e = {s: r * e[s] + (1 - r * r) ** .5 * x for s, x in tirer().items()} if i else e
            for j, b in enumerate(o[:i]):
                (loin if sait(a, 0) != sait(b, 0) else pres if sait(a, 1) == sait(b, 1) else []).append(r ** (i - j))
        v /= sum(pres) / len(pres) - sum(loin) / len(loin); propre = max(0, propre - v * (1 - r))
    elif facon != "habitudes fixes":
        e = defaultdict(tirer); z = {id(pg): e[pg[0]["feuille"][0] if "cahier" in facon else sait(pg, "feuillet" in facon)] for l in F.values() for pg in l}
    r = {}
    for q, pg in P.items():
        u, y = tirer(), z.get(id(pg)) or tirer(); s = (0, 0) if facon == "habitudes fixes" else (propre ** .5, v ** .5)
        r[q] = [dict(x, mots=[A.un_mot(main, h, alea) for _ in x["ok"]]) for h in [{a: math.exp(s[0] * u[a] + s[1] * y[a]) for a in signes}] for x in pg]
    return r


def verser(P, E, facon, alea):
    """Un livre connu, versé page après page dans l'ordre d'écriture. Il commence à un chapitre tiré au sort."""
    o = ordre(feuillets(P), facon, alea); vus = {id(pg) for pg in o}; o += [pg for pg in P.values() if id(pg) not in vus]
    i = alea.randrange(len(E)); T = [w for e in E[i:] + E[:i] for w in e]; pos, r = 0, {}
    for pg in o:
        r[pg[0]["page"]] = l = []
        for x in pg:
            l.append(dict(x, mots=[T[(pos + j) % len(T)] for j in x["ok"]])); pos += x["n"]
    return r


_D = {}


def preparer(dossier):
    _D["livres"] = A.livres_connus(dossier)[0]; _D["pages"] = {n: B.pages(n) for n in R.FICHIERS}
    _D["mains"] = {g: I.Main([w for pg in P.values() for x in pg for w in x["mots"]]) for g, P in _D["pages"]["ZL"].items()}


def essai(t):
    quoi, comment, _ = t; D, Z = {}, _D["pages"][comment if quoi == FAUX else "ZL"]; alea = random.Random("%d %s" % (GRAINE, t))
    for g, P in Z.items():
        D[g] = P if quoi == FAUX else dict(zip(P, B.battre([], list(P.values()), alea))) if quoi == BATTUS else \
            verser(P, _D["livres"][quoi], comment, alea) if quoi in _D["livres"] else main_inventee(P, g, _D["mains"][g], quoi, comment, alea)
    return t, tout_peser(D, alea if quoi == FAUX else None)


def resume(l):
    moyenne = lambda f: sum(map(f, l)) / len(l); part = sorted(j["part qui passe le pli"][0] for j in l if j["part qui passe le pli"])
    milieu = math.exp(moyenne(lambda j: math.log(j["rapport"][0])))          # une marge à 95 % doit le manquer une fois sur vingt
    return {"réponses, sur %d" % len(l): dict(Counter(map(reponse, l)).most_common()), **{q: sum(j[q] for j in l) for q in QUESTIONS},
            **{k: moyenne(lambda j: j[k][0]) for k in ("autre moitié", "voisins", "autre face", "rapport", "cadran des mots", "cadran des habitudes")},
            "part qui passe le pli, médiane": part[len(part) // 2] if len(part) * 2 > len(l) else None,
            "marges qui manquent le rapport moyen": sum(not j["rapport"][1] <= milieu <= j["rapport"][2] for j in l)}


def essais(dossier):
    noms = list(A.livres_connus(dossier)[0]); v = defaultdict(dict)
    T = FACONS + [(n, o) for n in noms for o in (LIVRET, CAHIER)] + [(BATTUS, None)] + [(FAUX, n) for n in R.FICHIERS]
    T = [(q, c, k) for q, c in T for k in range(LIVRES)]
    with Pool(initializer=preparer, initargs=(dossier,)) as p:
        for (q, c, k), j in p.imap(essai, T, chunksize=4):
            v[q + (" · " + c if q in noms + [FAUX] else ", allure " + c if c else "")][k] = j
    return A.arrondi({g: {n: resume([j[g] for j in l.values()]) for n, l in v.items()} for g in [*GROUPES, STRICTE]})


# ---------------------------------------------------------------- le manuscrit

def epreuve():
    r = {n: tout_peser(B.pages(n)) for n in R.FICHIERS}
    r["réponses"] = {g: reponse(*(r[n][g] for n in R.FICHIERS)) for g in r["ZL"]}
    return A.arrondi(r)


if __name__ == "__main__":
    ou = sys.argv[sys.argv.index("--recueils") + 1] if "--recueils" in sys.argv else None
    fichier, r = ("ESSAIS.json", essais(ou)) if "--essais" in sys.argv else ("RESULTAT.json", epreuve())
    with open(os.path.join(ICI, fichier), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")
    print(json.dumps(r.get("réponses", "ESSAIS.json écrit"), ensure_ascii=False, indent=1))

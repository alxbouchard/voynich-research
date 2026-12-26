#!/usr/bin/env python3
"""Étude 179 · Les lignes proches se ressemblent. Et quand on tourne la feuille ?

    python3 -B page_tournee.py --essais --recueils DOSSIER    pages coupées, faux feuillets, livres connus, fausses mains : écrit ESSAIS.json,
                                                              sans comparer un recto à son verso
    python3 -B page_tournee.py                                les vrais feuillets : écrit RESULTAT.json

LA BALANCE (étude 178) : on lit le recto jusqu'en bas, puis le verso. On prend une ligne, puis une ligne plus haut et une ligne plus bas, à la même
distance. Une seule des deux est sur la même face. Laquelle lui ressemble le plus ?
LA RESSEMBLANCE : les paires de signes que deux lignes ont en commun. Une paire rare compte un peu plus : chacune pèse un sur la racine de sa fréquence.
LE REPÈRE : les lignes des autres feuilles pliées. Même scribe, même sorte de page, même place dans le paragraphe, même hauteur dans la page. Autant = 1.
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


A = module("paragraphe", "2026-12-25-paragraphe")                            # étude 178 : la balance, les livres connus
I, R = A.I, A.R                                                              # étude 177 : la main inventée ; étude 163 : le lecteur

GRAINE, LIVRES = 179, 40
CADRANS = {"principal": (2, .5), "mots": (3, 1), "habitudes": (2, 0)}         # longueur des morceaux ; un morceau pèse 1 / fréquence puissance p
GROUPES = {"plantes": (("1", "H"), ("2", "H")), "sans plante": (("3", "S"), ("2", "B"))}               # (scribe, sorte de page) : S étoiles, B bains
NOMS = {("1", "H"): "scribe 1, plantes", ("2", "H"): "scribe 2, plantes", ("3", "S"): "scribe 3, étoiles", ("2", "B"): "scribe 2, bains"}
QUESTIONS = "la page compte", "plus de la moitié passe", "plus de la moitié s'arrête", "les mots changent", "les habitudes changent"
HAUTEURS, ASSEZ = 8, 5                                                       # huit hauteurs dans la page ; au moins cinq lignes de repère, sinon rien


# ---------------------------------------------------------------- les pages et les feuillets

def pages(nom):
    """Par groupe, les pages écrites par ce seul scribe, avec leurs lignes. La sorte de page est celle de l'en-tête ($I)."""
    with open(os.path.join(RACINE, R.FICHIERS[nom]), encoding="utf-8") as f:
        sorte = dict(re.findall(r"^<(f[^.>]+)>\s*<!.*?\$I=(\w)", f.read(), re.M))
    L = R.lire(nom); mains = defaultdict(set); r = {g: {} for g in NOMS}
    for x in L:
        mains[x["page"]].add(x["main"])
    for pg in A.pages([x for x in L if len(mains[x["page"]]) == 1]):
        p = pg[0]["page"]; g = min(mains[p]), sorte.get(p)
        if g in r:
            r[g][p] = pg
            for i, x in enumerate(pg):
                x["classe"] = x["place"], (2 * i + 1) * HAUTEURS // (2 * len(pg))
    return r


def feuillets(P):
    """Les couples (recto, verso) du groupe, puis ses pages seules, qui ne servent que de repère."""
    F = [(P[f + "r"], P[f + "v"]) for f in (p[:-1] for p in P if re.fullmatch(r"f\d+r", p)) if f + "v" in P]
    dedans = {pg[0]["page"] for c in F for pg in c}
    return F, [pg for p, pg in P.items() if p not in dedans]


def coupees(P, paragraphe=False):
    """Repère du « elle passe » : chaque page d'au moins six lignes est coupée en deux, comme si l'on avait tourné la feuille. Au milieu, ou bien au
    début de paragraphe le plus proche du milieu, avec au moins deux lignes de chaque côté."""
    r = []
    for pg in P.values():
        k = min((i for i in range(2, len(pg) - 1) if pg[i]["debut"] or not paragraphe), key=lambda i: abs(i - len(pg) // 2), default=0)
        if k and len(pg) >= 6:
            r.append((pg[:k], pg[k:]))
    return r


def faux_feuillets(F, alea):
    """Repère du « elle s'arrête » : chaque recto reçoit le verso d'une autre feuille pliée."""
    r, v = [c[0] for c in F], [c[1] for c in F]; f = lambda pg: pg[0]["feuille"]
    alea.shuffle(v)
    for i in range(len(r)):
        if f(r[i]) == f(v[i]):
            j = alea.choice([j for j in range(len(r)) if f(r[i]) != f(v[j]) and f(r[j]) != f(v[i])]); v[i], v[j] = v[j], v[i]
    return list(zip(r, v))


# ---------------------------------------------------------------- la balance

def peser(couples, repere, n, p):
    """Par feuille pliée : ressemblance avec la ligne de la même face, ce que donneraient des lignes d'autres feuilles, les deux mêmes nombres pour la ligne
    de l'autre face, et le nombre de pesées. Mots de trois signes ou plus."""
    G, c, K = {}, Counter(), defaultdict(Counter); T = defaultdict(Counter); F = defaultdict(lambda: defaultdict(Counter))
    for pg in repere:
        for x in pg:
            m = G[id(x)] = Counter(m for w in x["mots"] if len(w) > 2 for m in A.morceaux(w, n)); k, f = x["classe"], x["feuille"]
            c.update(m); T[k].update(m); F[f][k].update(m); K[k][f] += bool(m)
    N = {k: sum(v.values()) for k, v in T.items()}; NF = {f: {k: sum(v.values()) for k, v in d.items()} for f, d in F.items()}
    S = defaultdict(lambda: [0.0] * 4 + [0])
    for a, b in couples:
        l, bord, siennes, t = a + b, len(a), {a[0]["feuille"], b[0]["feuille"]}, S[a[0]["feuille"]]
        g = [G[id(x)] for x in l]; U = [[(m, k / c[m] ** p) for m, k in x.items()] for x in g]; vu = {}
        q = [sum(m.values()) * (sum(v for f, v in K[x["classe"]].items() if f not in siennes) >= ASSEZ) for x, m in zip(l, g)]
        ailleurs = {k: {m: (T[k][m] - sum(F[f][k][m] for f in siennes)) / (N[k] - sum(NF[f].get(k, 0) for f in siennes)) for m in set().union(*g)}
                    for k in {x["classe"] for x, z in zip(l, q) if z}}       # la part de chaque morceau, à chaque place, sur les autres feuilles
        for i in range(len(l)):
            cote = lambda j: (j < bord) == (i < bord)                        # la même face ?
            deux = [(i - d, i + d) if cote(i - d) else (i + d, i - d) for d in range(1, min(i, len(l) - 1 - i) + 1)
                    if cote(i - d) != cote(i + d) and g[i] and q[i - d] * q[i + d]]
            loin = {k: sum(v * ailleurs[k][m] for m, v in U[i]) for k in {l[j]["classe"] for ab in deux for j in ab}}
            for s, o in deux:
                for j in (s, o):
                    if (i, j) not in vu:
                        vu[i, j] = vu[j, i] = sum(v * g[j][m] for m, v in U[i])
                z = q[s] + q[o]; t[0] += vu[i, s] * q[o] / z; t[1] += q[s] * q[o] / z * loin[l[s]["classe"]]
                t[2] += vu[i, o] * q[s] / z; t[3] += q[s] * q[o] / z * loin[l[o]["classe"]]; t[4] += 1
    return dict(S)


def juger(S):
    """S : pour chaque cadran, les pesées par feuille. Chaque nombre a sa marge à 95 %, trouvée en retirant une feuille pliée à la fois."""
    P = S["principal"]; t = [sum(x[i] for x in P.values()) for i in range(5)]; plus = lambda t, i: t[i] / t[i + 1] - 1; R3 = {}
    for c in CADRANS:
        r, d = A.sans_une(A.rapport, S[c]); R3[c] = [math.exp(v) for v in (r, r - d, r + d)]
    p, dp = A.sans_une(lambda t: plus(t, 2) - plus(t, 0) / 2, P); a, da = A.sans_une(lambda t: math.log(t[0] / t[1]), P)
    part = list(A.sans_une(lambda t: 1 - plus(t, 2) / plus(t, 0), P)) if a > da else None                    # sans ressemblance sûre, pas de part
    return {"pesées": t[4], "feuilles": sum(x[4] > 0 for x in P.values()), "même face": t[0] / t[1], "autre face": t[2] / t[3],
            "rapport": R3["principal"], "moitié": [p, dp], "part qui s'arrête": part,
            "la page compte": R3["principal"][1] > 1, "plus de la moitié passe": p > dp, "plus de la moitié s'arrête": p < -dp,
            **{"cadran des " + c: R3[c] for c in ("mots", "habitudes")}, **{"les %s changent" % c: R3[c][1] > 1 for c in ("mots", "habitudes")}}


def reponse(*J):
    """La réponse commune à toutes les lectures."""
    compte, passe, arrete, mots, habitudes = (all(j[q] for j in J) for q in QUESTIONS)
    return {"réponse": "elle s'arrête" if compte and arrete else "elle baisse" if compte else "elle passe" if passe else "indécis",
            "les mots changent": mots, "les habitudes changent": habitudes}


def comparer(*J):
    """S'arrête-t-il une plus grande part de la ressemblance avec les plantes ? J : pour chaque lecture, (plantes, sans plante)."""
    p = [(a["part qui s'arrête"], b["part qui s'arrête"]) for a, b in J]
    if None in (x for c in p for x in c):
        return "rien à comparer", []
    d = [[a[0] - b[0], math.hypot(a[1], b[1])] for a, b in p]
    return "plus grande avec les plantes" if all(x > m for x, m in d) else "plus petite avec les plantes" if all(x < -m for x, m in d) else \
        "pas de différence sûre", d


def tout_peser(D):
    """D : par groupe, (couples de faces, pages du repère)."""
    S = {c: {g: peser(F, P, *CADRANS[c]) for g, (F, P) in D.items()} for c in CADRANS}
    r = {nom: juger({c: A.ensemble({g: S[c][g] for g in l}) for c in S}) for nom, l in GROUPES.items()}
    return {**r, **{NOMS[g]: juger({c: S[c][g] for c in S}) for g in D}}


# ---------------------------------------------------------------- livres connus et faux livres

def verser(F, S, E, suit, alea):
    """Un livre connu dans les feuillets du scribe. « suit » : chaque page commence un nouveau chapitre ; sinon le texte coule sans s'en occuper."""
    e = alea.randrange(len(E)); pos = 0 if suit else alea.randrange(len(E[e])); r = []
    for pg in [pg for c in F for pg in c] + S:
        if suit and pos:
            e, pos = (e + 1) % len(E), 0
        l = []
        for x in pg:
            t = []
            for _ in range(x["n"]):
                while pos >= len(E[e]):
                    e, pos = (e + 1) % len(E), 0
                t.append(E[e][pos]); pos += 1
            l.append(dict(x, mots=[t[j] for j in x["ok"]]))
        r.append(l)
    return r


def battre(F, S, alea):
    """Les vrais mots du scribe changent de page au hasard, mais gardent leur place dans la page, dans le paragraphe et dans la ligne."""
    P = [pg for c in F for pg in c] + S; pots = defaultdict(list); ou = lambda x, j: (x["classe"], (j == 1) - (j == x["n"] - 2))
    for x in (x for pg in P for x in pg):
        for j, w in zip(x["ok"], x["mots"]):
            pots[ou(x, j)].append(w)
    for l in pots.values():
        alea.shuffle(l)
    return [[dict(x, mots=[pots[ou(x, j)].pop() for j in x["ok"]]) for x in pg] for pg in P]


def faux(F, S, main, sorte, force, alea):
    """Les goûts de la main pour chaque signe changent d'un coup à chaque page, à chaque feuillet, moitié-moitié, ou peu à peu, ligne après ligne.
    « du haut en bas » : ils glissent, de la même façon sur chaque page. « recopie » : goûts fixes, mais 15 mots sur 100 sont repris plus haut."""
    signes = sorted({a for s, _ in main.c.values() for a in s}); gouts = lambda: A.gouts(alea, force, signes); pente, r = gouts(), []
    for faces in [list(c) for c in F] + [[pg] for pg in S]:
        lent, feuille, avant = gouts(), gouts(), []
        for pg in faces:
            net, l = gouts(), []
            for i, x in enumerate(pg):
                lent = {a: .9 * lent[a] + .19 ** .5 * v for a, v in gouts().items()}; h = ((i + .5) / len(pg) - .5) * 12 ** .5
                z = net if sorte == "à chaque page" else feuille if sorte == "à chaque feuillet" else lent if sorte == "peu à peu" else \
                    {a: (net[a] + feuille[a]) * .5 ** .5 for a in signes} if sorte == "moitié page, moitié feuillet" else \
                    {a: v * h for a, v in pente.items()} if sorte == "du haut en bas" else {}
                g = {a: math.exp(v) for a, v in z.items()}; t = []; vu = l if sorte == "recopie sur la page" else (avant + l)[-A.LOIN:]
                for _ in range(x["n"]):
                    c = [w for y in vu for w in y["tout"]] + t if sorte.startswith("recopie") else 0
                    t.append(alea.choice(c) if c and alea.random() < .15 else A.un_mot(main, g, alea))
                l.append(dict(x, tout=t, mots=[t[j] for j in x["ok"]]))
            avant += l; r.append(l)
    return r


BATTUS = "mots du manuscrit, battus"
FAUX = [(BATTUS, 1), ("à chaque page", 1), ("à chaque page", .7), ("moitié page, moitié feuillet", 1), ("à chaque feuillet", 1), ("peu à peu", 1),
        ("du haut en bas", 1), ("recopie sur la page", 1), ("recopie des huit dernières lignes", 1)]
PAIRES = [("à chaque page",) * 2, ("moitié page, moitié feuillet",) * 2, ("à chaque feuillet",) * 2, ("à chaque page", "à chaque feuillet"),
          ("à chaque page", "moitié page, moitié feuillet"), ("moitié page, moitié feuillet", "à chaque feuillet")]
_D = {}


def preparer(dossier):
    _D["livres"] = A.livres_connus(dossier)[0]; _D["pages"] = {n: pages(n) for n in R.FICHIERS}
    _D["mains"] = {g: I.Main([w for pg in P.values() for x in pg for w in x["mots"]]) for g, P in _D["pages"]["ZL"].items()}


def essai(t):
    quoi, comment, k = t; D = {}; Z = _D["pages"][comment if quoi == "faux feuillets" else "ZL"]
    for g, P in Z.items():
        alea = random.Random("%d %s %s" % (GRAINE, t, g)); F, S = feuillets(P)
        if quoi == "faux feuillets":
            D[g] = faux_feuillets(F, alea), list(P.values()); continue
        r = verser(F, S, _D["livres"][quoi], comment, alea) if quoi in _D["livres"] else battre(F, S, alea) if quoi == BATTUS else \
            faux(F, S, _D["mains"][g], quoi, A.ELAN[g[0]] * comment, alea)
        D[g] = list(zip(r[:2 * len(F):2], r[1:2 * len(F):2])), r
    return t, tout_peser(D)


def resume(l):
    c = Counter(reponse(j)["réponse"] for j in l); part = [j["part qui s'arrête"][0] for j in l if j["part qui s'arrête"]]
    return {"réponses, sur %d" % len(l): dict(c.most_common()), **{q: sum(j[q] for j in l) for q in QUESTIONS[3:]},
            **{k: sum(j[k] for j in l) / len(l) for k in ("même face", "autre face")},
            **{k: sum(j[k][0] for j in l) / len(l) for k in ("rapport", "cadran des mots", "cadran des habitudes")},
            "part qui s'arrête, médiane": sorted(part)[len(part) // 2] if len(part) * 2 > len(l) else None}


def essais(dossier):
    noms = list(A.livres_connus(dossier)[0]); v, r = defaultdict(dict), {"repères": {}}
    T = [(q, c, k) for q, c in [("faux feuillets", n) for n in R.FICHIERS] + [(n, s) for s in (True, False) for n in noms] + FAUX for k in range(LIVRES)]
    with Pool(initializer=preparer, initargs=(dossier,)) as p:
        for (q, c, k), j in p.imap(essai, T, chunksize=4):
            v[(q, c) if q == "faux feuillets" else q + {True: ", un chapitre par page", False: ", sans suivre les pages"}[c] if q in noms else
              q + (", plus faible" if c < 1 else "")][k] = j
    for nom in R.FICHIERS:
        P = pages(nom); l = v.pop(("faux feuillets", nom)); r["repères"][nom] = {
            **{q: tout_peser({g: (coupees(p, s), list(p.values())) for g, p in P.items()})
               for q, s in (("pages coupées au milieu", False), ("pages coupées à un paragraphe", True))},
            "faux feuillets": {q: resume([j[q] for j in l.values()]) for q in l[0]}}
    for q in GROUPES:
        r[q] = {n: resume([j[q] for j in l.values()]) for n, l in v.items()}
    deux = lambda a, b, k: comparer((v[a][k]["plantes"], v[b][k]["sans plante"]))[0]
    r["la part qui s'arrête, avec / sans plante"] = {a + " / " + b: dict(Counter(deux(a, b, k) for k in v[a]).most_common()) for a, b in PAIRES}
    return A.arrondi(r)


# ---------------------------------------------------------------- le manuscrit

def epreuve():
    r = {n: tout_peser({g: (feuillets(P)[0], list(P.values())) for g, P in pages(n).items()}) for n in R.FICHIERS}
    d, n = comparer(*((r[n]["plantes"], r[n]["sans plante"]) for n in R.FICHIERS))
    r["réponses"] = {q: reponse(*(r[n][q] for n in R.FICHIERS)) for q in r["ZL"]}
    r["la part qui s'arrête, avec ou sans plante"] = {"réponse": d, **dict(zip(R.FICHIERS, n))}
    return A.arrondi(r)


if __name__ == "__main__":
    ou = sys.argv[sys.argv.index("--recueils") + 1] if "--recueils" in sys.argv else None
    fichier, r = ("ESSAIS.json", essais(ou)) if "--essais" in sys.argv else ("RESULTAT.json", epreuve())
    with open(os.path.join(ICI, fichier), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")
    print(json.dumps(r.get("réponses", "ESSAIS.json écrit"), ensure_ascii=False, indent=1))

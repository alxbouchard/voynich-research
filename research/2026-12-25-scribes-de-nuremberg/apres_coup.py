#!/usr/bin/env python3
"""Étude 169, comptes AJOUTÉS APRÈS le résultat. Ils éclairent la réponse, ils ne décident rien.

    python3 -B apres_coup.py labels.zip                 écrit APRES_COUP.json
    python3 -B apres_coup.py --verifier labels.zip      recompte et compare, sans rien écrire

Livres 3, 4 et 5 de Nuremberg, version S, avec les fonctions de epreuve.py. Bibliothèque standard, aucun réseau.
"""
import json, os, random, statistics, sys
from collections import Counter, defaultdict
from multiprocessing import Pool, get_context

import epreuve as E
import nuremberg as N
import recompte as R2

TIRAGES, PAIRES, FORMULE = 2000, ("toutes", "jamais vues"), {"als", "vns", "rats"}
HASARD = lambda z: 100 * z[0] / z[1] - 50                 # réussites pour 100 essais, en plus des 50 du hasard
FAVORI = lambda z: 100 * (z[0] / z[1] - z[2] / z[3])      # part des signes favoris à la place, moins leur part ailleurs
MESURES = {"ferme": HASARD, "favori premiere": FAVORI, "premiere": HASARD}


def reponses(X):
    """X : {nom: lignes}. Les réponses et les effets des scribes, puis des six réunis, pour chacun de ces textes."""
    R, B = E.limites(), E.lancer(X, E.FERMES, bureau=True)
    return {n: dict(réponses=E.verdicts(B[n], R), effets={m: {k: b["mesures"].get(k) for k in E.REGLES.values()} for m, b in B[n].items()},
                    lignes={m: b["lignes"] for m, b in B[n].items()}) for n in X}


def w_pour_vv(X):
    """« vv » et « w » sont deux façons d'écrire la même lettre : on les réunit."""
    def f(m):
        r = []
        for c in m:
            if c == "v" and r and r[-1] == "v":
                r[-1] = "w"
            else:
                r.append(c)
        return tuple(r)
    return [dict(L, mots=[m and f(m) for m in L["mots"]]) for L in X]


_X = {}


def charger(X):
    _X.update(X)


def raccords(X):
    """Comme E.couples, avec les mots entiers : règle, ligne, rang, un mot, le suivant."""
    for L in X:
        for i, sur in enumerate(L["sur"]):
            if sur and L["mots"][i] and L["mots"][i + 1]:
                yield "règle 2", L, i, L["mots"][i], L["mots"][i + 1]
    for A, B in zip(X, X[1:]):
        if A["retour"] and B["suite"] and A["net1"] and B["net0"] and A["mots"][-1] and B["mots"][0]:
            yield "règle 3", A, len(A["mots"]) - 1, A["mots"][-1], B["mots"][0]


def liens(a):
    """Règles 2 et 3 sur toutes les paires de mots, puis sur les seules qui ne sont pas dans les lignes apprises.
    Par vue : [réussites, essais, essais impossibles à départager]."""
    texte, scribe = a
    X = _X[texte]
    moi, T = [L for L in X if L["main"] == scribe], E.autres(X, scribe)
    if not moi or not T:
        return a, {}
    tirages = [T] if len(T) <= E.APPRIS else [E.tirer(T, E.GRAINE + k) for k in range(E.TIRAGES_APPRIS)]
    J, U = list(raccords(moi)), {(r, q): defaultdict(lambda: [0.0] * 3) for r in ("règle 2", "règle 3") for q in PAIRES}
    for t in tirages:
        c, A, B, n = E.apprendre(t)["lien"]
        s = lambda x, y: E.math.log2((c[x, y] + 1) / (A[x] * B[y] / n + 1))
        vues = {(u, v) for r, _, _, u, v in raccords(t) if r == "règle 2"}
        for q in PAIRES:
            attente = {}
            for r, L, i, u, v in J:
                if q == "jamais vues" and (u, v) in vues:
                    continue
                x, a1, b1 = attente.get((r, L["page"]), (None, 0, 0))
                if x is None:
                    attente[r, L["page"]] = ((id(L), i), u[-1], v[0])
                elif x != (id(L), i - 1):
                    del attente[r, L["page"]]
                    x, a2, b2 = U[r, q][L["unite"]], u[-1], v[0]
                    x[0] += E.gagne(s(a1, b1) + s(a2, b2), s(a1, b2) + s(a2, b1)) / len(tirages)
                    x[1] += 1 / len(tirages); x[2] += (a1 == a2 or b1 == b2) / len(tirages)
    return a, {" ".join(k): dict(v) for k, v in U.items()}


def marge(U, f=HASARD):
    """L'effet, et l'intervalle à 95 % quand on retire au sort des vues entières."""
    V, r = [U[u] for u in sorted(U)], random.Random(E.GRAINE)
    g = lambda Z: f([sum(c) for c in zip(*Z)])
    s = sorted(g(r.choices(V, k=len(V))) for _ in range(TIRAGES))
    return dict(effet=round(g(V), 1), ic95=[round(s[int(.025 * TIRAGES)], 1), round(s[int(.975 * TIRAGES)], 1)])


def reunis(D):
    """Les comptes de plusieurs scribes, ajoutés vue par vue."""
    B = {}
    for U in D:
        for u, x in U.items():
            B[u] = [a + b for a, b in zip(B[u], x)] if u in B else list(x)
    return B


def lien(U):
    """Effet, intervalle, et ce que deviennent les paires impossibles à départager (même fin, ou même début) : elles comptent pour moitié."""
    b, (x, n, z) = marge(U), [sum(c) for c in zip(*U.values())]
    return dict(b, essais=round(n), indécidables=round(100 * z / n), sans_elles=round(100 * (x - z / 2) / (n - z), 1))


def variantes(T, S, L):
    """Le même texte, privé d'une chose à la fois."""
    nu = lambda w: "".join(c for c in E.N.unicodedata.normalize("NFD", "".join(w)) if not E.N.unicodedata.combining(c)).lower().replace("ſ", "s")
    f = lambda X, g: [dict(l, mots=[w and (g(w) or None) for w in l["mots"]]) for l in X]
    bas, sans = lambda w: tuple(c if c == "*" else c.lower() for c in w), lambda w: () if nu(w) in FORMULE else w
    s_long = N.FORMES.pop("ſ"); L2 = N.lignes(T, "L"); N.FORMES["ſ"] = s_long
    return {"S": S, "S sans majuscules": f(S, bas), "S sans abréviations": f(S, lambda w: tuple(c for c in w if c != "*")),
            "S sans majuscules ni abréviations": f(S, lambda w: tuple(c.lower() for c in w if c != "*")), "S sans als, vns, rats": f(S, sans),
            "S sans als, vns, rats ni majuscules": f(f(S, sans), bas), "L": L, "L, les deux formes de s gardées": L2,
            "S sans les mots de 3 signes ou moins": f(S, lambda w: w if len(w) > 3 else ())}


def compter(a):
    """Règles 5 et 8 : les comptes d'un scribe, par vue. On apprend une seule fois, sur toutes les lignes des autres, donc sans tirage au sort."""
    U, _ = E.essayer(_X[a[0]], a[1], tout=True)
    return a, {k: {u: x[k] for u, x in U.items()} for k in MESURES}


def chez_soi(a):
    """Règle 5, chaque scribe jugé sur ses propres habitudes, comme E.chez_soi. En version V, le trait qui coupe un mot est noté."""
    X, U, F = [L for L in _X[a[0]] if L["main"] == a[1]], {}, []
    rang = {u: str(i % 2) for i, u in enumerate(sorted({L["unite"] for L in X}))}
    for c in "01":
        u, f = E.essayer([dict(L, main=rang[L["unite"]]) for L in X], c)
        U.update({k: x["favori ferme"] for k, x in u.items()}); F.append(f["favoris"]["ferme"])
    return a, dict(marge(U, FAVORI), favoris=F)


def places(X, place, signes, mains):
    """Combien de lignes s'ouvrent, ou se ferment, par ces signes ? Et combien de mots à l'intérieur ? Mêmes lignes que les règles 4 et 5."""
    r, k = {}, 0 if place == "ouvre" else -1
    for m in mains:
        au_bord, dedans, n, mots, formes = 0, 0, 0, 0, (Counter(), Counter())
        for L in X:
            M = L["mots"]
            if L["main"] in m and len(M) >= 3 and M[k] and ((L["net0"] and not L["debut"]) if place == "ouvre" else (L["net1"] and L["retour"])):
                n += 1; mots += len(E.dedans(L))
                if M[k][k] in signes:
                    au_bord += 1; formes[0]["".join(M[k])] += 1
                for w in E.dedans(L):
                    if w[k] in signes:
                        dedans += 1; formes[1]["".join(w)] += 1
        r[" ".join(m)] = {"lignes": n, "au bord": au_bord, "mots à l'intérieur": mots, "à l'intérieur": dedans,
                          "pour 100 lignes": round(100 * au_bord / n, 1), "pour 100 mots": round(100 * dedans / mots, 1),
                          "part au bord": round(100 * au_bord / (au_bord + dedans)) if au_bord + dedans else None,
                          "formes au bord": dict(formes[0].most_common(5)), "formes à l'intérieur": dict(formes[1].most_common(5))}
    return r


def petits(X):
    """Mots de 3 signes ou moins, pour 100 : derniers mots des lignes de la règle 5, puis mots à l'intérieur."""
    n = [[0, 0], [0, 0]]
    for L in X:
        if L["main"] in E.FERMES and len(L["mots"]) >= 3 and L["mots"][-1] and L["net1"] and L["retour"]:
            for k, M in enumerate(([L["mots"][-1]], E.dedans(L))):
                n[k][0] += sum(len(w) <= 3 for w in M); n[k][1] += len(M)
    return {"au bout": round(100 * n[0][0] / n[0][1], 1), "à l'intérieur": round(100 * n[1][0] / n[1][1], 1)}


def ouvertures(L_, S_):
    """Par quel mot s'ouvrent les courriers ? L_ : mots en toutes lettres ; S_ : signes, pour la grande lettre."""
    n, c, cher = 0, Counter(), 0
    for L in L_:
        if L["debut"] and L["main"] in E.FERMES and L["net0"] and L["mots"][0]:
            n += 1; m = "".join(L["mots"][0]); c[m] += 1
            cher += m.startswith(("lieb", "gned", "gened", "gnad", "genad"))
    g = Counter(L["mots"][0][0].isupper() for L in S_ if L["debut"] and L["main"] in E.FERMES and L["net0"] and L["mots"][0])
    a = Counter(L["mots"][0][0].isupper() for L in S_ if not L["debut"] and L["main"] in E.FERMES and L["net0"] and L["mots"][0])
    d = Counter(w[0].isupper() for L in S_ if not L["debut"] and L["main"] in E.FERMES for w in E.dedans(L))
    p = lambda k: round(100 * k[True] / sum(k.values()), 1)
    return {"courriers": n, "cher ou gracieux": cher, "pour 100": round(100 * cher / n, 1), "cinq premiers mots": dict(c.most_common(5)),
            "pour 100, les cinq premiers": round(100 * sum(k for _, k in c.most_common(5)) / n, 1),
            "majuscule au premier mot du courrier": p(g), "majuscule au premier mot des autres lignes": p(a),
            "majuscule à l'intérieur des autres lignes": p(d)}


def item(T):
    """« Item » ouvre-t-il la ligne ? Dans le corps des courriers, puis dans ce que l'épreuve laisse de côté. Tous les scribes. [en tête, ailleurs]."""
    r = {k: {"lignes": 0, "Item": [0, 0]} for k in ("corps des courriers", "adresses et notes des courriers", "textes sans destinataire")}
    for t in T:
        for L in (N.corps(t) and t) or t:
            k = "textes sans destinataire" if not L["adresse"] else "corps des courriers" if L.get("role") == "corps" else "adresses et notes des courriers"
            M = [w for w in ("".join(N.signes(w, "L")) for w in L["bruts"]) if w]
            r[k]["lignes"] += 1
            for i, w in enumerate(M):
                r[k]["Item"][i > 0] += w in ("item", "jtem", "ytem")
    return r


def bord(T):
    """Écart entre les bouts de deux lignes voisines, en % de la largeur de la ligne : tient-on un bord droit ?"""
    G = defaultdict(list)
    for t in T:
        C = N.corps(t) if t and t[0]["adresse"] else []
        for a, b in zip(C, C[1:]):
            if (a["page"], a["main"]) == (b["page"], b["main"]):
                G["N" + a["main"], a["livre"]].append((abs(a["x1"] - b["x1"]) / max(1, b["x1"] - b["x0"]), a["x1"] == b["x1"]))
    return {m: {"livre " + b: {"lignes": len(G[m, b]), "écart médian": round(100 * statistics.median(x for x, _ in G[m, b]), 1),
                               "bouts exactement égaux": round(100 * sum(e for _, e in G[m, b]) / len(G[m, b]), 1)}
                for b in E.LIVRES if len(G[m, b]) >= 100} for m in E.FERMES}


def second(a):
    """Les effets du second programme, sans tirage au sort."""
    version, scribe = a
    X = R2.LIGNES[version]
    moi = [x for x in X if x.scribe == scribe]
    vues = {x.vue for x in moi}
    return a, R2.effets(R2.mesurer(moi, R2.apprendre([x for x in X if x.scribe != scribe and x.vue not in vues])))


def deux_programmes(source, T):
    """Le second programme ne lit pas quelques lettres comme le premier. Lesquelles ? Et sur les mêmes lignes, trouve-t-il les mêmes nombres ?"""
    with open(os.path.join(E.ICI, "RESULTAT.json"), encoding="utf-8") as f:
        P = {v: {m: x["sans_tirage"] for m, x in S.items() if "sans_tirage" in x} for v, S in json.load(f)["effets"].items()}
    moi = {v: N.lignes(T, v) for v in P}
    lettres = R2.lire_nuremberg(source, E.LIVRES)
    lui, trou = {v: R2.lignes_version(lettres, v) for v in "SVL"}, (R2.TROU,)

    def traduire(X):
        r = []
        for L in X:
            x = R2.Ligne(L["par"], L["page"], L["unite"], L["main"], [w or trou for w in L["mots"]], [True] * len(L["mots"]), L["debut"], L["net0"], L["net1"])
            if L["suite"]:
                r[-1].suite = x
            r.append(x)
        return r

    def par_lettre(X):
        d = defaultdict(list)
        for x in X:
            d[str(x.lettre[0]), x.lettre[1]].append((x.scribe, tuple(x.mots), x.ouvre, x.net1, x.net2, x.suite is not None))
        return d

    def ecart(lignes):
        R2.LIGNES.clear(); R2.LIGNES.update(lignes)
        with get_context("fork").Pool() as p:
            r = p.map(second, [(v, m) for v in P for m in P[v]], chunksize=1)
        return {(v, m, k.replace("_", " ")): x for (v, m), e in r for k, x in e.items()}
    miennes = {v: traduire(moi[v]) for v in moi}
    a, b = par_lettre(miennes["S"]), par_lettre(lui["S"])
    autres = {"%s/%s" % k: [len(a[k]), len(b[k])] for k in sorted(set(a) | set(b)) if a[k] != b[k]}
    nombres = ecart(lui)
    e, f = ([abs(x - P[v][m][k]) for (v, m, k), x in R.items()] for R in (nombres, ecart(miennes)))
    return {"lettres lues autrement, et leur nombre de lignes dans chaque programme": autres, "lettres": len(set(a) | set(b)),
            "lignes": [len(moi["S"]), len(lui["S"])], "effets comparés": len(e), "effets qui diffèrent": sum(x > 1e-9 for x in e),
            "plus grand écart": round(max(e), 2), "sur les mêmes lignes, effets qui diffèrent": sum(x > 1e-9 for x in f),
            "nombres du second programme": {v: {m: {k: round(x, 6) for (a, b, k), x in nombres.items() if (a, b) == (v, m)} for m in P[v]} for v in P}}


def calculer(source):
    with Pool() as p:
        T = N.lire(source, E.LIVRES, lambda f, x: p.imap(f, x, chunksize=20))
    S, L = N.lignes(T, "S"), N.lignes(T, "L")
    V = {t: E.voynich(t) for t in ("ZL", "IT")}
    r = {"livre par livre": reponses({"livre " + b: [x for x in S if x["par"][0] == b] for b in E.LIVRES}), "vv lu w": reponses({"S": w_pour_vv(S)})["S"]}
    Vv, X = N.lignes(T, "V"), {"Nuremberg": S, **V}
    with Pool(initializer=charger, initargs=({**X, "V": Vv, **{"V " + b: [L for L in Vv if L["par"][0] == b] for b in "45"}},)) as p:
        U = dict(p.map(liens, [("Nuremberg", m) for m in E.FERMES] + [(t, m) for t in V for m in "123"], chunksize=1))
        H = dict(p.map(chez_soi, [(v, m) for v in ("Nuremberg", "V") for m in E.FERMES] + [("V 4", "N9"), ("V 5", "N9")], chunksize=1))
    U["Nuremberg", E.BUREAU] = {k: reunis(U["Nuremberg", m][k] for m in E.FERMES) for k in U["Nuremberg", "N9"]}
    r["règles 2 et 3, selon les paires de mots"] = {t: {m: {k: lien(x) for k, x in U[t, m].items()} for a, m in U if a == t} for t in X}
    r["règle 5, habitudes propres"] = {v: {m: H[a, m] for m in E.FERMES if (a, m) in H}
                                       for v, a in (("S", "Nuremberg"), ("V", "V"), ("V, livre 4", "V 4"), ("V, livre 5", "V 5"))}
    X = variantes(T, S, L)
    with Pool(initializer=charger, initargs=(X,)) as p:
        C = dict(p.map(compter, [(n, m) for m in E.FERMES for n in X], chunksize=1))
    r["règles 5 et 8, le même texte privé d'une chose à la fois"] = {
        n: {q: {k: marge(reunis(C[n, m][k] for m in M), f) for k, f in MESURES.items()} for q, M in ((E.BUREAU, E.FERMES), ("N9", ("N9",)))} for n in X}
    un_par_un = [(m,) for m in E.FERMES] + [E.FERMES]
    r["bout de la ligne, le c"] = places(S, "ferme", {"c"}, un_par_un)
    r["bout de la ligne, le trait qui coupe un mot (= ou -)"] = places(Vv, "ferme", {"=", "-"}, un_par_un)
    r["bout de la ligne, le c et le trait ensemble"] = places(Vv, "ferme", {"c", "=", "-"}, un_par_un)
    r["bout de la ligne, la ponctuation sans le trait"] = places(Vv, "ferme", N.PONCTUATION - {"=", "-", "~"}, un_par_un)
    r["bout de la ligne, mots de 3 signes ou moins"] = petits(S)
    r["bout de la ligne, m et g dans le Voynich"] = {t: places(V[t], "ferme", {"m", "g"}, [(m,) for m in "123"]) for t in V}
    r["début de la ligne, le grand D"] = places(S, "ouvre", {"D"}, un_par_un)
    r["début de la ligne, d, y et s dans le Voynich"] = {t: places(V[t], "ouvre", {"d", "y", "s"}, [(m,) for m in "123"]) for t in V}
    r["ouvertures des courriers"] = ouvertures(L, S)
    r["le mot Item"] = item(T)
    r["le bord droit"] = bord(T)
    r["les deux programmes"] = deux_programmes(source, T)
    return json.loads(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--verifier"]
    if len(a) != 1:
        sys.exit(__doc__)
    E.verifier_archive(a[0])
    r, chemin = calculer(a[0]), os.path.join(E.ICI, "APRES_COUP.json")
    if "--verifier" in sys.argv:
        with open(chemin, encoding="utf-8") as f:
            egal = json.load(f) == r
        print("APRES_COUP.json : " + ("retrouvé à l'identique" if egal else "DIFFÉRENT"))
        sys.exit(not egal)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1, sort_keys=True); f.write("\n")
    print("APRES_COUP.json écrit")

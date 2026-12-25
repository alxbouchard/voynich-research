#!/usr/bin/env python3
"""Étude 178 · Les lignes proches se ressemblent. Cette ressemblance s'arrête-t-elle quand le paragraphe change ?

    python3 -B paragraphe.py --essais --recueils DOSSIER    livres connus et faux livres : écrit ESSAIS.json, sans comparer deux lignes du manuscrit
    python3 -B paragraphe.py                                le manuscrit : écrit RESULTAT.json

LA BALANCE : on prend une ligne, puis une ligne plus haut et une ligne plus bas, à la même distance. Une seule des deux est dans son paragraphe.
Laquelle lui ressemble le plus ? À distance égale, une main qui change peu à peu donne autant des deux côtés.
LA RESSEMBLANCE : les morceaux de trois signes que deux lignes ont en commun. Un morceau rare compte davantage : chacun pèse l'inverse de sa fréquence.
LE REPÈRE : les lignes des autres feuilles, à la même place dans leur paragraphe (première, dernière, au milieu). Autant qu'elles = 1.
"""
import importlib.util, itertools, json, math, os, random, re, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))


def module(nom, dossier):
    s = importlib.util.spec_from_file_location(nom, os.path.join(RACINE, "research", dossier, nom + ".py"))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


I = module("inventer", "2026-12-25-mots-inventes")                           # étude 177 : la main ; par elle, études 176 et 163 : le lecteur
X, R = I.X, I.R

GRAINE, LIVRES, LOIN, SCRIBES = 178, 40, 8, "123"                             # LOIN : au plus huit lignes de distance
CADRANS = {"mots": (3, True), "habitudes": (2, False)}                       # longueur des morceaux ; les rares comptent-ils davantage ?
PARTAGE = .3                                                                 # entre les vrais livres (.20 au plus) et les mains (.44 au moins)
PLACES, MOITIES = ("première", "dernière", "milieu"), 6                      # témoin : on coupe en deux les paragraphes de six lignes ou plus
T95 = (0, 12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145, 2.131, 2.120, 2.110, 2.101, 2.093, 2.086, 2.080,
       2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042, 2.040, 2.037, 2.035, 2.032, 2.030, 2.028, 2.026, 2.024, 2.023, 2.021, 2.020, 2.018,
       2.017, 2.015, 2.014, 2.013, 2.012, 2.011, 2.010, 2.009)                # loi de Student, 95 %, de 1 à 50 degrés de liberté


# ---------------------------------------------------------------- les pages et leurs paragraphes

def pages(L):
    """Page par page, les lignes avec leur paragraphe. « bloc » change à chaque début sûr et à chaque chaîne rompue ; « debuts » compte les débuts sûrs."""
    P, r = defaultdict(list), []
    for x in L:
        P[x["page"]].append(x)
    for p, l in P.items():
        bloc = debuts = 0; pg = []
        for i, x in enumerate(l):
            bloc += x["debut"] or i == 0 or not x["suite"]; debuts += x["debut"]
            m = x["mots"]; ok = [j for j in range(1, len(m) - 1) if "|" not in x["seps"][j - 1:j + 1] and X.net(m[j])]
            pg.append(dict(page=p, feuille=x["feuille"], bloc=bloc, debuts=debuts, debut=x["debut"], n=len(m), ok=ok, mots=[I.sans_q(m[j]) for j in ok]))
        r.append(placer(pg))
    return r


def placer(pg):
    taille = Counter(x["bloc"] for x in pg); rang = Counter()
    for i, x in enumerate(pg):
        n = taille[x["bloc"]]; rang[x["bloc"]] += 1; k = rang[x["bloc"]]
        x["moitie"] = k * 2 > n if n >= MOITIES else None; x["rang"] = min(k, 4), min(n - k, 2)
        x["place"] = "première" if x["debut"] else "dernière" if i + 1 == len(pg) or pg[i + 1]["debut"] else "milieu"
    return pg


def meme(a, b):
    """Même paragraphe ? None : on ne sait pas (la chaîne des lignes est rompue, sans début de paragraphe sûr entre les deux)."""
    return True if a["bloc"] == b["bloc"] else False if a["debuts"] != b["debuts"] else None


def moitie(a, b):
    """Témoin : une fausse frontière au milieu d'un long paragraphe."""
    return None if a["bloc"] != b["bloc"] or a["moitie"] is None else a["moitie"] == b["moitie"]


# ---------------------------------------------------------------- la balance

def morceaux(w, n):
    x = ("^",) + w + ("$",)
    return [x[i:i + n] for i in range(len(x) - n + 1)] or [x]


def peser(P, n, rares, frontiere=meme):
    """Par feuille : ressemblance avec la ligne du même paragraphe, ce que donneraient des lignes lointaines, puis les deux mêmes nombres pour la ligne de
    l'autre paragraphe, et le nombre de pesées. Mots de trois signes ou plus."""
    G = [[Counter(m for w in x["mots"] if len(w) > 2 for m in morceaux(w, n)) for x in pg] for pg in P]
    c = Counter(); T = {k: Counter() for k in PLACES}; F = defaultdict(lambda: {k: Counter() for k in PLACES})
    for pg, g in zip(P, G):
        for x, m in zip(pg, g):
            c.update(m); T[x["place"]].update(m); F[x["feuille"]][x["place"]].update(m)
    N = {k: sum(v.values()) for k, v in T.items()}; NF = {f: {k: sum(v.values()) for k, v in d.items()} for f, d in F.items()}
    S = defaultdict(lambda: [0.0] * 4 + [0])
    for pg, g in zip(P, G):
        n_ = [sum(m.values()) for m in g]
        for i, x in enumerate(pg):
            deux = []                                                        # (ligne du même paragraphe, ligne de l'autre), à la même distance
            for d in range(1, min(LOIN, i, len(pg) - 1 - i) + 1):
                sa, sb = frontiere(x, pg[i - d]), frontiere(x, pg[i + d])
                if None not in (sa, sb) and sa != sb and n_[i] * n_[i - d] * n_[i + d]:
                    deux.append((i - d, i + d) if sa else (i + d, i - d))
            if not deux:
                continue
            f, u = x["feuille"], [(m, k / c[m] if rares else k) for m, k in g[i].items()]; t = S[f]
            loin = {k: sum(v * (T[k][m] - F[f][k][m]) for m, v in u) / max(1, N[k] - NF[f][k]) for k in {pg[j]["place"] for ab in deux for j in ab}}
            for a, b in deux:
                z = n_[a] + n_[b]
                t[0] += sum(v * g[a][m] for m, v in u) * n_[b] / z; t[1] += n_[a] * n_[b] / z * loin[pg[a]["place"]]
                t[2] += sum(v * g[b][m] for m, v in u) * n_[a] / z; t[3] += n_[a] * n_[b] / z * loin[pg[b]["place"]]; t[4] += 1
    return dict(S)


def ensemble(SS):
    """Les scribes réunis : chacun compte selon son nombre de pesées."""
    r = {}
    for h, S in SS.items():
        k = sum(t[4] for t in S.values()) / sum(t[1] + t[3] for t in S.values())
        for f, t in S.items():
            r[h, f] = [k * v for v in t[:4]] + [t[4]]
    return r


def sans_une(f, *S):
    """f appliquée aux totaux, et sa marge à 95 % : on retire une feuille pliée à la fois."""
    F = sorted(k for k in S[0] if S[0][k][4]); T = [[sum(s[k][i] for k in F) for i in range(5)] for s in S]; n = len(F)
    J = [f(*[[t - v for t, v in zip(tt, s[k])] for tt, s in zip(T, S)]) for k in F]; m = sum(J) / n
    return f(*T), T95[min(n, len(T95)) - 1] * math.sqrt((n - 1) / n * sum((j - m) ** 2 for j in J))


def rapport(t):
    return math.log(t[0] * t[3] / (t[1] * t[2]))


def juger(M, H):
    """M : le cadran des mots ; H : celui des habitudes. Trois questions, chacune avec sa marge."""
    r, dr = sans_une(rapport, M); a, da = sans_une(rapport, H)
    p, dp = sans_une(lambda t: (t[2] / t[3] - 1) - (t[0] / t[1] - 1) / 2, M)
    k, dk = sans_une(lambda m, h: rapport(h) - PARTAGE * rapport(m), M, H)
    s, o = (math.exp(sans_une(lambda t: math.log(t[i] / t[i + 1]), M)[0]) for i in (0, 2))
    return {"pesées": sum(t[4] for t in M.values()), "feuilles": sum(t[4] > 0 for t in M.values()), "même paragraphe": s, "autre paragraphe": o,
            "rapport": math.exp(r), "de": math.exp(r - dr), "à": math.exp(r + dr), "habitudes": math.exp(a), "habitudes, de": math.exp(a - da),
            "habitudes, à": math.exp(a + da), "le paragraphe compte": r > dr, "plus de la moitié passe": p > dp, "moitié": [p, dp],
            "sorte": "habitudes" if k > dk else "mots" if k < -dk else "indécis", "sorte, nombre": [k, dk]}


def reponse(*J):
    """La réponse commune à toutes les lectures."""
    compte, passe = (all(j[q] for j in J) for q in ("le paragraphe compte", "plus de la moitié passe"))
    sortes = {j["sorte"] for j in J}
    return {"réponse": "elle s'arrête en partie" if compte and passe else "elle s'arrête" if compte else "elle passe" if passe else "indécis",
            "ce qui change": (sortes.pop() if len(sortes) == 1 else "indécis") if compte else None}


# ---------------------------------------------------------------- livres connus

CUISINE = {"Dresde": "dresden_b204_transkription.txt", "Munich": "muenchner_cgm4128_transkription.txt"}      # noms des fichiers sur Zenodo


def allemand(w):
    w = re.sub(r"[\\/()\[\]?…]", "", re.sub(r"⟨[^⟩]*⟩", "", w)).lower().replace("ŭ", "u")
    return "".join(c for c in w if c.isalpha())


def recueil(fichier):
    """Un des deux livres de cuisine de Zenodo : ses recettes (une après chaque titre « ## »), puis ses propres pages. Le registre final est laissé de côté."""
    E, V, neuf = [], [], True
    with open(fichier, encoding="utf-8") as f:
        for l in f.read().split("\n"):
            if l.startswith("[Register"):
                break
            m = re.match(r"\[S\. .*Bl\. (\d+)[rv]\]", l)
            if m:
                V.append([]); feuille = m.group(1); continue
            if not V or not l.strip():
                continue
            if l.startswith("##"):
                neuf = True; continue
            brut = re.sub(r"\[Rand:[^\]]*\]|\[Lücke[^\]]*\]", "", l).split(); w = [allemand(x) for x in brut]
            V[-1].append(dict(page=len(V), feuille=feuille, bloc=len(E) + neuf, debuts=len(E) + neuf, debut=neuf, mots=[tuple(x.rstrip("=")) for x in w[1:-1]]))
            if neuf:
                E.append([]); neuf = False
            if E[-1] and E[-1][-1].endswith("="):                            # mot coupé en bout de ligne
                E[-1][-1] = E[-1][-1][:-1] + (w[0] if w else ""); w = w[1:]
            E[-1] += [x for x in w if x]
            if brut and brut[-1].endswith("=") and E[-1]:
                E[-1][-1] += "="
    return [[tuple(x.rstrip("=")) for x in e] for e in E if e], [placer(v) for v in V if v]


def pline_et_naibbe():
    """Pline, livre 16, section par section ; puis le même livre chiffré par le Naibbe, qui garde les lignes où il y a des lettres."""
    lire = lambda *p: open(os.path.join(RACINE, "voynich_20261028", "controls", *p), encoding="utf-8")
    with lire("input", "nathist_book16.txt") as f, lire("generated", "naibbe_ciphertext.txt") as g:
        clair, code = ([l for l in x.read().split("\n") if l.strip()] for x in (f, g))
    assert sum(any(c.isalpha() for c in l) for l in clair) == len(code)
    P, N, code = [], [], iter(code)
    for l in clair:
        c = next(code) if any(x.isalpha() for x in l) else ""
        if re.fullmatch(r"\s*\d+\s*", l):
            P.append([]); N.append([])
        elif P and not re.fullmatch(r"\s*[IVXLC]*\s*", l):
            P[-1] += [w for w in (tuple(x for x in m.lower() if x.isalpha()) for m in re.split(r"[\s—-]+", l)) if w]
            N[-1] += [I.sans_q(R.signes(w)) for w in c.split()]
    return [e for e in P if e], [e for e in N if e]


def livres_connus(dossier):
    sys.path[1:1] = [os.path.join(RACINE, "research", d) for d in ("2026-12-22-regles-des-scribes", "2026-12-25-scribes-de-nuremberg")]
    import etalonnage
    P, N = pline_et_naibbe(); lettres = sorted({a for e in P for w in e for a in w})
    deux = dict(zip(lettres, itertools.product(("o", "a", "e", "ch", "d"), ("l", "r", "n", "y", "s", "i"))))
    T = {"Pline": P, "Macer": [[tuple(w) for v in p for w in v] for p in etalonnage.macer()],
         "Pline, deux signes par lettre": [[tuple(a for x in w for a in deux[x]) for w in e] for e in P], "Pline chiffré par le Naibbe": N}
    V = {}
    for nom, f in CUISINE.items() if dossier else ():
        T["recettes de " + nom], V["recettes de " + nom] = recueil(os.path.join(dossier, f))
    return T, V


def verser(P, E, suit, alea):
    """Un livre connu dans les pages du scribe. « suit » : chaque paragraphe commence un nouveau chapitre ; sinon le texte coule sans s'en occuper."""
    e = alea.randrange(len(E)); pos = 0 if suit else alea.randrange(len(E[e])); vu, r = None, []
    for pg in P:
        l = []
        for x in pg:
            if suit and (x["page"], x["bloc"]) != vu:
                e, pos, vu = (e + 1) % len(E) if pos else e, 0, (x["page"], x["bloc"])
            t = []
            for _ in range(x["n"]):
                while pos >= len(E[e]):
                    e, pos = (e + 1) % len(E), 0
                t.append(E[e][pos]); pos += 1
            l.append(dict(x, mots=[t[j] for j in x["ok"]]))
        r.append(l)
    return r


# ---------------------------------------------------------------- faux livres : la main de l'étude 177, et une règle que l'on connaît

ELAN = {"1": .5, "2": .42, "3": .36}                                          # force des changements : l'écho connu (étude 177) y revient à peu près


def gouts(alea, s, signes):
    return {a: alea.gauss(0, s) for a in signes}


def un_mot(main, gout, alea):
    e, w = I.marge(main.m), []
    while True:
        s, k = main.c[e]; a = alea.choices(s, [v * gout.get(b, 1) for b, v in zip(s, k)])[0]
        if a == I.FIN:
            return tuple(w)
        w.append(a); e = I.retenir(e, a, main.m)


def faux(P, main, sorte, force, alea):
    """Les goûts de la main pour chaque signe changent d'un coup à chaque paragraphe, ou bien peu à peu, ligne après ligne, ou bien moitié-moitié.
    « recopie » : goûts fixes, mais 15 mots sur 100 sont repris plus haut, dans le même paragraphe ou dans les huit lignes d'avant."""
    signes = sorted({a for s, _ in main.c.values() for a in s}); r = []
    for pg in P:
        lent, net, bloc, l = gouts(alea, force, signes), gouts(alea, force, signes), None, []
        for i, x in enumerate(pg):
            if x["bloc"] != bloc:
                net, bloc = gouts(alea, force, signes), x["bloc"]
            lent = {a: .9 * lent[a] + .19 ** .5 * v for a, v in gouts(alea, force, signes).items()}
            z = net if sorte == "à chaque paragraphe" else lent if sorte == "peu à peu" else {a: (net[a] + lent[a]) * .5 ** .5 for a in signes}
            g = {} if sorte.startswith("recopie") else {a: math.exp(v) for a, v in z.items()}; t = []
            for _ in range(x["n"]):
                c = [w for y in l[max(0, i - LOIN):] if sorte.endswith("page") or y["bloc"] == bloc for w in y["tout"]] + t if sorte[:7] == "recopie" else 0
                t.append(alea.choice(c) if c and alea.random() < .15 else un_mot(main, g, alea))
            l.append(dict(x, tout=t, mots=[t[j] for j in x["ok"]]))
        r.append(l)
    return r


def battre(P, alea):
    """Les vrais mots du scribe changent de paragraphe au hasard, mais gardent leur place : première ligne, deuxième, …, avant-dernière, dernière."""
    pots = defaultdict(list)
    for pg in P:
        for x in pg:
            pots[x["rang"]] += x["mots"]
    for l in pots.values():
        alea.shuffle(l)
    return [[dict(x, mots=[pots[x["rang"]].pop() for _ in x["mots"]]) for x in pg] for pg in P]


FAUX = [("mots du manuscrit, battus", 1), ("à chaque paragraphe", 1), ("à chaque paragraphe", .7), ("moitié-moitié", 1), ("peu à peu", 1),
        ("recopie dans le paragraphe", 1), ("recopie dans la page", 1)]
_D = {}


def preparer(dossier):
    _D["livres"] = livres_connus(dossier)[0]; L = R.lire("ZL")
    _D["pages"] = {h: pages([x for x in L if x["main"] == h]) for h in SCRIBES}
    _D["mains"] = {h: I.Main([w for pg in P for x in pg for w in x["mots"]]) for h, P in _D["pages"].items()}


def essai(t):
    quoi, comment, k = t; M, H = {}, {}
    for h, P in _D["pages"].items():
        alea = random.Random("%d %s %s" % (GRAINE, t, h))
        P = verser(P, _D["livres"][quoi], comment, alea) if quoi in _D["livres"] else battre(P, alea) if quoi == FAUX[0][0] else \
            faux(P, _D["mains"][h], quoi, ELAN[h] * comment, alea)
        M[h], H[h] = (peser(P, *CADRANS[c]) for c in ("mots", "habitudes"))
    return t, {"tous": juger(ensemble(M), ensemble(H)), "scribe 3": juger(M["3"], H["3"])}


def essais(dossier):
    noms, V = livres_connus(dossier); v = defaultdict(list)
    T = [(q, c, k) for q, c in [(n, s) for s in (True, False) for n in noms] + FAUX for k in range(LIVRES)]
    with Pool(initializer=preparer, initargs=(dossier,)) as p:
        for (q, c, _), j in p.imap(essai, T, chunksize=4):
            nom = q + {True: ", un chapitre par paragraphe", False: ", sans suivre les paragraphes"}[c] if q in noms else q + (", plus faible" if c < 1 else "")
            for qui, x in j.items():
                v[qui, nom].append(x)
    r = {"leur propre mise en page": {n: juger(*(peser(P, *CADRANS[c]) for c in ("mots", "habitudes"))) for n, P in V.items()}}
    for x in r["leur propre mise en page"].values():
        x.update(reponse(x))
    for (qui, nom), l in v.items():
        m = lambda k: round(sum(j[k] for j in l) / len(l), 3); c = Counter(reponse(j)["réponse"] for j in l)
        s = Counter(j["sorte"] for j in l if j["le paragraphe compte"])
        r.setdefault(qui, {})[nom] = {"réponses, sur %d" % LIVRES: dict(c.most_common()), "ce qui change": dict(s.most_common()),
                                      **{k: m(k) for k in ("même paragraphe", "autre paragraphe", "rapport", "habitudes")},
                                      "habitudes / mots": round(sum(math.log(j["habitudes"]) for j in l) / sum(math.log(j["rapport"]) for j in l), 2)}
    return arrondi(r)


# ---------------------------------------------------------------- le manuscrit

def arrondi(x):
    return round(x, 4) if isinstance(x, float) else {k: arrondi(v) for k, v in x.items()} if isinstance(x, dict) else [arrondi(v) for v in x] \
        if isinstance(x, list) else x


def epreuve():
    r = {}
    for nom in R.FICHIERS:
        L = R.lire(nom); P = {h: pages([x for x in L if x["main"] == h]) for h in SCRIBES}
        M, H = ({h: peser(p, *CADRANS[c]) for h, p in P.items()} for c in ("mots", "habitudes"))
        A, B = ({h: peser(p, *CADRANS[c], moitie) for h, p in P.items()} for c in ("mots", "habitudes"))
        r[nom] = {"tous": juger(ensemble(M), ensemble(H)), **{"scribe " + h: juger(M[h], H[h]) for h in SCRIBES},
                  "témoin, fausses frontières": juger(ensemble(A), ensemble(B))}
    r["réponses"] = {q: reponse(*(r[n][q] for n in R.FICHIERS)) for q in r["ZL"]}
    f = [r[n]["témoin, fausses frontières"] for n in R.FICHIERS]
    if all(j["de"] > 1 for j in f) or all(j["à"] < 1 for j in f):              # la balance est faussée : on s'abstient
        r["réponses"]["tous"] = {"réponse": "indécis", "ce qui change": None, "raison": "les fausses frontières la font pencher"}
    return arrondi(r)


if __name__ == "__main__":
    ou = sys.argv[sys.argv.index("--recueils") + 1] if "--recueils" in sys.argv else None
    fichier, r = ("ESSAIS.json", essais(ou)) if "--essais" in sys.argv else ("RESULTAT.json", epreuve())
    with open(os.path.join(ICI, fichier), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")
    print(json.dumps(r.get("réponses", "ESSAIS.json écrit"), ensure_ascii=False, indent=1))

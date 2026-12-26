#!/usr/bin/env python3
"""Étude 173. En allant à la ligne, le scribe tenait-il déjà le mot suivant ?

Quand le mot suivant ne tient plus, le scribe va à la ligne. Plus ce mot est long, plus le blanc laissé au bout de la ligne risque d'être grand.
Le programme mesure ce lien, page par page : 0, le blanc ne dit rien du mot suivant ; plus de 0, un mot long suit un grand blanc.

Bibliothèque standard, aucun réseau. Les mots viennent des transcriptions ZL et IT, lues avec le programme de l'étude 163. Leur place vient de la
carte de Ryan Allen (CC BY 4.0), lue avec le programme de l'étude 165.
    python3 -B suivant.py --essais    ce que l'épreuve peut voir ; jamais un blanc avec le premier mot de la ligne suivante ; écrit ESSAIS.json
    python3 -B suivant.py             l'épreuve, une fois le protocole publié ; écrit RESULTAT.json
"""
import json, math, os, random, sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from statistics import mean, median, pstdev

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path[:0] = [os.path.join(RACINE, "research", "2026-12-23-place-a-droite")]
import place as P                                                          # noqa: E402  place des mots ; il charge aussi regles.py
R = P.R

VOISINES, ACCORD, MINI = 6, .5, 4                                          # lignes qui donnent le bord ; leur accord, en mots ; mots par ligne
DEHORS, LOIN, PLAFOND = .5, 2.0, .5                                        # en mots : ligne trop longue, trop courte ; plus grand blanc compté
ASSEZ, RARE, ERREUR = 10, 15, 60                                           # mots par page ; signe vu 15 fois au moins ; boîte fausse, en pixels
TIRAGES, GRAINE = 10000, 20261225
LIMITE = .055                                                              # « non » : toute la marge est au-dessous (voir REGISTRES.json)
OUI, NON, INVERSE, INDECIS = "oui", "non", "non, et même l'inverse", "indécis"
AUTRES = (-3, -2, -1, 0, 2, 3, 4)                                          # d'autres lignes que la suivante : aucun lien n'y est attendu
VERITES, LIVRES, PETITS = (0, .02, .04, .065, .09), 1000, 400              # livres fabriqués : lien réglé ; nombre de livres ; tirages pour chacun
INDICE, SEUL = (-.03, .06), .10                                            # lien annoncé par un indice (METHODS.md) ; lien chez un seul scribe
CLASSES = ((0, .1), (.1, .3), (.3, 9))                                     # blancs petits, moyens et grands, en mots
OUVERT = False                                                             # vrai seulement dans l'épreuve : voir « couples »


# ---------------------------------------------------------------- outils communs avec registres.py

def resoudre(A, b):
    """Solution du système A x = b (élimination de Gauss)."""
    n = len(b)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(M[k][i]))
        M[i], M[p] = M[p], M[i]
        for k in range(i + 1, n):
            f = M[k][i] / M[i][i]
            if f:
                M[k] = [x - f * y for x, y in zip(M[k], M[i])]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (M[i][n] - sum(M[i][k] * x[k] for k in range(i + 1, n))) / M[i][i]
    return x


def moindres_carres(L, n, crete=0.0):
    """L : [(combien de fois chaque signe est là, largeur, échelle)]. Cherche les largeurs des n signes ; crete les retient près de 1."""
    A, b = [[0.0] * n for _ in range(n)], [0.0] * n
    for v, y, f in L:
        for i, x in v.items():
            b[i] += x * f * y
            for k, z in v.items():
                A[i][k] += x * z * f * f
    for i in range(n):
        A[i][i] += crete
        b[i] += crete
    return resoudre(A, b)


def paires(colonnes, d):
    """colonnes : [(unité, largeur moyenne d'un mot, lignes)] ; une ligne : bout, y, mots, premier (largeur du premier mot, en mots moyens),
    repere (son bout peut servir de repère), suit (la suivante est dans le même paragraphe).
    → [(blanc de la ligne, premier mot de la ligne « d » plus bas, colonne, unité, rang de la ligne)]"""
    r = []
    for c, (unite, mot, v) in enumerate(colonnes):
        for q, l in enumerate(v[:-1]):
            if not l["suit"] or l["mots"] < MINI or l["bout"] is None or v[q + 1]["premier"] is None:
                continue
            if not 0 <= q + d < len(v) or v[q + d]["premier"] is None:
                continue
            o = sorted((abs(m["y"] - l["y"]), i, m["bout"]) for i, m in enumerate(v) if i not in (q, q + 1) and m["repere"] and m["bout"] is not None)
            o = [b for _, _, b in o[:VOISINES]]
            m = median(o) if len(o) > 1 else 0
            o = [b for b in o if abs(b - m) <= ACCORD * mot]
            if len(o) < 2:
                continue
            blanc = (sum(o) / len(o) - l["bout"]) / mot
            if -DEHORS <= blanc <= LOIN:
                r.append((min(max(blanc, 0.0), PLAFOND), v[q + d]["premier"], c, unite, q))
    return r


def ecarts(D):
    """{unité: [(écart du blanc à la moyenne de sa page, écart du mot à la moyenne de sa page)]}"""
    pages, U = defaultdict(list), defaultdict(list)
    for x in D:
        pages[x[2]].append(x)
    for v in pages.values():
        e, w = sum(x[0] for x in v) / len(v), sum(x[1] for x in v) / len(v)
        for x in v:
            U[x[3]].append((x[0] - e, x[1] - w))
    return U


def lien(D, tirages, graine=GRAINE):
    """Corrélation, à l'intérieur des pages, entre le blanc et le premier mot. Marge à 95 % : on tire au sort les unités, avec remise."""
    E = ecarts(D)
    U, alea = [(sum(a * b for a, b in E[u]), sum(a * a for a, _ in E[u]), sum(b * b for _, b in E[u])) for u in sorted(E)], random.Random(graine)

    def valeur(L):
        a, b, c = (sum(z) for z in zip(*L))
        return a / math.sqrt(b * c) if b * c > 0 else 0.0
    t = sorted(valeur(alea.choices(U, k=len(U))) for _ in range(tirages))
    return {"lignes": len(D), "pages": len({x[2] for x in D}), "unités": len(U), "lien": valeur(U), "marge": [t[int(.025 * tirages)], t[int(.975 * tirages)]]}


def reponse(r, limite=LIMITE):
    bas, haut = r["marge"]
    return OUI if bas > 0 else INVERSE if haut < 0 else NON if haut < limite else INDECIS


def par_classe(D):
    """Largeur du mot suivant selon le blanc : écart à la moyenne de la page, en mots moyens ; nombre de lignes."""
    pages, r = defaultdict(list), {}
    for x in D:
        pages[x[2]].append(x[1])
    for a, b in CLASSES:
        v = [x[1] - mean(pages[x[2]]) for x in D if a <= x[0] < b]
        r["blanc de %s mot" % ("%.1f à %.1f" % (a, b) if b < 1 else "%.1f ou plus" % a)] = {"lignes": len(v), "mot suivant": mean(v) if v else None}
    return r


def ranger(o):
    if isinstance(o, dict):
        return {str(k): ranger(o[k]) for k in sorted(o, key=str)}
    if isinstance(o, (list, tuple)):
        return [ranger(x) for x in o]
    return round(o, 4) if isinstance(o, float) else o


def ecrire(nom, o):
    with open(os.path.join(ICI, nom), "w", encoding="utf-8") as f:
        json.dump(ranger(o), f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(nom, "écrit")


# ---------------------------------------------------------------- le Voynich

def largeurs(T, carte):
    """Par scribe, la largeur naturelle de chaque signe, d'après les mots à l'intérieur des lignes : ni le premier, ni les deux derniers.
    → (scribe → signe → pixels), et pour chaque page les couples (largeur mesurée, largeur naturelle) de ces mots."""
    G, mots, pages = {}, defaultdict(list), defaultdict(list)
    for L in T:
        b = P.boites(L, carte)
        mots[L["main"]] += [(w, c["ink"][2] - c["ink"][0], (L["page"], c["image"])) for w, _, c in b[1:len(b) - 2] if c and not set(w) & R.DOUTEUX]
    for h, M in mots.items():
        n = Counter(s for w, _, _ in M for s in w)
        ix = {s: i for i, s in enumerate(sorted(s for s in n if n[s] >= RARE))}
        M = [(Counter(ix[s] for s in w) + Counter([len(ix)]), y, k) for w, y, k in M if set(w) <= set(ix)]      # len(ix) : une constante par mot
        nature = lambda c: [sum(c[i] * x for i, x in v.items()) for v, _, _ in M]
        echelle, c = {k: 1.0 for _, _, k in M}, None
        for _ in range(3):
            c = moindres_carres([(v, y, echelle[k]) for v, y, k in M], len(ix) + 1)
            juste = [m for m, p in zip(M, nature(c)) if abs(m[1] - p * echelle[m[2]]) < ERREUR]
            c = moindres_carres([(v, y, echelle[k]) for v, y, k in juste], len(ix) + 1)
            S = defaultdict(lambda: [0.0, 0.0])
            for (_, y, k), p in zip(M, nature(c)):
                S[k][0] += y
                S[k][1] += p
            echelle = {k: a / b for k, (a, b) in S.items()}
        G[h] = dict({s: c[i] for s, i in ix.items()}, constante=c[len(ix)])
        for (_, y, k), p in zip(M, nature(c)):
            pages[k].append((y, p))
    return G, pages


def naturelle(G, h, w):
    """Largeur naturelle d'un mot : la somme de ses signes, plus une constante ; None si un signe est illisible ou trop rare."""
    return G[h]["constante"] + sum(G[h][s] for s in w) if w and all(s in G[h] for s in w) else None


def sans_ouverture(w):
    """Le mot sans son d, son y ou son s de début de ligne (règle 4), s'il a trois signes au moins."""
    return w[1:] if len(w) > 2 and w[0] in ("d", "y", "s") else w


def lire():
    """→ [(feuille et scribe, largeur moyenne d'un mot, lignes)], une entrée par page photographiée. Lignes de l'édition ZL ; « IT » : le premier
    mot lu par IT. Un espace douteux ne coupe pas les mots, comme sur la carte."""
    T, carte = {nom: [L for L in R.lire(nom) if L["main"] in P.SCRIBES] for nom in P.TEXTES}, P.ouvrir_la_carte()
    G, pages = largeurs(T["ZL"], carte)
    zl, it = [{(L["page"], L["num"]): (L, P.mots_entiers(L)) for L in T[nom]} for nom in P.TEXTES]
    tous, C, r = [z for v in pages.values() for z in v], defaultdict(list), []
    for x in P.placer(T["ZL"], carte):
        L, m = zl[x["cle"]]
        encre = P.boites(L, carte)[0][2]
        C[x["page"]].append({"cle": x["cle"], "main": x["main"], "feuille": x["feuille"], "y": x["y"] / 12, "bout": x["bout"], "mots": x["mots"],
                             "repere": x["suivie"], "ouvre": L["debut"], "ferme": x["derniere"], "mg": m[-1][0][-1] in ("m", "g"), "w": m[0][0],
                             "it": it[x["cle"]][1][0][0] if x["cle"] in it else (),
                             "encre": encre["ink"][2] - encre["ink"][0] if encre else None})
    for k, v in sorted(C.items()):
        v.sort(key=lambda l: l["cle"][1])
        z = pages[k] if len(pages[k]) >= ASSEZ else tous
        mot, moyen = mean(a for a, _ in z), mean(b for _, b in z)
        for l, n in zip(v, v[1:] + [None]):
            l["suit"] = bool(l["repere"] and n and n["cle"][1] == l["cle"][1] + 1 and n["main"] == l["main"])
            for nom, w in (("ZL", l["w"]), ("IT", l["it"]), ("sans ouverture", sans_ouverture(l["w"]))):
                g = naturelle(G, l["main"], w)
                l[nom] = g / moyen if g else None
            l["réelle"], l["rien"] = l["encre"] / mot if l["encre"] else None, l["ZL"] and 1
        r.append((v[0]["feuille"] + v[0]["main"], mot, v))
    return r


def couples(C, d, quoi="ZL", garde=lambda l, n: True):
    """Les paires du Voynich, où le premier mot est mesuré d'une certaine façon. « rien » : tous les mots valent 1, pour compter les lignes sans rien
    dire des mots. garde(ligne, suivante) : lignes dont on lit le blanc. La ligne suivante (d = 1) reste fermée avant la publication."""
    if d == 1 and quoi != "rien" and not OUVERT:
        sys.exit("Le mot de la ligne suivante ne se regarde qu'une fois le protocole publié.")
    return paires([(u, m, [dict(l, premier=l[quoi], suit=l["suit"] and garde(l, n)) for l, n in zip(v, v[1:] + [None])]) for u, m, v in C], d)


# ---------------------------------------------------------------- les essais, à l'aveugle

def compte(C, D):
    """Par scribe : les lignes qu'une autre suit dans le paragraphe, celles qu'on lit, et ce qui manque aux autres."""
    lues, r = {(x[2], x[4]) for x in D}, defaultdict(Counter)
    for c, (_, _, v) in enumerate(C):
        for q, l in enumerate(v):
            if l["repere"]:
                r[l["main"]]["en tout"] += 1
                r[l["main"]]["lues" if (c, q) in lues else "bout inconnu" if l["bout"] is None else "moins de %d mots" % MINI if l["mots"] < MINI else
                             "premier mot de la suivante inconnu" if not l["suit"] or v[q + 1]["ZL"] is None else "bord inconnu, dépassé ou trop loin"] += 1
    return r


def selon_la_place(C, D):
    """Le blanc et le premier mot changent-ils, chacun de son côté, avec la place de la ligne dans le paragraphe ? Et quel lien cela ferait-il ?"""
    ou = {"première": lambda l, n: l["ouvre"], "avant-dernière": lambda l, n: n["ferme"] and not l["ouvre"],
          "autre": lambda l, n: not (l["ouvre"] or n["ferme"])}
    B, W = defaultdict(list), defaultdict(list)
    moyenne = {c: mean([l["ZL"] for l in v if l["ZL"] and not l["ouvre"]] or [0]) for c, (_, _, v) in enumerate(C)}
    for blanc, _, c, _, q in D:
        l, n = C[c][2][q], C[c][2][q + 1]
        B[next(k for k, f in ou.items() if f(l, n))].append(blanc)
    for c, (_, _, v) in enumerate(C):
        for l, n in zip(v, v[1:]):
            if l["suit"] and n["ZL"]:
                W[next(k for k, f in ou.items() if f(l, n))].append(n["ZL"] - moyenne[c])
    N, b, w = len(D), mean(x[0] for x in D), sum(len(B[k]) * mean(W[k]) for k in B) / len(D)
    fait = sum(len(B[k]) * (mean(B[k]) - b) * (mean(W[k]) - w) for k in B) / N
    s = pstdev(x[0] for x in D) * pstdev(x for v in W.values() for x in v)
    return {"par place": {k: {"lignes": len(B[k]), "blanc": mean(B[k]), "premier mot de la ligne suivante, écart à la page": mean(W[k])} for k in B},
            "lien que ces moyennes feraient à elles seules": fait / s}


def livre(tache):
    """Un livre fabriqué : le premier mot de la ligne suivante est tiré parmi tous ceux de la même page ; verite règle le lien : un nombre, deux
    bornes entre lesquelles le tirer, ou le seul scribe qui en ait un. Le vrai mot est dans le tirage, sans que rien le signale : l'écarter ferait
    pencher la moyenne des livres à l'opposé du vrai lien, et trahirait la réponse."""
    C, D, verite, graine = tache
    alea, pages, r = random.Random(graine), defaultdict(list), []
    if isinstance(verite, tuple):
        verite = alea.uniform(*verite)
    s = pstdev(x[0] for x in D)
    for x in D:
        pages[x[2]].append(x)
    for c, v in pages.items():
        e, o = mean(x[0] for x in v), [l["ZL"] for l in C[c][2] if l["ZL"] and not l["ouvre"]]
        m, t = mean(o), pstdev(o) or 1
        k = (SEUL if C[c][2][v[0][4]]["main"] == verite else 0) if isinstance(verite, str) else verite
        for blanc, _, _, u, q in v:
            r.append((blanc, alea.choices(o, [math.exp(k * (blanc - e) / s * (w - m) / t) for w in o])[0], c, u, q))
    r = lien(r, PETITS, graine)
    return r["lien"], reponse(r)


def essais():
    C = lire()
    D = couples(C, 1, "rien")
    main, scribes = lambda x: C[x[2]][2][x[4]]["main"], compte(C, D)
    premiers = [l["ZL"] for _, _, v in C for l in v if l["ZL"] and not l["ouvre"]]
    r = {"lignes": {"lues": len(D), "pages": len({x[2] for x in D}), "feuilles": len({x[3] for x in D}), "par scribe": scribes},
         "blanc, en mots": {"en tout": pstdev(x[0] for x in D), "par scribe": {h: pstdev(x[0] for x in D if main(x) == h) for h in P.SCRIBES}},
         "premier mot, en mots": {"moyenne": mean(premiers), "écart-type": pstdev(premiers)}, "place dans le paragraphe": selon_la_place(C, D),
         "autres lignes": {"%+d" % d: lien(couples(C, d), TIRAGES) for d in AUTRES}, "livres fabriqués": {}}
    with Pool(min(4, os.cpu_count() or 1)) as p:
        noms = {v: "lien réglé à %s" % v for v in VERITES}
        noms[INDICE] = "lien tiré au hasard entre %s et %s" % INDICE
        noms.update({h: "lien réglé à %s, chez le seul scribe %s" % (SEUL, h) for h in P.SCRIBES})
        for k, v in enumerate(noms):
            t = p.map(livre, [(C, D, v, GRAINE + 1000 * k + i) for i in range(LIVRES)], 10)
            r["livres fabriqués"][noms[v]] = {"lien trouvé, moyenne": mean(a for a, _ in t), "écart-type": pstdev(a for a, _ in t),
                                                             "réponses, en %": {x: 100 * n / LIVRES for x, n in Counter(b for _, b in t).items()}}
    ecrire("ESSAIS.json", r)


# ---------------------------------------------------------------- l'épreuve

def epreuve():
    global OUVERT
    OUVERT, C = True, lire()
    D = couples(C, 1)
    r, sans = lien(D, TIRAGES), {}
    dit = reponse(r)
    for u in sorted({x[3] for x in D}):
        a = lien([x for x in D if x[3] != u], TIRAGES // 5)
        sans[u] = (a["lien"], reponse(a))
    plus = {"scribe " + h: couples(C, 1, garde=lambda l, n: l["main"] == h) for h in P.SCRIBES}
    plus["premier mot lu et coupé par IT"] = couples(C, 1, "IT")
    plus["premier mot sans son d, y ou s d'ouverture"] = couples(C, 1, "sans ouverture")
    plus["premier mot mesuré sur la photo"] = couples(C, 1, "réelle")
    plus["lignes qui ne finissent ni par m ni par g"] = couples(C, 1, garde=lambda l, n: not l["mg"])
    plus["sans la première ligne des paragraphes"] = couples(C, 1, garde=lambda l, n: not l["ouvre"])
    plus["sans l'avant-dernière ligne des paragraphes"] = couples(C, 1, garde=lambda l, n: not n["ferme"])
    ecrire("RESULTAT.json", {"réponse": dit, "mesure": r, "selon le blanc": par_classe(D),
                             "sans une feuille": {"feuilles": len(sans), "même réponse": sum(b == dit for _, b in sans.values()),
                                                  "lien, du plus faible au plus fort": [min(a for a, _ in sans.values()), max(a for a, _ in sans.values())]},
                             "lectures en plus, sans effet sur la réponse": {k: lien(v, TIRAGES) for k, v in plus.items()},
                             "autres lignes": {"%+d" % d: lien(couples(C, d), TIRAGES) for d in AUTRES}})
    print("Le scribe tenait-il déjà le mot suivant ?", dit)


if __name__ == "__main__":
    if sys.argv[1:] == ["--essais"]:
        essais()
    elif not sys.argv[1:]:
        epreuve()
    else:
        sys.exit(__doc__)

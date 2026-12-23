#!/usr/bin/env python3
"""`m` et `g` viennent surtout en bout de ligne : c'est la règle 5. Est-ce faute de place ?

1. LOIN DU BORD, dans les lignes qui s'arrêtent bien avant leurs voisines, m et g se font-ils rares ?
2. AU BORD, restait-il moins, autant ou plus de place pour les derniers mots en m ou g que pour les autres ?
3. OÙ FINIT LA LIGNE : les lignes en m ou g s'arrêtent-elles plus tôt que les autres ? Un mot raccourci la fait finir plus tôt.
La fonction « conclure » dit quand la faute de place est écartée comme cause principale, appuyée ou toujours possible.

Bibliothèque standard seule, aucun réseau. Les deux transcriptions sont lues avec le programme de l'étude 163. La position
des mots vient de la carte de Ryan Allen (CC BY 4.0).

    python3 -B place.py etalonner     places, contrôles, scribes simulés     -> ETALONNAGE.json
    python3 -B place.py mesurer       les contrôles, puis la réponse         -> RESULTAT.json
    ajouter --verifier                recalcule et compare avec le fichier déjà enregistré

« etalonner » ne dit rien de la réponse. Ses scribes simulés reçoivent les fins de ligne de chaque page mêlées : le programme ne regarde
pas quelles lignes finissent par m ou g. Les contrôles ne trient pas les lignes selon leur dernier signe. Il n'y entre que si le dernier
mot n'a qu'un signe : il change alors un peu le blanc attendu.
"""
import bisect, gzip, hashlib, json, os, random, re, sys
from collections import Counter, defaultdict
from functools import lru_cache
from multiprocessing import Pool
from statistics import median

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(RACINE, "research", "2026-12-22-regles-des-scribes"))
import regles as R  # noqa: E402

CARTE = "research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz"
TEXTES, SCRIBES = ("ZL", "IT"), ("1", "2", "3")
GRAINE, TIRAGES = 20261223, 20000
RETRAIT, AUTRE_MOT = 50, 150   # pixels : une ligne « courte » s'arrête de 50 à 150 avant ses voisines. Plus loin, un autre mot aurait souvent tenu
MOITIE = 50                    # loin du bord : taux au-dessus duquel m et g ne s'y font pas rares
LIMITE, SEUL = 58, 64          # au bord : score des trois scribes réunis, d'un scribe pris seul. En miroir, 42 et 36
LOIN, ACCORD = 300, 100        # pixels : les deux lignes repères sont à 300 au plus, et leurs bouts à 100 au plus l'un de l'autre
UN_MOT = 200                   # pixels : la place d'un mot ordinaire et de son blanc
PROCHE = 40                    # pixels : une ligne qui finit à 40 pixels au plus de ses voisines est « au bord »
MOT_COURT = 3                  # un dernier mot « court » a trois signes au plus
FREQUENT = 40                  # un blanc attendu se calcule sur 40 exemples au moins
BLANC, SERRE = 30, 15          # pixels, scribes simulés : blanc ordinaire, blanc le plus serré
FLOU, VIDE = 28, 20            # pixels, scribes simulés : erreur sur le bord droit, et vide qu'un scribe aurait rempli
PLEINES = {"1": 1.5, "2": 1.15, "3": 1.4}   # scribes simulés : m et g sont tant de fois plus fréquents dans la moitié des lignes qui a le plus
                                            # de mots. C'est ce que donnent les écarts de l'étude 163 : 5,5, 2,1 et 9,8 points
DESSIN = {"1": 0.16, "2": 0.22, "3": 1}     # scribes simulés : m et g sont tant de fois plus fréquents devant un dessin qu'au bout de la ligne
                                            # (étude 163 : 10 mots sur 426 contre 138 lignes sur 966, puis 5 sur 140 contre 128 sur 792)
ARRET = 5 / 6                               # scribes simulés : part des lignes courtes arrêtées par un dessin (5 des 6 vues en photo)
SCRIBE = {"gain": 0, "part": 0, "mini": 1, "maxi": 99, "gênées": 0, "large": 0, "pleines": False, "dessins": False, "mains": "123"}   # voir « essayer »
ESSAIS, PETITS = 500, 400      # scribes simulés : nombre d'essais, et de tirages de feuilles à chaque essai


# ------------------------------------------------------------------ la place à droite et les blancs

def mots_entiers(L):
    """Mots de la carte : elle ne coupe pas aux espaces douteux. -> [signes, séparateur avant]"""
    m = []
    for i, w in enumerate(L["mots"]):
        if i and L["seps"][i - 1] == ",":
            m[-1][0] += w
        else:
            m.append([w, L["seps"][i - 1] if i else None])
    return m


def ouvrir_la_carte():
    with gzip.open(os.path.join(RACINE, CARTE), "rt", encoding="utf-8") as f:
        return json.load(f)[1]


def boites(L, carte):
    """[(signes, séparateur avant, boîte ou None)] pour les mots de la ligne."""
    net = lambda w: "".join(s for s in w if s not in R.DOUTEUX)
    r = []
    for k, (w, s) in enumerate(mots_entiers(L)):
        c = carte.get("%s.%d.w%d" % (L["page"], L["num"], k + 1))
        r.append((w, s, c if c and re.sub("[^a-z]", "", c["eva"]) == net(w) else None))
    return r


def placer(lignes, carte):
    """Une fiche par ligne : hauteur, bout du dernier mot, bout de l'avant-dernier, blancs."""
    fiches = []
    for L in lignes:
        b = boites(L, carte)
        places = [c for _, _, c in b if c]
        if not places:
            continue
        image, n = places[-1]["image"], len(b)
        b = [(w, s, c["ink"] if c and c["image"] == image else None) for w, s, c in b]
        droite = [c for _, _, c in b if c][-3:]
        sur = n > 1 and L["seps"][-1] == "."       # un espace sûr devant le dernier mot : ni douteux, ni pris par un dessin
        blancs = []                                # (pixels, signe d'avant, signe d'après, ce qui suit le mot)
        for i in range(1, n):
            (u, _, p), (v, s, q) = b[i - 1], b[i]
            if s == "." and p and q:
                blancs.append((q[0] - p[2], u[-1], v[0], b[i + 1][1] if i + 1 < n else "bout" if sur else "doute"))
        fiches.append({"cle": (L["page"], L["num"]), "main": L["main"], "feuille": L["feuille"], "page": (L["page"], image),
                       "suivie": L["retour"], "derniere": L["fin"] and L["fin_nette"], "signes": len(b[-1][0]), "mots": n,
                       "y": sum(y0 + y1 for _, y0, _, y1 in droite) * 6 // len(droite),   # en douzièmes de pixel : sans arrondi
                       "depart": b[-1][2][0] if b[-1][2] else None, "bout": b[-1][2][2] if b[-1][2] else None,
                       "avant": b[-2][2][2] if sur and b[-2][2] else None, "blancs": blancs,
                       "largeur": b[-1][2][2] - b[0][2][0] if b[0][2] and b[-1][2] and "|" not in L["seps"] else None})
    return fiches


def deux_reperes(x, reperes):
    """Les deux lignes repères les plus proches en hauteur, autres que x : [(distance, bout, clé)]. À distance égale, le bout le plus à gauche."""
    d = sorted((abs(z["y"] - x["y"]), z["bout"], z["cle"]) for z in reperes if z is not x and abs(z["y"] - x["y"]) <= 12 * LOIN)[:2]
    return d if len(d) == 2 else None


def bord(d):
    """Le bord droit est la moyenne des bouts des deux repères, s'ils s'accordent. d : [(distance, bout, ...)] ou None."""
    return (d[0][1] + d[1][1]) / 2 if d and abs(d[0][1] - d[1][1]) <= ACCORD else None


def mesurer_les_places(fiches):
    """Les repères sont les deux lignes suivies les plus proches sur la même photo. Ils donnent le bord, puis la place avant le dernier
    mot et le reste après lui. Retrait : la ligne s'arrête à combien de pixels avant ses deux repères, comptés jusqu'au moins avancé ?
    Dernier blanc : sa largeur moins celle qu'on attend entre ces deux signes au milieu des lignes du même scribe."""
    pages, milieu = defaultdict(list), defaultdict(list)
    for x in fiches:
        pages[x["page"]].append(x)
        milieu[x["main"]] += [b for b in x["blancs"] if b[3] == "."]
    for v in pages.values():
        reperes = [x for x in v if x["suivie"] and x["bout"] is not None]
        for x in v:
            d = deux_reperes(x, reperes)
            x["reperes"] = d and [(cle, bout) for _, bout, cle in d]
            x["bord"] = bord(d)
            x["place"] = x["bord"] - x["avant"] if x["bord"] is not None and x["avant"] is not None else None
            x["reste"] = x["bord"] - x["bout"] if x["bord"] is not None and x["bout"] is not None else None
            x["retrait"] = min(d[0][1], d[1][1]) - x["bout"] if d and x["bout"] is not None else None
    attendu = {}
    for h, v in milieu.items():
        moyenne = sum(b[0] for b in v) / len(v) if v else 0
        ecarts = []
        for i in (1, 2):
            d = defaultdict(list)
            for b in v:
                d[b[i]].append(b[0])
            ecarts.append({s: sum(x) / len(x) - moyenne for s, x in d.items() if len(x) >= FREQUENT})
        attendu[h] = lambda b, m=moyenne, e=ecarts: m + e[0].get(b[1], 0) + e[1].get(b[2], 0)
    for x in fiches:
        x["blancs"] = [(b[0] - attendu[x["main"]](b), b[3]) for b in x["blancs"]]
        x["blanc"] = x["blancs"][-1][0] if x["blancs"] and x["blancs"][-1][1] == "bout" else None
    return fiches


def mesurees(fiches, h):
    """{page: lignes du scribe suivies d'une autre du même paragraphe, et dont la place est connue}"""
    P = defaultdict(list)
    for x in fiches:
        if x["main"] == h and x["suivie"] and x["place"] is not None:
            P[x["page"]].append(x)
    return P


def finies(fiches, h):
    """{page: lignes suivies du scribe, dont on connaît le bord et le bout}"""
    P = defaultdict(list)
    for x in fiches:
        if x["main"] == h and x["suivie"] and x["reste"] is not None:
            P[x["page"]].append(x)
    return P


def finales(T):
    """{texte: {(page, ligne): les deux derniers signes du dernier mot}}"""
    return {n: {(L["page"], L["num"]): tuple(mots_entiers(L)[-1][0][-2:]) for L in T[n]} for n in TEXTES}


def en_mg(z):
    """Le mot finit-il par m ou g ? None si la ligne manque ou si son dernier signe est illisible."""
    return None if not z or z[-1] in R.DOUTEUX else z[-1] in ("m", "g")


def en_m(z):
    """Fini par m, comparé aux fins autres que m et g."""
    return None if en_mg(z) is None or z[-1] == "g" else z[-1] == "m"


def am_ou_arl(z):
    """Vrai pour `am`, faux pour `ar` et `al`, à peu près aussi larges. None pour les autres fins."""
    return True if z == ("a", "m") else False if z in (("a", "r"), ("a", "l")) else None


# ------------------------------------------------------------------ au bord : le score et sa fourchette

def comparer_page(v):
    """v : (place, marquée ou non). -> somme, sur les lignes marquées, de la part des autres qui avaient plus de place ; nombre."""
    autres = sorted(p for p, m in v if not m)
    n = len(autres)
    if not n:
        return 0.0, 0
    s = [(2 * n - bisect.bisect_left(autres, p) - bisect.bisect_right(autres, p)) / (2 * n) for p, m in v if m]
    return sum(s), len(s)


def ecart_page(v):
    """v : (valeur, marquée ou non). -> somme, sur les lignes marquées, de leur écart à la moyenne des autres ; nombre."""
    autres, s = [p for p, m in v if not m], [p for p, m in v if m]
    return (sum(s) - len(s) * sum(autres) / len(autres), len(s)) if autres else (0.0, 0)


@lru_cache(maxsize=None)
def tirages(n, combien, graine):
    alea = random.Random(graine)
    return [[int(alea.random() * n) for _ in range(n)] for _ in range(combien)]


def refaire(comptes, tirage, calcul):
    """La mesure refaite pour chaque tirage de feuilles. comptes : un n-uplet par feuille."""
    colonnes = [c.__getitem__ for c in zip(*comptes)]
    return [calcul([sum(map(c, f)) for c in colonnes]) for f in tirage]


def milieu_95(v, chiffres=1):
    """Les 95 % du milieu, arrondis. C'est sur ces bornes arrondies qu'on décide."""
    v = sorted(x for x in v if x is not None)
    return [round(v[int(0.025 * len(v))], chiffres) + 0.0, round(v[min(len(v) - 1, int(0.975 * len(v)))], chiffres) + 0.0]


cent = lambda t: 100 * t[0] / t[1] if t[1] else None
moyenne = lambda t: t[0] / t[1] if t[1] else None


def par_feuille(P, valeur, marque, par_page=comparer_page):
    """Une mesure faite page par page, réunie par feuille pliée. -> [[somme, nombre]] des feuilles qui ont une comparaison ; lignes."""
    d, lignes = defaultdict(lambda: [0.0, 0]), 0
    for v in P.values():
        c = [(valeur(x), marque(x)) for x in v]
        c = [x for x in c if x[0] is not None and x[1] is not None]
        lignes += len(c)
        s, n = par_page(c)
        if n:
            d[v[0]["feuille"]][0] += s
            d[v[0]["feuille"]][1] += n
    return [x for _, x in sorted(d.items())], lignes


la_place = lambda x: x["place"]
la_fin = lambda x: None if x["reste"] is None else -x["reste"]      # de combien la ligne dépasse le bord


def bilan(h, P, valeur, marque, par_page=comparer_page, calcul=cent):
    c, lignes = par_feuille(P, valeur, marque, par_page)
    t = [sum(x) for x in zip(*c)] or [0.0, 0]
    r = {"lignes": lignes, "comparées": t[1], "feuilles": len(c), "valeur": round(calcul(t), 1) + 0.0 if t[1] else None, "marge": None}
    if len(c) >= R.MIN_FEUILLES:
        sans = [calcul([t[0] - x[0], t[1] - x[1]]) for x in c]
        r["marge"] = milieu_95(refaire(c, tirages(len(c), TIRAGES, GRAINE + int(h)), calcul))
        r["sans une feuille, de"] = [round(min(sans), 1) + 0.0, round(max(sans), 1) + 0.0]
    return r


def score(h, P, marque, valeur=la_place):
    """Sur 100 comparaisons dans la page, combien de fois la ligne marquée avait moins de place que l'autre. 50 : aucun lien.
    Avec la_fin : combien de fois elle s'arrête plus tôt."""
    return bilan(h, P, valeur, marque)


def score_commun(pages, marque, valeur=la_place):
    """Moyenne des scores des trois scribes. Les feuilles sont tirées au sort chez chacun."""
    c = {h: par_feuille(P, valeur, marque)[0] for h, P in pages.items()}
    if any(len(x) < R.MIN_FEUILLES for x in c.values()):
        return {"valeur": None, "marge": None}
    r = [refaire(x, tirages(len(x), TIRAGES, GRAINE + int(h)), cent) for h, x in c.items()]
    return {"valeur": round(sum(cent([sum(y) for y in zip(*x)]) for x in c.values()) / len(c), 1), "marge": milieu_95([sum(x) / len(x) for x in zip(*r)])}


# ------------------------------------------------------------------ loin du bord : le taux

def lignes_du_bord(fiches, h):
    """{page: lignes du scribe dont le retrait est connu}, suivies ou dernières d'un paragraphe."""
    P = defaultdict(list)
    for x in fiches:
        if x["main"] == h and x["retrait"] is not None and (x["suivie"] or x["derniere"]):
            P[x["page"]].append(x)
    return P


def compter(P, marque, sorte="suivie", seuil=RETRAIT, plafond=AUTRE_MOT):
    """Lignes courtes de cette sorte (« suivie » : au milieu d'un paragraphe ; « derniere »). Combien finissent par m ou g, et combien
    en attendre si elles faisaient comme les autres lignes suivies de la page ? -> [[observées, attendues]] par feuille ; lignes."""
    d, lignes = defaultdict(lambda: [0, 0.0]), 0
    for v in P.values():
        v = [(x, marque(x)) for x in v]
        autres = [m for x, m in v if m is not None and x["suivie"] and x["retrait"] < seuil]
        courtes = [m for x, m in v if m is not None and x[sorte] and seuil <= x["retrait"] < plafond]
        if autres and courtes:
            lignes += len(courtes)
            d[v[0][0]["feuille"]][0] += sum(courtes)
            d[v[0][0]["feuille"]][1] += len(courtes) * sum(autres) / len(autres)
    return [x for _, x in sorted(d.items())], lignes


def taux(comptes):
    """comptes : {scribe: (comptes par feuille, lignes)}. Sur 100 fins en m ou g attendues, combien sont là ? 100 : autant que dans les
    autres lignes. 0 : aucune. Les feuilles sont tirées au sort chez chaque scribe, puis tout est additionné. Pas de valeur commune si un
    scribe a trop peu de feuilles."""
    t = [sum(x) for x in zip(*(x for c, _ in comptes.values() for x in c))] or [0, 0.0]
    r = {"lignes": sum(n for _, n in comptes.values()), "en m ou g": t[0], "attendues": round(t[1], 1),
         "feuilles": [len(c) for c, _ in comptes.values()], "valeur": None, "marge": None}
    assez = all(len(c) >= R.MIN_FEUILLES for c, _ in comptes.values())
    if t[1] and (assez or len(comptes) == 1):
        r["valeur"] = round(cent(t), 1)
    if t[1] and assez:
        tires = [refaire(c, tirages(len(c), TIRAGES, GRAINE + int(h)), tuple) for h, (c, _) in comptes.items()]
        r["marge"] = milieu_95([cent([sum(x) for x in zip(*y)]) for y in zip(*tires)])
    return r


# ------------------------------------------------------------------ les réponses. Marges : celles de ZL, puis celles de IT

def rares(marges):
    """1. Loin du bord, m et g se font-ils rares ? marges : celles du taux."""
    if None in marges:
        return "abstention"
    if all(m[0] > MOITIE for m in marges):
        return "non"
    return "oui" if all(m[0] <= MOITIE and m[1] < 100 for m in marges) else "indécis"


def quelle_place(marges, limite):
    """2. Au bord, moins de place, autant ou plus ? marges : celles du score de la place. limite : 58 pour les trois scribes, et 42 en miroir."""
    if None in marges:
        return "abstention"
    if all(m[0] > 50 and m[1] >= limite for m in marges):
        return "moins"
    if all(m[1] < 50 and m[0] <= 100 - limite for m in marges):
        return "plus"
    return "autant" if all(100 - limite < m[0] and m[1] < limite for m in marges) else "indécis"


def quelle_fin(marges):
    """3. Les lignes en m ou g s'arrêtent-elles plus tôt que les autres, ou plus loin ? marges : celles du score de la fin."""
    if None in marges:
        return "abstention"
    if any(m[0] > 50 for m in marges):
        return "plus tôt" if all(m[0] > 50 for m in marges) else "indécis"
    return "plus loin" if all(m[1] < 50 for m in marges) else "pareil"


def au_bord(commun, seuls):
    """commun : marges du score commun. seuls : les mêmes, pour chaque scribe. -> réponse commune, réponse de chacun. Un scribe seul ne peut
    dire que « moins » ou « plus ». S'il le dit, un « autant » commun devient « indécis »."""
    d = {h: quelle_place(m, SEUL) for h, m in seuls.items()}
    q = "abstention" if "abstention" in d.values() else quelle_place(commun, LIMITE)
    net = lambda x: x in ("moins", "plus")
    return "indécis" if q == "autant" and any(map(net, d.values())) else q, {h: x if net(x) or x == "abstention" else "rien à conclure" for h, x in d.items()}


def conclure(un, deux, trois):
    """La faute de place. « Moins de place » ne suffit pas à l'appuyer : un scribe qui allonge des mots courts pour remplir la ligne le donne
    aussi. S'il ajoute un signe entier, ses lignes ne s'arrêtent pas plus tôt. « Oui » à la question 1 ne suffit pas non plus : un dessin a pu
    arrêter les lignes courtes, et m et g sont rares devant un dessin."""
    if "abstention" in (un, deux, trois):
        return "abstention"
    if un == "non" and deux == "autant" and trois in ("pareil", "plus loin"):
        return "écartée comme cause principale"
    return "appuyée" if deux == "moins" and trois == "plus tôt" else "toujours possible"


def trois_mesures(fiches, marques):
    """Les trois mesures, les trois réponses et la conclusion. marques : {texte: ce qui dit si une ligne finit par m ou g}."""
    bords, pages, fins = ({h: lignes(fiches, h) for h in SCRIBES} for lignes in (lignes_du_bord, mesurees, finies))
    r = {"loin du bord, taux": {n: taux({h: compter(bords[h], m) for h in SCRIBES}) for n, m in marques.items()},
         "au bord, score de la place": {n: score_commun(pages, m) for n, m in marques.items()},
         "au bord, score de la place, chaque scribe": {"scribe " + h: {n: score(h, pages[h], m) for n, m in marques.items()} for h in SCRIBES},
         "où finit la ligne, score": {n: score_commun(fins, m, la_fin) for n, m in marques.items()}}
    lire = lambda x: [y["marge"] for y in x.values()]
    commun, seuls = lire(r["au bord, score de la place"]), {h: lire(r["au bord, score de la place, chaque scribe"]["scribe " + h]) for h in SCRIBES}
    q = (rares(lire(r["loin du bord, taux"])), au_bord(commun, seuls)[0], quelle_fin(lire(r["où finit la ligne, score"])))
    r["réponses"] = {"1. loin du bord, m et g se font-ils rares ?": q[0], "2. au bord, moins de place, autant ou plus ?": q[1],
                     "3. leurs lignes s'arrêtent-elles plus tôt, pareil ou plus loin ?": q[2], "au bord, chaque scribe": au_bord(commun, seuls)[1]}
    return {**r, "la faute de place est": conclure(*q)}


# ------------------------------------------------------------------ étalonnage : contrôles

def difference(h, A, B):
    """Moyenne de A moins moyenne de B, deux listes de (feuille, valeur), et sa marge."""
    d = defaultdict(lambda: [0.0, 0, 0.0, 0])
    for i, v in ((0, A), (2, B)):
        for f, x in v:
            d[f][i] += x
            d[f][i + 1] += 1
    c, t = [x for _, x in sorted(d.items())], [sum(x) for x in zip(*d.values())]
    if not c or not t[1] or not t[3]:
        return None
    calcul = lambda t: t[0] / t[1] - t[2] / t[3] if t[1] and t[3] else None
    return {"valeurs": [round(t[0] / t[1], 1), round(t[2] / t[3], 1)], "nombres": [t[1], t[3]], "écart": round(calcul(t), 1),
            "marge": milieu_95(refaire(c, tirages(len(c), TIRAGES, GRAINE + int(h)), calcul)) if len(c) >= R.MIN_FEUILLES else None}


def controles(fiches, h):
    """1. Un dernier mot court va-t-il là où la mesure dit que la place manque ?
    2. Le scribe serrait-il son dernier blanc au bout des lignes suivies, plus qu'à la fin des paragraphes, où la place abonde ?"""
    miens = [x for x in fiches if x["main"] == h and x["blanc"] is not None]
    a = score(h, mesurees(fiches, h), lambda x: x["signes"] <= MOT_COURT)
    b = difference(h, [(x["feuille"], x["blanc"]) for x in miens if x["suivie"]],
                   [(x["feuille"], x["blanc"]) for x in miens if x["derniere"] and (x["reste"] or 0) >= UN_MOT])
    return {"dernier mot court": a, "dernier blanc, bout des lignes suivies moins fin des paragraphes": b,
            "réussis": bool(a["marge"] and b and b["marge"] and a["marge"][0] > SEUL and b["marge"][1] < 0)}


def blancs_des_lignes_courtes(fiches, scribes=SCRIBES):
    """Dans les lignes courtes, le scribe manquait-il de place ? Dernier blanc des autres lignes suivies moins dernier blanc des courtes,
    trois scribes réunis. Négatif : il serrait moins dans les courtes. Un blanc serré suffit à raccourcir la ligne. On choisit donc les
    courtes de deux façons : telles qu'elles finissent, puis comme si leur dernier blanc avait été normal. La vérité est entre les deux.
    « Gênées » : la part des courtes qu'il faudrait supposer serrées comme les autres, si le reste l'était comme aux fins de paragraphe."""
    v = [((x["main"], x["feuille"]), x["blanc"], x["retrait"]) for x in fiches
         if x["main"] in scribes and x["suivie"] and x["blanc"] is not None and x["retrait"] is not None]
    fins = [((x["main"], x["feuille"]), x["blanc"]) for x in fiches
            if x["main"] in scribes and x["derniere"] and x["blanc"] is not None and (x["reste"] or 0) >= UN_MOT]

    def genees(t):
        a, b, c = (moyenne(t[i:i + 2]) for i in (0, 2, 4))
        return None if None in (a, b, c) or a == c else 100 * (b - c) / (a - c)
    r = {"fins de paragraphe": round(sum(b for _, b in fins) / len(fins), 1)}
    for nom, retrait in (("telles qu'elles finissent", lambda b, x: x), ("comme si leur dernier blanc avait été normal", lambda b, x: x + b)):
        A, B = [(f, b) for f, b, x in v if retrait(b, x) < RETRAIT], [(f, b) for f, b, x in v if RETRAIT <= retrait(b, x) < AUTRE_MOT]
        d = defaultdict(lambda: [0.0, 0] * 3)
        for i, w in enumerate((A, B, fins)):
            for f, b in w:
                d[f][2 * i] += b
                d[f][2 * i + 1] += 1
        c = [x for _, x in sorted(d.items())]
        r[nom] = {**difference("0", A, B), "gênées, sur 100": {"valeur": round(genees([sum(x) for x in zip(*c)])),
                                                              "marge": milieu_95(refaire(c, tirages(len(c), TIRAGES, GRAINE), genees), 0)}}
    if scribes == SCRIBES:
        r["réussi"] = all(x["marge"][1] < 0 for x in r.values() if isinstance(x, dict))
    return r


def blanc_devant_un_dessin(fiches, h):
    """Blanc devant le mot qui touche un dessin, moins blancs du milieu des lignes, chez le même scribe."""
    v = [(x["feuille"], *b) for x in fiches if x["main"] == h for b in x["blancs"]]
    return difference(h, [(f, b) for f, b, s in v if s == "|"], [(f, b) for f, b, s in v if s == "."])


def deux_tiers(v):
    """Le tiers des lignes le plus serré et le tiers le plus large. v : lignes triées de la moins de place à la plus de place."""
    k = (len(v) + 1) // 3 if len(v) > 1 else 0
    return v[:k], v[k:len(v) - k], v[len(v) - k:]


def bords_reguliers(T, carte, h):
    """Le scribe ajustait-il ses lignes au bord ? Paragraphes de quatre lignes au moins, sans dessin. Sur 100 lignes suivies, combien
    finissent à PROCHE pixels au plus du bord donné par leurs deux voisines du paragraphe : dans le manuscrit, puis quand les
    mêmes mots, dans le même ordre, sont écrits à la suite jusqu'à la même largeur."""
    paragraphes, manuscrit, suite = [], [], []
    for L in T["ZL"]:
        if L["main"] == h:
            if not L["suite"]:
                paragraphes.append([])
            if paragraphes:
                b = [c and c["ink"] for _, _, c in boites(L, carte)]
                paragraphes[-1].append((L, [c for c in b if c], b[-1][2] if b[-1] and L["retour"] else None))

    def restes(fins):
        for i, x in fins:
            d = sorted((abs(i - j), y) for j, y in fins if j != i)[:2]
            z = bord(d if len(d) == 2 else None)
            if z is not None:
                yield z - x
    for p in paragraphes:
        if len(p) < 4 or any("|" in L["seps"] or not b for L, b, _ in p):
            continue
        manuscrit += restes([(i, x) for i, (_, _, x) in enumerate(p) if x is not None])
        largeurs = sorted(b[-1][2] - b[0][0] for L, b, _ in p if L["retour"])
        colonne, x, fins = largeurs[int(0.9 * (len(largeurs) - 1))], 0, []
        for w in (c[2] - c[0] for _, b, _ in p for c in b):
            if x and x + SERRE + w > colonne:
                fins.append(x)
                x = w
            else:
                x += (BLANC if x else 0) + w
        suite += restes(list(enumerate(fins)))
    part = lambda v: {"lignes": len(v), "sur 100": round(100 * sum(abs(z) <= PROCHE for z in v) / len(v))}
    return {"manuscrit": part(manuscrit), "mêmes mots écrits à la suite": part(suite)}


# ------------------------------------------------------------------ étalonnage : ce que m fait gagner, et scribes simulés

def mots_du_milieu(T, carte, h):
    """(largeur en pixels, signes) de chaque mot qui n'est ni le premier ni le dernier de sa ligne."""
    return [(c["ink"][2] - c["ink"][0], tuple(w)) for L in T["ZL"] if L["main"] == h for w, _, c in boites(L, carte)[1:-1] if c]


def gain_du_m(M):
    """Largeur d'un mot en `am`, moins celle du mot de même début fini par `aiin`, `ain`, `ar` ou `al`. Au milieu des lignes."""
    G, r = defaultdict(list), {}
    for w, t in M:
        G["".join(t)].append(w)
    for fin in ("aiin", "ain", "ar", "al"):
        d = []
        for t, v in G.items():
            o = G.get(t[:-2] + fin, []) if t.endswith("am") else []
            if len(o) >= 2:
                d += [x - sum(o) / len(o) for x in v]
        r["am contre " + fin] = {"mots": len(d), "écart en pixels": round(sum(d) / len(d)) if d else None}
    return r


def lignes_raccourcies(M, colonne, gain, lignes=60000):
    """Des mots tirés au hasard sont écrits à la suite. Celui qui dépasse le bord n'y tient que raccourci. -> sur 100 lignes,
    combien peuvent au plus finir ainsi. gain : pixels gagnés selon le mot, ou None."""
    alea, x, n, r = random.Random(GRAINE), 0, 0, 0
    while n < lignes:
        w, t = M[int(alea.random() * len(M))]
        depasse = x + (SERRE if x else 0) + w - colonne
        if depasse <= 0:
            x += (BLANC if x else 0) + w
            continue
        n += 1
        court = depasse <= (gain(t) or 0)
        r += court
        x = 0 if court else w
    return round(100 * r / lignes, 1)


def distribuer(alea, fins, bon, part, poids):
    """Donne à chaque ligne une fin de la page, prise au hasard. Un m ou g va, `part` fois sur une, à une ligne tirée au sort parmi les
    bonnes. Sinon, à n'importe laquelle. Une ligne a d'autant plus de chances que son poids est grand. -> fin de chaque ligne, et si elle a
    été raccourcie."""
    n = len(bon)
    libres, r, courte = list(range(n)), [None] * n, [False] * n
    for j in sorted(alea.sample(fins, n), key=lambda j: not any(j)):
        choix = [k for k in libres if bon[k]] if any(j) and alea.random() < part else []
        parmi = choix or libres
        i = alea.choices(parmi, [poids[k] for k in parmi] if any(j) else None)[0]
        libres.remove(i)
        r[i], courte[i] = j, bool(choix)
    return r, courte


def lignes_a_redistribuer(fiches, F):
    """Par page et par scribe : ses lignes suivies au retrait connu, et les fins de TOUTES ses lignes suivies, rangées par ordre
    alphabétique. On ne sait plus de quelle ligne elles viennent. Une fin : (en m ou g dans ZL ?, dans IT ?)."""
    fins, groupes = defaultdict(list), defaultdict(list)
    for x in fiches:
        if x["main"] in SCRIBES and x["suivie"]:
            fins[x["cle"][0], x["main"]].append(tuple(en_mg(F[n].get(x["cle"])) for n in TEXTES))
            if x["retrait"] is not None:
                groupes[x["page"], x["main"]].append(x)
    return [(v, sorted(fins[page[0], h], key=repr)) for (page, h), v in sorted(groupes.items())]


def essayer(cas):
    """Un manuscrit simulé, jugé avec la règle de l'épreuve, ESSAIS fois. Le mot du manuscrit est pris pour le mot entier. S'il dépasse le bord,
    que le scribe voyait à FLOU pixels de celui de la mesure, et s'il a de `mini` à `maxi` signes, un m ou g peut le raccourcir : la ligne finit
    `gain` pixels plus tôt. Si `gain` est négatif, le scribe remplit : quand il reste plus de VIDE pixels, un m ou g allonge le mot. Cela vaut pour
    `part` m et g sur un, chez les scribes `mains`. Les autres vont au hasard. Une ligne courte était arrêtée par un obstacle invisible `gênées`
    fois sur une : son mot dépassait alors aussi souvent que dans une ligne ordinaire. Toute ligne en m ou g finit `large` pixels plus loin.
    Si `pleines`, m et g viennent plus souvent dans les lignes de la page qui ont le plus de mots. Si `dessins`, ils évitent les lignes courtes
    arrêtées par un dessin comme ils évitent les dessins à l'intérieur des lignes."""
    global TIRAGES
    TIRAGES = PETITS                                         # chaque cas est joué dans un autre processus
    groupes, s = cas[0], {**SCRIBE, **cas[1]}
    gain = s["gain"]
    alea, c, somme, places = random.Random(GRAINE), Counter(), [0.0, 0.0, 0.0], [0, 0]
    reste = lambda x: x["retrait"] if x["reste"] is None else x["reste"]
    ordinaires = {h: [x["reste"] for v, _ in groupes for x in v if x["main"] == h and x["reste"] is not None and x["retrait"] < RETRAIT] for h in SCRIBES}
    def chances(v):
        m = median(x["mots"] for x in v)
        return [PLEINES[x["main"]] if x["mots"] > m else 1 if x["mots"] < m else (1 + PLEINES[x["main"]]) / 2 for x in v]
    poids = [chances(v) if s["pleines"] else [1] * len(v) for v, _ in groupes]
    for _ in range(ESSAIS):
        fin, bouts, neuves = {}, {}, []
        for (v, fins), p in zip(groupes, poids):
            vu = [(alea.choice(ordinaires[x["main"]]) if x["retrait"] >= RETRAIT and alea.random() < s["gênées"] else reste(x)) + alea.gauss(0, FLOU) for x in v]
            if s["dessins"]:
                p = [z * (DESSIN[x["main"]] if x["retrait"] >= RETRAIT and alea.random() < ARRET else 1) for x, z in zip(v, p)]
            bon = [(z > VIDE if gain < 0 else z < 0) and s["mini"] <= x["signes"] <= s["maxi"] for x, z in zip(v, vu)]
            r, change = distribuer(alea, fins, bon, s["part"] if v[0]["main"] in s["mains"] else 0, p)
            places[0] += sum(change)
            places[1] += sum(map(any, r))
            for x, j, k in zip(v, r, change):
                fin[x["cle"]], bouts[x["cle"]] = j, x["bout"] - gain * k + s["large"] * any(j)
        for v, _ in groupes:
            for x in v:                                      # les voisines aussi ont pu changer
                (a, b), y = (bouts.get(k, z) for k, z in x["reperes"]), bouts[x["cle"]]
                e = bord([(0, a), (0, b)])
                neuves.append({**x, "retrait": min(a, b) - y, "reste": None if e is None else e - y, "place": None if e is None or x["avant"] is None else e - x["avant"]})
        r = trois_mesures(neuves, {n: lambda x, k=k: fin[x["cle"]][k] for k, n in enumerate(TEXTES)})
        for q, x in [*list(r["réponses"].items())[:3], ("la faute de place est", r["la faute de place est"])]:
            c[q, x] += 1
        for i, q in enumerate(("loin du bord, taux", "au bord, score de la place", "où finit la ligne, score")):
            somme[i] += (r[q]["ZL"]["valeur"] or 0) / ESSAIS
    sur = lambda q, *x: {y: round(100 * c[q, y] / ESSAIS, 1) for y in x}
    return {"m et g que la place décide, sur 100": round(100 * places[0] / places[1]),
            "taux": round(somme[0]), "score de la place": round(somme[1], 1), "score de la fin": round(somme[2], 1),
            **{q: sur(q, *x, "indécis") for q, x in zip(r["réponses"], (("oui", "non"), ("moins", "autant", "plus"), ("plus tôt", "pareil", "plus loin")))},
            "la faute de place est": sur("la faute de place est", "écartée comme cause principale", "toujours possible", "appuyée")}


def simuler(fiches, F):
    """Les scribes simulés. -> {ce qui se passe: {détail: ce que l'épreuve répond, sur 100 essais}}"""
    larges, pleines, habitude = {"large": 5}, {"pleines": True}, {"large": -33}
    cas = {("la place ne manque pas", nom): x for nom, x in (
        ("elle ne compte pas", {}), ("m et g plus larges de 5 pixels", larges),
        ("m et g plus larges de 5 pixels, plus fréquents dans les lignes à beaucoup de mots", {**larges, **pleines}),
        ("m et g plus larges de 5 pixels, plus fréquents dans les lignes à beaucoup de mots, rares dans les lignes arrêtées par un dessin", {**larges, **pleines, "dessins": True}),
        ("m et g plus étroits de 5 pixels", {"large": -5}),
        ("l'habitude ôte 33 pixels à tout mot en m ou g", habitude),
        ("l'habitude ôte 33 pixels, m et g plus fréquents dans les lignes à beaucoup de mots", {**habitude, **pleines}),
        ("l'habitude ôte 33 pixels, m et g plus fréquents dans les lignes à beaucoup de mots, rares dans les lignes arrêtées par un dessin", {**habitude, **pleines, "dessins": True}),
        *(("le scribe remplit la ligne, 33 pixels ajoutés, mots de " + nom, {"gain": -33, "part": 1, "maxi": maxi})
          for nom, maxi in (("toute longueur", 99), ("quatre signes au plus", 4), ("trois signes au plus", 3))),
        *(("le scribe remplit la ligne, %d pixels ajoutés, mots de trois signes au plus" % ajout, {"gain": -ajout, "part": 1, "maxi": 3}) for ajout in (20, 15, 10)))}
    courtes = {0: "aucune ligne courte gênée", 1 / 2: "une ligne courte sur deux gênée", 2 / 3: "deux lignes courtes sur trois gênées", 1: "toutes les lignes courtes gênées"}
    for part, combien in ((1, "la place explique tout"), (.5, "la place explique une fin sur deux")):
        for mini, mots, gains in ((1, "mots de toute longueur", (20, 30, 40)), (3, "mots de trois signes et plus", (20, 30, 40)),
                                  (4, "mots de quatre signes et plus", (20, 30, 40)), (5, "mots de cinq signes et plus", (20, 66))):
            for gain in gains:
                for genees in (0, 1 / 2, 2 / 3, 1) if (mini, gain) == (3, 20) else (0, 1 / 2):
                    cas[combien, "%s, %d pixels gagnés, %s" % (mots, gain, courtes[genees])] = {"gain": gain, "part": part, "mini": mini, "gênées": genees}
    for h in SCRIBES:
        for mini, mots, genees in ((1, "mots de toute longueur", 0), (3, "mots de trois signes et plus", 1 / 2)):
            cas["la place explique tout chez un seul scribe", "scribe %s, %s, 20 pixels gagnés, %s" % (h, mots, courtes[genees])] = {
                "gain": 20, "part": 1, "mini": mini, "gênées": genees, "mains": h}
    groupes = lignes_a_redistribuer(fiches, F)
    with Pool(3) as piscine:
        v = piscine.map(essayer, [(groupes, x) for x in cas.values()], chunksize=1)
    r = {}
    for (a, b), x in zip(cas, v):
        r.setdefault(a, {})[b] = x
    return r


def etalonner():
    T, carte = {n: R.lire(n) for n in TEXTES}, ouvrir_la_carte()
    fiches, F = mesurer_les_places(placer(T["ZL"], carte)), finales(T)
    r = {"graine": GRAINE, "limites": {"loin du bord, pixels": [RETRAIT, AUTRE_MOT], "loin du bord, taux": MOITIE, "au bord, les trois scribes réunis": LIMITE,
                                       "au bord, un scribe pris seul": SEUL},
         "effectifs": {}, "contrôles": {}, "lignes qui finissent au bord": {}, "ce que m fait gagner": {}}
    quantiles = lambda v: [round(sorted(v)[int(q * len(v))]) for q in (0.1, 0.5, 0.9)]
    for h in SCRIBES:
        P, B, Q, M, suivies = mesurees(fiches, h), lignes_du_bord(fiches, h), finies(fiches, h), mots_du_milieu(T, carte, h), [L for L in T["ZL"] if L["main"] == h and L["retour"]]
        signe, x, bords, courtes = sum(w for w, _ in M) / sum(len(t) for _, t in M), [y for v in P.values() for y in v], [y for v in B.values() for y in v], {}
        tous, mg = Counter(L["page"] for L in suivies), [Counter(L["page"] for L in suivies if en_mg(F[n].get((L["page"], L["num"])))) for n in TEXTES]
        attendues = lambda lignes: [round(sum(m[y["page"][0]] / tous[y["page"][0]] for y in lignes), 1) for m in mg]
        for sorte, nom, plafond in (("suivie", "au milieu du paragraphe", AUTRE_MOT), ("derniere", "à la fin du paragraphe", float("inf"))):
            v = [y for y in bords if y[sorte]]
            c = [y for y in v if RETRAIT <= y["retrait"] < plafond]
            courtes[nom] = {"lignes": len(v), "courtes": len(c), "feuilles": len({y["feuille"] for y in c}), "écartées, plus courtes encore": sum(y["retrait"] >= plafond for y in v)}
        courtes["au milieu du paragraphe"]["en m ou g attendues dans les courtes"] = attendues([y for y in bords if y["suivie"] and RETRAIT <= y["retrait"] < AUTRE_MOT])
        compte = lambda P: {"lignes": sum(map(len, P.values())), "pages": len(P), "feuilles": len({v[0]["feuille"] for v in P.values()}), "en m ou g attendues": attendues([y for v in P.values() for y in v])}
        r["effectifs"]["scribe " + h] = {
            "lignes suivies": len(suivies), "largeur d'un signe": round(signe), "loin du bord": courtes,
            "au bord": {**compte(P), "place avant le dernier mot, 10-50-90 sur 100": quantiles([y["place"] for y in x])},
            "où finit la ligne": {**compte(Q), "reste après le dernier mot, 10-50-90 sur 100": quantiles([y["reste"] for v in Q.values() for y in v])}}
        r["contrôles"]["scribe " + h] = {**controles(fiches, h),
                                         "blanc devant un dessin moins milieu des lignes": blanc_devant_un_dessin(fiches, h),
                                         "dernier blanc, lignes courtes": blancs_des_lignes_courtes(fiches, (h,))}
        r["lignes qui finissent au bord"]["scribe " + h] = bords_reguliers(T, carte, h)
        colonne, g = quantiles([y["largeur"] for y in fiches if y["main"] == h and y["suivie"] and y["largeur"]])[1], gain_du_m(M)
        iin, un = (-g["am contre " + fin]["écart en pixels"] for fin in ("aiin", "ain"))
        r["ce que m fait gagner"]["scribe " + h] = {**g, "largeur de ligne": colonne, "sur 100 lignes, au plus": {
            "si m remplace iin ou in": lignes_raccourcies(M, colonne, lambda t: iin if t[-3:] == ("i", "i", "n") else un if t[-2:] == ("i", "n") else None),
            "si tout mot peut perdre un signe": lignes_raccourcies(M, colonne, lambda t: signe if len(t) >= MOT_COURT else None)}}
    r["contrôles"]["dernier blanc, lignes courtes"] = blancs_des_lignes_courtes(fiches)
    return {**r, "scribes simulés": simuler(fiches, F)}


# ------------------------------------------------------------------ la mesure

def sur_cent(v):
    v = [x for x in v if x is not None]
    return [sum(v), len(v), round(100 * sum(v) / len(v), 1) if v else None]


def tiers(P, marque):
    """Dans chaque page, le tiers des lignes où il restait le moins de place avant le dernier mot, et celui où il en restait le plus."""
    c = ([], [], [])
    for v in P.values():
        for a, b in zip(c, deux_tiers(sorted((x["place"], x["cle"], marque(x)) for x in v if marque(x) is not None))):
            a.extend(m for _, _, m in b)
    return dict(zip(("serré", "milieu", "large"), map(sur_cent, c)))


def bord_de_page(fiches):
    """Autre bord droit, pour comparer. On range les bouts des n autres lignes repères de la page : c'est le numéro int(0,9 n), compté
    depuis 0. Il en faut cinq au moins."""
    pages = defaultdict(list)
    for x in fiches:
        if x["suivie"] and x["bout"] is not None:
            pages[x["page"]].append(x)
    r = []
    for x in fiches:
        b = sorted(z["bout"] for z in pages[x["page"]] if z is not x)
        r.append({**x, "place": b[int(0.9 * len(b))] - x["avant"] if len(b) >= 5 and x["avant"] is not None else None})
    return r


def devant_un_dessin(T, h):
    """Mots suivis d'un dessin. Combien finissent par m ou g, et combien en attendre s'ils faisaient comme le bout des lignes suivies de la
    page ? Presque connu avant l'épreuve (étude 163). -> comme `compter`"""
    dessins, bouts, feuille = defaultdict(list), defaultdict(list), {}
    for L in T:
        if L["main"] == h:
            feuille[L["page"]] = L["feuille"]
            dessins[L["page"]] += [w[-1] in ("m", "g") for w, s in zip(L["mots"], L["seps"]) if s == "|" and w[-1] not in R.DOUTEUX]
            if L["retour"] and L["mots"][-1][-1] not in R.DOUTEUX:
                bouts[L["page"]].append(L["mots"][-1][-1] in ("m", "g"))
    d, n = defaultdict(lambda: [0, 0.0]), 0
    for p, v in dessins.items():
        if v and bouts[p]:
            n += len(v)
            d[feuille[p]][0] += sum(v)
            d[feuille[p]][1] += len(v) * sum(bouts[p]) / len(bouts[p])
    return [x for _, x in sorted(d.items())], n


def empreintes():
    """SHA-256 des trois fichiers lus : la variable DEPOT peut désigner une autre copie du dépôt."""
    r = {}
    for nom in (*R.FICHIERS.values(), CARTE):
        with open(os.path.join(RACINE, nom), "rb") as f:
            r[nom] = hashlib.sha256(f.read()).hexdigest()
    return r


def mesurer():
    T, carte = {n: R.lire(n) for n in TEXTES}, ouvrir_la_carte()
    fiches, F = mesurer_les_places(placer(T["ZL"], carte)), finales(T)
    r = {"fichiers lus": empreintes(), "contrôles": {"scribe " + h: controles(fiches, h) for h in SCRIBES}}
    r["contrôles"]["dernier blanc, lignes courtes"] = blancs_des_lignes_courtes(fiches)
    if not all(r["contrôles"]["scribe " + h]["réussis"] for h in SCRIBES) or not r["contrôles"]["dernier blanc, lignes courtes"]["réussi"]:
        return {**r, "réponse": "abstention : un contrôle échoue"}
    fin = lambda n, quoi=en_mg: lambda y: quoi(F[n].get(y["cle"]))
    pages, bords, fins = ({h: lignes(fiches, h) for h in SCRIBES} for lignes in (mesurees, lignes_du_bord, finies))
    page, accord = bord_de_page(fiches), {h: {k: [y for y in v if y["reste"] is not None] for k, v in P.items()} for h, P in bords.items()}
    r.update(trois_mesures(fiches, {n: fin(n) for n in TEXTES}))
    a = r["autres mesures"] = {
        "loin du bord, autres lignes courtes": {nom: {n: taux({h: compter(bords[h], fin(n), seuil=a, plafond=b) for h in SCRIBES}) for n in TEXTES}
                                               for nom, a, b in (("40 à 150 pixels", 40, AUTRE_MOT), ("60 à 150", 60, AUTRE_MOT), ("50 et plus", RETRAIT, float("inf")))},
        "loin du bord, voisines qui s'accordent à 100 pixels": {n: taux({h: compter(accord[h], fin(n)) for h in SCRIBES}) for n in TEXTES},
        "loin du bord, scribes 2 et 3 seuls": {n: taux({h: compter(bords[h], fin(n)) for h in "23"}) for n in TEXTES},
        "am contre ar et al": {n: score_commun(pages, fin(n, am_ou_arl)) for n in TEXTES},
        "m seul": {n: score_commun(pages, fin(n, en_m)) for n in TEXTES},
        "bord droit pris sur toute la page": {n: score_commun({h: mesurees(page, h) for h in SCRIBES}, fin(n)) for n in TEXTES}}
    for h in SCRIBES:
        P, miens = pages[h], [y for y in fiches if y["main"] == h]
        a["scribe " + h] = {
            "loin du bord, au milieu des paragraphes": {n: taux({h: compter(bords[h], fin(n))}) for n in TEXTES},
            "loin du bord, à la fin des paragraphes": {n: taux({h: compter(bords[h], fin(n), "derniere", plafond=float("inf"))}) for n in TEXTES},
            "fins de paragraphe qui vont jusqu'au bord": {n: sur_cent([fin(n)(y) for v in bords[h].values() for y in v if y["derniere"] and y["retrait"] < RETRAIT]) for n in TEXTES},
            "où finit la ligne, score": {n: score(h, fins[h], fin(n), la_fin) for n in TEXTES},
            "devant un dessin": {n: taux({h: devant_un_dessin(T[n], h)}) for n in TEXTES},
            "m ou g sur 100 lignes, selon la place": {n: tiers(P, fin(n)) for n in TEXTES},
            "am contre ar et al": {n: score(h, P, fin(n, am_ou_arl)) for n in TEXTES},
            "m seul": {n: score(h, P, fin(n, en_m)) for n in TEXTES},
            "bord droit pris sur toute la page": {n: score(h, mesurees(page, h), fin(n)) for n in TEXTES},
            "dernier blanc, m et g moins autres fins": {n: bilan(h, P, lambda y: y["blanc"], fin(n), ecart_page, moyenne) for n in TEXTES},
            "m ou g après un dernier espace sûr, puis douteux": [sur_cent([en_mg(F["ZL"][L["page"], L["num"]]) for L in T["ZL"] if L["main"] == h and L["retour"] and L["seps"][-1:] == [s]]) for s in ".,"],
            "dernier mot absent de la carte, en m ou g, puis autres": [sur_cent([y["bout"] is None for y in miens if y["suivie"] and fin("ZL")(y) is voulu]) for voulu in (True, False)]}
    return r


if __name__ == "__main__":
    faire = {"etalonner": (etalonner, "ETALONNAGE.json"), "mesurer": (mesurer, "RESULTAT.json")}
    if len(sys.argv) < 2 or sys.argv[1] not in faire or sys.argv[2:] not in ([], ["--verifier"]):
        sys.exit(__doc__)
    calcul, fichier = faire[sys.argv[1]]
    chemin, r = os.path.join(ICI, fichier), json.loads(json.dumps(calcul()))
    if "--verifier" in sys.argv:
        with open(chemin, encoding="utf-8") as f:
            ok = json.load(f) == r
        print(fichier, "identique" if ok else "DIFFÉRENT")
        sys.exit(not ok)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(fichier, "écrit")

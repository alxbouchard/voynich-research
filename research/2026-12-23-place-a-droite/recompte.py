#!/usr/bin/env python3
"""Second compte de l'épreuve « m et g viennent-ils faute de place ? », pour contrôler place.py.

Écrit d'après PROTOCOLE.md et METHODS.md seuls, sans ouvrir place.py. Les deux programmes ne partagent que le lecteur de
l'étude 163 (regles.py) et la carte de Ryan Allen. Ici, chaque ligne du manuscrit devient une fiche.

    python3 -B recompte.py     affiche tous les nombres, puis les compare avec RESULTAT.json, s'il existe
"""
import gzip, hashlib, json, os, random, re, sys
from collections import Counter, defaultdict
from contextlib import suppress
from fractions import Fraction
from itertools import groupby
from pathlib import Path

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.environ.get("DEPOT") or os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(RACINE, "research", "2026-12-22-regles-des-scribes"))
import regles  # noqa: E402

CARTE = "research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz"
SCRIBES, TEXTES, TIRAGES, GRAINE = ("1", "2", "3"), ("ZL", "IT"), 20000, 165
COURTE, TROP_COURTE, INFINI = 50, 150, float("inf")     # une ligne courte s'arrête de 50 à 150 pixels avant ses deux voisines
# Les mesures portent les noms qu'elles ont dans RESULTAT.json, le fichier de place.py, dont on n'a vu que les noms.
TAUX, PLACE, FIN, CAUSE = "loin du bord, taux", "au bord, score de la place", "où finit la ligne, score", "la faute de place est"
MOTS, BLANC, COURTES, GENEES = ("dernier mot court", "dernier blanc, bout des lignes suivies moins fin des paragraphes",
                                "dernier blanc, lignes courtes", "gênées, sur 100")
FACONS = {"telles qu'elles finissent": "retrait", "comme si leur dernier blanc avait été normal": "retrait normal"}
QUESTIONS = {"1. loin du bord, m et g se font-ils rares ?": ("non", "oui", "indécis"),
             "2. au bord, moins de place, autant ou plus ?": ("autant", "moins", "plus", "indécis"),
             "3. leurs lignes s'arrêtent-elles plus tôt, pareil ou plus loin ?": ("plus tôt", "pareil", "plus loin", "indécis"),
             CAUSE: ("écartée", "appuyée", "toujours possible")}

# -------------------------------------------------------------------------------------------------------------- lecture
def recoller(x):
    """Mots de la ligne, recollés aux espaces douteux (,), et séparateur qui suit chacun (None au bout)."""
    mots, suit = [()], []
    for mot, sep in zip(x["mots"], x["seps"] + [None]):
        mots[-1] += mot
        if sep != ",":
            suit.append(sep); mots.append(())
    return mots[:-1], suit

def fiche(x, carte):
    """Ce que l'on sait d'une ligne de ZL. Ce que la carte ne dit pas vaut None."""
    lettres = lambda s: [c for c in s if "a" <= c <= "z"]
    mots, suit = recoller(x)
    places = [carte.get("%s.%d.w%d" % (x["page"], x["num"], i)) for i in range(1, len(mots) + 1)]
    places = [p if p and lettres(p["eva"]) == lettres("".join(m)) else None for p, m in zip(places, mots)]
    photo = next((p["image"] for p in reversed(places) if p), None)                    # celle du dernier mot placé
    encre = [p["ink"] if p and p["image"] == photo else None for p in places]
    trois = [e[1] + e[3] for e in encre if e][-3:]
    espace = (x["seps"] or [None])[-1]                           # sans un dernier espace sûr, ni place ni dernier blanc
    blancs = {i: (mots[i][-1], mots[i + 1][0], encre[i + 1][0] - encre[i][2])          # signe avant, signe après, largeur
              for i in range(len(mots) - 1) if suit[i] == "." and encre[i] and encre[i + 1]}
    return {"page": (x["page"], photo), "num": x["num"], "feuille": x["feuille"], "main": x["main"], "mot": mots[-1],
            "retour": x["retour"], "finale": x["fin"] and x["fin_nette"], "espace": espace,
            "droite": encre[-1][2] if encre[-1] else None, "avant": encre[-2][2] if espace == "." and encre[-2] else None,
            "au bout": blancs.get(len(mots) - 2) if espace == "." else None,
            "dedans": [b for i, b in blancs.items() if suit[i + 1] == "."],
            "hauteur": Fraction(sum(trois), 2 * len(trois)) if trois else None}        # exacte, pour garder les égalités

def ordinaire(dedans):
    """Apprend le blanc habituel d'un scribe sur ses blancs intérieurs. Rend une fonction des deux signes qui l'entourent."""
    ecarts, moyenne = defaultdict(list), sum(b[2] for b in dedans) / max(1, len(dedans))
    for avant, apres, largeur in dedans:
        ecarts["avant", avant].append(largeur - moyenne)
        ecarts["après", apres].append(largeur - moyenne)
    propre = {cle: sum(v) / len(v) for cle, v in ecarts.items() if len(v) >= 40}
    return lambda avant, apres: moyenne + propre.get(("avant", avant), 0) + propre.get(("après", apres), 0)

def fiches(ZL, IT, carte):
    """{texte: fiches}. Celles de IT ne diffèrent que par le dernier mot, pris à la ligne de même page et de même numéro."""
    F, reperes = [fiche(x, carte) for x in ZL], defaultdict(list)
    for f in (f for f in F if f["retour"] and f["droite"] is not None):
        reperes[f["page"]].append(f)
    habituel = {s: ordinaire([b for f in F if f["main"] == s for b in f["dedans"]]) for s in {f["main"] for f in F}}
    for f in F:
        autres = [(abs(r["hauteur"] - f["hauteur"]), r["droite"]) for r in reperes[f["page"]] if r is not f]
        deux = [droite for loin, droite in sorted(autres)[:2] if loin <= 300]
        voisines = min(deux) if len(deux) == 2 else None                               # la première des deux à s'arrêter
        bord = sum(deux) / 2 if len(deux) == 2 and abs(deux[0] - deux[1]) <= 100 else None
        rang = sorted(droite for _, droite in autres)
        autre_bord = rang[int(0.9 * len(rang))] if len(rang) >= 5 else None
        for nom, a, b in (("retrait", voisines, "droite"), ("place", bord, "avant"), ("reste", bord, "droite"),
                          ("autre place", autre_bord, "avant")):
            f[nom] = None if a is None or f[b] is None else a - f[b]
        blanc = f["dernier blanc"] = f["au bout"] and f["au bout"][2] - habituel[f["main"]](*f["au bout"][:2])
        f["blanc au bord"] = None if f["place"] is None else blanc
        f["retrait normal"] = None if None in (f["retrait"], blanc) else f["retrait"] + blanc       # si ce blanc avait été normal
    fins = {(x["page"], x["num"]): recoller(x)[0][-1] for x in IT}
    return {"ZL": F, "IT": [dict(f, mot=fins.get((f["page"][0], f["num"]), ())) for f in F]}

def couper(lignes, bas=COURTE, haut=TROP_COURTE, champ="retrait"):
    """Les lignes courtes, puis celles qui vont plus près du bord. On laisse les trop courtes, et celles qu'on ne connaît pas."""
    connues = [f for f in lignes if f[champ] is not None]
    return [f for f in connues if bas <= f[champ] < haut], [f for f in connues if f[champ] < bas]

# Les camps : vrai pour un dernier mot visé, faux pour un mot auquel on le compare, None pour un mot laissé de côté.
def mg(mot): return None if not mot or mot[-1] in regles.DOUTEUX else mot[-1] in ("m", "g")
def m_seul(mot): return None if mot[-1:] == ("g",) else mg(mot)
def am(mot): return {"am": True, "ar": False, "al": False}.get("".join(mot[-2:]))
def court(mot): return len(mot) <= 3
# Les points d'un duel : 100 si la ligne visée a moins de place, ou plus de reste ; 50 en cas d'égalité. Pour un blanc, l'écart.
def moins(a, b): return 100 if a < b else 50 if a == b else 0
def plus(a, b): return moins(b, a)
def ecart(a, b): return a - b
def rond(x): return round(x, 1) + 0.0                                                  # jamais « -0.0 »
def part(camps): return [sum(camps), len(camps), rond(100 * sum(camps) / len(camps)) if camps else None]
def part_mg(lignes): return part([mg(f["mot"]) for f in lignes if mg(f["mot"]) is not None])

# -------------------------------------------------------------------------------------------------------------- mesures
# Chaque mesure se range par feuille pliée : {feuille: [somme, nombre]}. Le résultat est la somme divisée par le nombre. S'il y a
# deux groupes de lignes, c'est l'écart entre leurs moyennes. S'il y en a trois, c'est la place de b quand c vaut 0 et a vaut 100.
def resumer(a, b=None, c=None): return a if b is None else a - b if c is None else 100 * (b - c) / (a - c)
def valeur(tables, ensemble):
    """Le résultat, d'après les feuilles de chaque scribe. Pour plusieurs scribes, on réunit leurs lignes (`ensemble`) ou on
    prend la moyenne de leurs résultats. None s'il n'y a rien à diviser."""
    t = [[sum(z) for z in zip(*feuilles)] for feuilles in tables]
    t = [[sum(z) for z in zip(*t)]] if ensemble else t
    with suppress(ZeroDivisionError):
        return sum(resumer(*(a / n for a, n in zip(x[::2], x[1::2]))) for x in t) / len(t) if all(t) else None

def peser(graine, ensemble, *scribes):
    """Le résultat et sa marge : à chaque tirage, chaque scribe tire au sort autant de feuilles qu'il en a. Avec moins de
    quatre feuilles, un scribe n'a pas de marge, et plusieurs n'ont pas de résultat commun."""
    tables = [[d[feuille] for feuille in sorted(d)] for d in scribes]
    vrai, assez = valeur(tables, ensemble), min(map(len, tables)) >= 4
    if vrai is None or len(tables) > 1 and not assez:
        return {"valeur": None, "marge": None}
    alea = random.Random("%d %s" % (GRAINE, graine))
    tires = (valeur([alea.choices(t, k=len(t)) for t in tables], ensemble) for _ in range(TIRAGES if assez else 0))
    tri = sorted(x for x in tires if x is not None)                                    # un tirage sans résultat ne compte pas
    return {"valeur": rond(vrai), "marge": [rond(tri[int(p * len(tri))]) for p in (0.025, 0.975)] if tri else None}

def affronter(visees, autres, points):
    """{feuille: [somme, nombre]} : les `points` de chaque page qui a des lignes visées et d'autres. Puis le nombre de lignes
    visées de ces pages : « lignes » pour un taux, « comparées » pour un score."""
    pages, d, n = defaultdict(lambda: ([], [])), defaultdict(lambda: [0, 0]), 0
    for camp, lignes in enumerate((visees, autres)):
        for f in lignes:
            pages[f["page"], f["feuille"]][camp].append(f)
    for (_, feuille), (v, a) in pages.items():
        if v and a:
            n += len(v)
            d[feuille] = [i + j for i, j in zip(d[feuille], points(v, a))]
    return d, n

def taux(graine, paires):
    """Le taux d'un ou de plusieurs scribes. Une paire : les lignes visées d'un scribe, puis celles auxquelles on les compare."""
    en_mg, lisibles = lambda x: sum(mg(f["mot"]) for f in x), lambda x: [f for f in x if mg(f["mot"]) is not None]
    tables, n = zip(*(affronter(*map(lisibles, p), lambda v, a: (100 * en_mg(v), len(v) * en_mg(a) / len(a))) for p in paires))
    trouvees, attendues = (sum(x[i] for d in tables for x in d.values()) for i in (0, 1))
    return {"lignes": sum(n), "en m ou g": trouvees // 100, "attendues": rond(attendues),
            "feuilles": [len(d) for d in tables], **peser(graine, True, *tables)}

def scores(graine, lignes, champ, camp, points):
    """Le score de chaque scribe, puis leur moyenne. Chaque ligne visée affronte toutes les autres de sa page."""
    r, tables = {}, []
    duels = lambda v, a: (sum(sum(points(x[champ], y[champ]) for y in a) / len(a) for x in v), len(v))
    for s in SCRIBES:
        connues = [f for f in lignes if f["main"] == s and f[champ] is not None]
        visees, autres = ([f for f in connues if camp(f["mot"]) is c] for c in (True, False))
        d, n = affronter(visees, autres, duels)
        r[s] = {"lignes": len(visees) + len(autres), "comparées": n, "feuilles": len(d), **peser(graine + s, False, d)}
        if r[s]["marge"]:                                                              # donc quatre feuilles au moins
            sans = [valeur([[x for autre, x in d.items() if autre != feuille]], False) for feuille in d]
            r[s]["sans une feuille, de"] = [rond(min(sans)), rond(max(sans))]
        tables.append(d)
    return {**r, "commun": peser(graine, False, *tables)}

def blancs(graine, *groupes):
    """Le dernier blanc moyen de chaque groupe de lignes, puis leur écart, au sens de `resumer`. Les groupes d'une même feuille
    sont tirés ensemble. Une feuille écrite par deux scribes compte pour deux."""
    d = defaultdict(lambda: [0, 0] * len(groupes))
    for k, f in ((2 * k, f) for k, lignes in enumerate(groupes) for f in lignes if f["dernier blanc"] is not None):
        x = d[f["main"], f["feuille"]]
        x[k] += f["dernier blanc"]; x[k + 1] += 1
    t, p = [sum(z) for z in zip(*d.values())], peser(graine, False, d)
    return {"valeurs": [rond(a / n) for a, n in zip(t[::2], t[1::2])], "nombres": t[1::2], "écart": p["valeur"],
            "marge": p["marge"]}

def controler(F):
    """Les trois contrôles. Aucun ne regarde m ni g : ZL suffit."""
    retours = [f for f in F if f["retour"] and f["main"] in SCRIBES]
    libres = [f for f in F if f["finale"] and f["main"] in SCRIBES and (f["reste"] or 0) >= 200]     # la place y abonde
    courts, siennes = scores(MOTS, retours, "place", court, moins), lambda s, x: [f for f in x if f["main"] == s]
    r = {"scribe " + s: {MOTS: courts[s], BLANC: blancs(BLANC + s, siennes(s, retours), siennes(s, libres))} for s in SCRIBES}
    r[COURTES] = {}
    for facon, champ in FACONS.items():
        courtes, autres = couper(retours, champ=champ)             # gênées : 100 comme les autres, 0 comme les fins de paragraphe
        trois = blancs(GENEES + facon, autres, courtes, libres)
        r[COURTES]["fins de paragraphe"] = trois["valeurs"][2]
        r[COURTES][facon] = {**blancs(facon, autres, courtes), GENEES: {"valeur": round(trois["écart"]), "marge": trois["marge"]}}
    return r

def tiers(lignes):
    """La part de m ou g dans le tiers de chaque page qui a le moins de place, puis au milieu, puis dans l'autre tiers."""
    t, lisibles = ([], [], []), [f for f in lignes if f["place"] is not None and mg(f["mot"]) is not None]
    for page in {f["page"] for f in lisibles}:
        rang = [x for *_, x in sorted((f["place"], f["num"], mg(f["mot"])) for f in lisibles if f["page"] == page)]
        a, b = (len(rang) + 1) // 3, len(rang) - (len(rang) + 1) // 3
        t[0].extend(rang[:a]); t[1].extend(rang[a:b]); t[2].extend(rang[b:])
    return dict(zip(("serré", "milieu", "large"), map(part, t)))

def colonne(retours, finales):
    """La colonne d'un scribe dans le tableau de METHODS.md. `retours` : ses lignes de retour dans ZL, puis dans IT."""
    page, connus = lambda f: f["page"][0], lambda champ, lignes: [f for f in lignes if f[champ] is not None]
    tous = [(Counter(map(page, x)), Counter(page(f) for f in x if mg(f["mot"]))) for x in retours]         # même les illisibles
    c = {"lignes de retour": len(retours[0]), "1. retrait connu": len(connus("retrait", retours[0])), "1. fins de paragraphe, "
         "retrait connu, puis de 50 pixels ou plus": [len(connus("retrait", finales)), len(couper(finales, haut=INFINI)[0])]}
    for nom, champ, lignes in (("1. courtes", "retrait", couper(retours[0])[0]), ("2. place connue", "place", retours[0]),
                               ("3. reste connu", "reste", retours[0])):
        v = sorted(connus(champ, lignes), key=lambda f: f[champ])
        c[nom + ", pages, feuilles"] = [len(v), len({f["page"] for f in v}), len({f["feuille"] for f in v})]
        c[nom + " : m ou g attendus, ZL et IT"] = [rond(sum(en_mg[page(f)] / n[page(f)] for f in v)) for n, en_mg in tous]
        c[nom + " : rangs 10, 50 et 90 sur 100"] = [round(v[int(p * len(v))][champ]) for p in (0.1, 0.5, 0.9)]
    return c

def compter(ZL, IT, carte):
    """{"tableau": une colonne par scribe, "mesures": sous les noms de RESULTAT.json}. Les réponses viendront de `juger`."""
    F = fiches(ZL, IT, carte)
    trier = lambda X, sorte: {(t, s): [f for f in X[t] if f["main"] == s and f[sorte]] for t in TEXTES for s in SCRIBES}
    retours, finales, brutes = trier(F, "retour"), trier(F, "finale"), trier({"ZL": ZL, "IT": IT}, "mots")     # toutes ont des mots
    S = {nom: {t: scores(nom + t, [f for f in F[t] if f["retour"]], *x) for t in TEXTES} for nom, *x in (
        (PLACE, "place", mg, moins), (FIN, "reste", mg, plus), ("am contre ar et al", "place", am, moins),
        ("m seul", "place", m_seul, moins), ("bord droit pris sur toute la page", "autre place", mg, moins),
        ("dernier blanc, m et g moins autres fins", "blanc au bord", mg, ecart))}
    score = lambda nom, qui: {t: S[nom][t][qui] for t in TEXTES}
    des_taux = lambda graine, paire, qui=SCRIBES: {t: taux(graine + t, [paire(t, s) for s in qui]) for t in TEXTES}
    # Les paires de lignes d'un taux. Devant un dessin, chaque texte a ses propres dessins et ses propres fins de ligne.
    loin = lambda t, s, *bornes: couper(retours[t, s], *bornes)
    accord = lambda t, s: couper([f for f in retours[t, s] if f["reste"] is not None])            # reste connu : voisines d'accord
    fin = lambda t, s: (couper(finales[t, s], haut=INFINI)[0], loin(t, s)[1])
    dessin = lambda t, s: ([dict(x, mot=mot) for x in brutes[t, s] for mot, sep in zip(x["mots"], x["seps"]) if sep == "|"],
                           [dict(x, mot=x["mots"][-1]) for x in brutes[t, s] if x["retour"]])
    autres = {"loin du bord, autres lignes courtes": {
                  nom: des_taux(nom, lambda t, s: loin(t, s, *bornes))
                  for nom, *bornes in (("40 à 150 pixels", 40), ("60 à 150", 60), ("50 et plus", COURTE, INFINI))},
              "loin du bord, voisines qui s'accordent à 100 pixels": des_taux("accord", accord),
              "loin du bord, scribes 2 et 3 seuls": des_taux("2 et 3", loin, "23"),
              **{nom: score(nom, "commun") for nom in list(S)[2:5]}}
    for s in SCRIBES:
        autres["scribe " + s] = {
            "loin du bord, au milieu des paragraphes": des_taux("loin" + s, loin, s),
            "loin du bord, à la fin des paragraphes": des_taux("fin" + s, fin, s),
            "fins de paragraphe qui vont jusqu'au bord": {t: part_mg(couper(finales[t, s])[1]) for t in TEXTES},
            "devant un dessin": des_taux("dessin" + s, dessin, s),
            "m ou g sur 100 lignes, selon la place": {t: tiers(retours[t, s]) for t in TEXTES},
            **{nom: score(nom, s) for nom in list(S)[1:]}, "m ou g après un dernier espace sûr, puis douteux": [
                part_mg([f for f in retours["ZL", s] if f["espace"] == espace]) for espace in ".,"],
            "dernier mot absent de la carte, en m ou g, puis autres": [
                part([f["droite"] is None for f in retours["ZL", s] if f["hauteur"] is not None and mg(f["mot"]) is camp])
                for camp in (True, False)]}
    return {"tableau": {s: colonne([retours[t, s] for t in TEXTES], finales["ZL", s]) for s in SCRIBES}, "mesures": {
        "contrôles": controler(F["ZL"]), TAUX: des_taux(TAUX, loin), PLACE: score(PLACE, "commun"), FIN: score(FIN, "commun"),
        PLACE + ", chaque scribe": {"scribe " + s: score(PLACE, s) for s in SCRIBES}, "autres mesures": autres}}

# ---------------------------------------------------------------------------------------------- décision et comparaison
def plat(x, chemin=()):
    """{chemin: valeur}, pour tout ce que contiennent des dictionnaires emboîtés. Une liste, comme une marge, reste entière."""
    return {c: v for k, y in x.items() for c, v in plat(y, (*chemin, k)).items()} if isinstance(x, dict) else {chemin: x}

def juger(p):
    """{chemin: verdict} : contrôles réussis, réponses et conclusion, d'après les seules marges de `p`, les nôtres ou celles de
    place.py, mises à plat. Une condition doit tenir partout, dans ZL et dans IT. Sans marge, elle ne tient jamais."""
    marges = lambda *chemin: [p.get((*chemin, t, "marge")) for t in TEXTES]
    tient = lambda m, condition: all(x and condition(*x) for x in m)
    penche = lambda m, bas, haut: ("moins" if tient(m, lambda b, h: b > 50 and h >= haut) else
                                   "plus" if tient(m, lambda b, h: h < 50 and b <= bas) else None)
    controle = lambda qui, noms, condition: tient([p.get(("contrôles", qui, nom, "marge")) for nom in noms], condition)
    r = {("contrôles", s, "réussis"): controle(s, [MOTS], lambda b, h: b > 64) and controle(s, [BLANC], lambda b, h: h < 0)
         for s in ("scribe " + s for s in SCRIBES)}
    r["contrôles", COURTES, "réussi"] = controle(COURTES, FACONS, lambda b, h: h < 0)
    chacun = [penche(marges(PLACE + ", chaque scribe", "scribe " + s), 36, 64) or "rien" for s in SCRIBES]
    taux, bord, fin = marges(TAUX), marges(PLACE), marges(FIN)
    reponses = ["pas de réponse"] * 4                              # un contrôle a échoué, ou un scribe a moins de quatre feuilles
    if all(r.values()) and all(taux + bord + fin):
        un = "non" if tient(taux, lambda b, h: b > 50) else "oui" if tient(taux, lambda b, h: b <= 50 and h < 100) else "indécis"
        autant = tient(bord, lambda b, h: b > 42 and h < 58) and chacun == ["rien"] * 3
        deux = "autant" if autant else penche(bord, 42, 58) or "indécis"
        dits = {"plus tôt" if b > 50 else "plus loin" if h < 50 else "pareil" for b, h in fin}
        trois = dits.pop() if len(dits) == 1 else "indécis" if "plus tôt" in dits else "pareil"
        ecartee = un == "non" and deux == "autant" and trois in ("pareil", "plus loin")
        appuyee = deux == "moins" and trois == "plus tôt"
        reponses = [un, deux, trois, "écartée" if ecartee else "appuyée" if appuyee else "toujours possible"]
    r.update(((q,) if q == CAUSE else ("réponses", q), x) for q, x in zip(QUESTIONS, reponses))
    return {**r, **{("réponses", "au bord, chaque scribe", s): x for s, x in zip(SCRIBES, chacun)}}

def comprendre(question, texte):
    """Le verdict que dit une réponse publiée, reconnu à son dernier mot. None si elle n'en dit aucun, ou plusieurs."""
    choix = (*QUESTIONS[question], "pas de réponse") if question in QUESTIONS else ("moins", "plus")
    vus = [v for v in choix if re.search(r"\b%s\b" % v.split()[-1], str(texte), re.I)]
    return texte if isinstance(texte, bool) else vus[0] if len(vus) == 1 else "rien" if not vus and question in SCRIBES else None

def comparer(publie, comptes, dire=print):
    """Compare RESULTAT.json (`publie`) avec nos comptes. Rend (nombre de valeurs comparées, désaccords). Un désaccord : (chemin,
    valeur de place.py, la nôtre). `dire` annonce le reste : clés non comparées, bornes au ras d'une limite."""
    lui, nous, n, autrement = plat(publie), plat(comptes["mesures"]), 0, []
    leurs, notres = juger(lui), juger(nous)                        # d'après les marges de place.py, puis d'après les nôtres
    faux = [(c, "absente", x) for c, x in {**nous, **notres}.items() if c not in lui]
    en_liste = lambda x: [z for y in x for z in en_liste(y)] if isinstance(x, list) else [x]
    for c, x in lui.items():
        *mesure, quoi = c
        if c in nous:                                              # chacun tire ses propres feuilles : les marges diffèrent un peu
            genees, lignes = GENEES in c, (*mesure, "attendues") in nous and nous[(*mesure, "lignes")]       # pour un taux seulement
            petit = lignes and (len(nous[(*mesure, "feuilles")]) == 1 or lignes < nous[TAUX, mesure[-1], "lignes"])
            borne = lambda y: max(5 if genees else 3, abs(y) / 10) if genees or petit else 3 if lignes else 0.5
            permis = lambda y: borne(y) if quoi == "marge" else 1 if genees else 0 if type(y) is int else 0.1
            egal = lambda x, y: x == y if None in (x, y) or str in (type(x), type(y)) else abs(x - y) <= permis(y) + 1e-9
            a, b = en_liste(x), en_liste(nous[c])
            n += len(b)
            faux += [] if len(a) == len(b) and all(map(egal, a, b)) else [(c, x, nous[c])]
        elif c in notres and comprendre(quoi, x) is not None:
            n += 1
            if comprendre(quoi, x) != leurs[c]:
                faux.append((c, x, "%s, d'après les marges de place.py" % leurs[c]))
            elif leurs[c] != notres[c]:
                autrement.append((c, x, notres[c]))
        else:
            dire("non comparée : %s = %s" % (" / ".join(c), x))
    for c, x, y in autrement:
        if all(z[0][0] == "autres mesures" for z in faux):         # les nombres qui décident s'accordent : seul le tirage diffère
            dire("au ras d'une limite : %s = %s pour place.py, mais %s d'après nos marges" % (" / ".join(c), x, y))
        else:
            faux.append((c, x, y))
    return n, faux

if __name__ == "__main__":
    with gzip.open(os.path.join(RACINE, CARTE)) as f:
        comptes = compter(regles.lire("ZL"), regles.lire("IT"), json.load(f)[1])
    comptes["mesures"]["fichiers lus"] = {nom: hashlib.sha256(Path(RACINE, nom).read_bytes()).hexdigest()
                                          for nom in (*regles.FICHIERS.values(), CARTE)}
    print("TABLEAU DE METHODS.md, scribes 1, 2 et 3")
    for nom in comptes["tableau"]["1"]:
        print("  %-60s" % nom, " | ".join("%-14s" % str(comptes["tableau"][s][nom]).strip("[]") for s in SCRIBES))
    nous = plat(comptes["mesures"])
    for titre, x in (("MESURES", nous), ("CONTRÔLES, RÉPONSES ET CONCLUSION", juger(nous))):
        print(titre)
        for mesure, y in groupby(x.items(), lambda z: z[0][:-1]):
            print("  %s :" % " / ".join(mesure), " ; ".join("%s %s" % (c[-1], v) for c, v in y))
    resultat, notes = Path(ICI, "RESULTAT.json"), []
    n, faux = comparer(json.loads(resultat.read_bytes()), comptes, notes.append) if resultat.exists() else (0, [])
    notes += ["DÉSACCORD : %s = %s pour place.py, %s ici" % (" / ".join(c), x, y) for c, x, y in faux]
    print("COMPARAISON AVEC RESULTAT.json", *notes, sep="\n  ")
    bilan = "%d valeurs comparées, clés non comparées : %d" % (n, sum(x.startswith("non comparée") for x in notes))
    print("DÉSACCORDS : %d, %s" % (len(faux), bilan) if faux else "ACCORD, " + bilan if n else "Ce fichier manque.")
    sys.exit(not n or bool(faux))                                  # jamais d'accord sans valeur comparée

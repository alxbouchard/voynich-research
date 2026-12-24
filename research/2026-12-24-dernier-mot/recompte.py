#!/usr/bin/env python3
"""Second programme : refait tous les chiffres d'après METHODS.md seul, puis les compare avec ceux de RESULTAT.json.

    python3 -B recompte.py                    compare ; le code de sortie est 1 au moindre désaccord, 0 sinon
    python3 -B recompte.py --ecrire FICHIER   écrit ses propres résultats au lieu de comparer

Le calcul prend une minute environ.

DEPOT  : racine du dépôt (par défaut, deux dossiers au-dessus de celui de ce fichier).
SORTIE : dossier de RESULTAT.json (par défaut, celui de ce fichier).
"""
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict, namedtuple
from operator import add, mul
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
DONNEES = Path(os.environ.get('DEPOT') or ICI.parent.parent) / 'voynich_20261028' / 'data'
SCRIBES = ('1', '2', '3')
MAINS = {**{'scribe ' + s: (s,) for s in SCRIBES}, 'les trois ensemble': SCRIBES}
INDICES = ("mot d'avant", 'page')
MG, AUTRES = 'mots en m ou g', 'autres derniers mots'
GROUPES = {MG: '[mg]$', AUTRES: '[^mg]$'}
GENRES = {'am': 'ai*m$', 'autres mots en m': '^(?!.*ai*m$).*m$', 'g': 'g$'}
PARTS = {'r, l ou n': (0,), 'y': (1,), 'mot entier': (2, 3), 'autre': (4, 5)}     # rangs des six listes de la question 2
FINS = {'ain, an': 'ai*n$', 'ar': 'ai*r$', 'al': 'ai*l$', 'or, ol, on': 'oi*[rln]$', 'y': 'y$', 'am': 'ai*m$', 'autres m, g': '[mg]$', 'autres': ''}
# Ici, un signe tient toujours en un caractère : ceux qui s'écrivent avec deux ou trois lettres deviennent une majuscule.
COURT = {'cth': 'T', 'ckh': 'K', 'cph': 'P', 'cfh': 'F', 'ch': 'C', 'sh': 'S'}
Mot = namedtuple('Mot', 'signes avant cote apres suivie fin ligne page feuille')


# ------------------------------------------------------------------ Lecture
def decouper(texte):
    """Les mots d'une ligne, et le séparateur le plus fort devant chacun."""
    for motif, devient in (('<[-~]>', '|'), ('<[^>]*>', ''), (r'\[([^:\]]*):[^\]]*\]', r'\1'), ('@[0-9]+;', '*'), (r"[{}'\s]", '')):
        texte = re.sub(motif, devient, texte)
    texte = ''.join(COURT.get(s, s) for s in re.findall('c[tkpf]?h|sh|[a-z*?.,|]', texte))       # le reste n'est pas un signe
    morceaux = re.findall('([.,|]*)([^.,|]+)', texte)
    return [mot for _, mot in morceaux], [max(devant or '.', key='.,|'.index) for devant, _ in morceaux]


def lire(nom):
    """Les lignes ordinaires d'une transcription. suivie : la ligne de texte d'après continue le même paragraphe."""
    lignes = []
    for brut in (DONNEES / nom).read_text(encoding='utf-8').split('\n'):
        if entete := re.match(r'<(\w+)>(.*)', brut):
            valeurs = dict(re.findall(r'\$(\w)=([^\s>]+)', entete[2]))
            feuille, scribe = valeurs.get('Q', '') + valeurs.get('B', entete[1]), valeurs.get('H')
        elif champs := re.match(r'<(?P<page>\w+)\.(?P<numero>[0-9]+),(?P<marque>.)(?P<genre>..)>(?P<texte>.*)', brut):
            ligne = SimpleNamespace(**champs.groupdict(), feuille=feuille, suivie=False)
            ligne.scribe = scribe = (re.findall('<@H=([^>]*)>', ligne.texte) or [scribe])[-1]
            ligne.mots, ligne.separateurs = decouper(ligne.texte)
            lignes.append(ligne)
    for ligne, suite in zip(lignes, lignes[1:]):
        ligne.suivie = ('<$>' not in ligne.texte and suite.page == ligne.page and suite.genre == 'P0' and suite.scribe == ligne.scribe
                        and int(suite.numero) == int(ligne.numero) + 1 and suite.marque in '+*' and '<%>' not in suite.texte and suite.mots != [])
    return [ligne for ligne in lignes if ligne.genre == 'P0' and ligne.scribe in SCRIBES and len(ligne.mots) >= 3
            and '<%>' not in ligne.texte and ligne.marque != '=']


def mots_utilisables(lignes):
    """Les mots utilisables, sauf le premier de chaque ligne. avant : le dernier signe du mot d'avant ;
    cote : les séparateurs devant et derrière ; apres : combien de mots le suivent dans sa ligne."""
    return [Mot(mot, ligne.mots[k - 1][-1], ''.join(ligne.separateurs[k:k + 2]), len(ligne.mots) - 1 - k,
                ligne.suivie, '<$>' in ligne.texte, i, ligne.page, ligne.feuille)
            for i, ligne in enumerate(lignes) for k, mot in enumerate(ligne.mots) if k > 0 and len(mot) >= 2 and not set(mot) & set('*?')]


def trier(mots):
    """Les mots de l'intérieur, puis les derniers mots."""
    mots = [m for m in mots if '|' not in m.cote]
    return [m for m in mots if m.apres > 0], [m for m in mots if m.apres == 0 and m.suivie and m.avant not in '*?']


# ------------------------------------------------------------------ Question 1 : le mot est-il à sa place ?
def habitudes(dedans):
    """La fonction qui calcule les « a » à la place du mot m, un par premier signe demandé, d'après les mots de l'intérieur."""
    c = defaultdict(Counter)                                      # combien de mots par premier signe ; None : en tout
    for m in dedans:
        for cle in ('tout', ('feuille', m.feuille), ('page', m.page), ('ligne', m.ligne), ('après', m.avant), ('après', m.avant, m.feuille)):
            c[cle][m.signes[0]] += 1
            c[cle][None] += 1
    k = len(c['tout']) - 1

    def calculer_a(indice, m, signes):
        tout, feuille, page, ligne = c['tout'], c['feuille', m.feuille], c['page', m.page], c['ligne', m.ligne]
        apres, apres_ici = c['après', m.avant], c['après', m.avant, m.feuille]
        a = []
        for b in signes:
            q = (tout[b] - feuille[b] + 0.5) / (tout[None] - feuille[None] + 0.5 * k)
            if indice == "mot d'avant":
                a.append(((apres[b] - apres_ici[b]) / q + 20) / (apres[None] - apres_ici[None] + 20))
            else:
                s = ((feuille[b] - ligne[b]) / q + 100) / (feuille[None] - ligne[None] + 100)
                a.append(((page[b] - ligne[b]) / q + 50 * s) / (page[None] - ligne[None] + 50))
        return a
    return calculer_a


def tirages(groupe, indice, calculer_a):
    """Chaque place d'un groupe tire un premier signe b parmi ceux du groupe. Pour chaque place et chaque b : (la feuille, b, la note
    de b, combien de places, de mots vus en b, de mots prévus en b). Les places que l'indice ne distingue pas n'en font qu'une."""
    def place(m):
        return m.feuille, m.avant if indice == "mot d'avant" else m.ligne
    signes, places = Counter(m.signes[0] for m in groupe), Counter(map(place, groupe))
    vus = Counter((place(m), m.signes[0]) for m in groupe)
    a = [calculer_a(indice, m, signes) for m in {place(m): m for m in groupe}.values()]
    v, bouge = [n / len(groupe) for n in signes.values()], True   # les poids : b doit être prévu autant de fois qu'il est vu
    while bouge:
        inverses = [n / sum(map(mul, v, ligne)) for n, ligne in zip(places.values(), a)]
        neufs = [n / sum(map(mul, colonne, inverses)) for n, colonne in zip(signes.values(), zip(*a))]
        v, bouge = neufs, any(abs(x - y) > 1e-10 * y for x, y in zip(neufs, v))
    for (j, n), ligne in zip(places.items(), a):
        total = sum(map(mul, v, ligne))
        for b, poids, x in zip(signes, v, ligne):
            yield j[0], b, x / (x + 1) - 0.5, n, vus[j, b], n * (poids * x / total)


def lien(groupe, indice, calculer_a):
    """{feuille ôtée, ou None: (lien vu, lien prévu)} pour un groupe de mots. Un mot vu en b compte pour la note de b à sa place,
    moins la note moyenne de b sur les places du groupe. Un mot prévu en b compte de même."""
    sommes = defaultdict(lambda: [0] * 5)                         # par feuille et par premier signe
    for f, b, note, n, vus, prevus in tirages(groupe, indice, calculer_a):
        sommes[f, b] = list(map(add, sommes[f, b], (n * note, vus, vus * note, prevus, prevus * note)))
    feuilles, signes, resultat = {f for f, _ in sommes}, {b for _, b in sommes}, {}
    for otee in [None, *feuilles] if len(feuilles) > 1 else [None]:
        reste = [list(map(sum, zip(*(sommes[f, b] for f in feuilles if f != otee)))) for b in signes]
        n = sum(vus for _, vus, *_ in reste)                      # combien de places il reste ; toutes / n : la note moyenne de b
        resultat[otee] = (sum(notes - vus * toutes / n for toutes, vus, notes, _, _ in reste),
                          sum(notes - prevus * toutes / n for toutes, _, _, prevus, notes in reste))
    return resultat


def rapport(vu, prevu):
    """vu / prévu, ou l'infini si le prévu ne dépasse pas 1e-9."""
    return vu / prevu if 1e-9 < prevu < math.inf else math.inf


def part(scribes):
    """La part du lien, en %. scribes : pour chacun, (vu, prévu × R)."""
    return 100 * rapport(sum(vu for vu, _ in scribes), sum(prevu for _, prevu in scribes))


def liens(mots, groupes):
    """{indice: {groupe de derniers mots: {feuille ôtée, ou None: (vu, prévu × R)}}}"""
    dedans, bouts = trier(mots)
    lisibles, calculer_a, resultat = [m for m in dedans if m.avant not in '*?'], habitudes(dedans), {}
    for indice in INDICES:
        r = {f: rapport(*deux) for f, deux in lien(lisibles, indice, calculer_a).items()}
        resultat[indice] = {}
        for nom, motif in groupes.items():
            du_groupe = lien([m for m in bouts if re.search(motif, m.signes)], indice, calculer_a)
            resultat[indice][nom] = {f: (vu, prevu * r.get(f, r[None])) for f, (vu, prevu) in du_groupe.items()}
    return resultat


# ------------------------------------------------------------------ Question 2 : qu'y a-t-il devant « am » ?
def apprendre(liste):
    """La fonction P(x, f) d'une liste de débuts [(feuille, début)] : la probabilité de x d'après les autres feuilles que f."""
    fois, paires = Counter(), Counter()                           # par feuille, et en tout (None)
    for (feuille, debut), n in Counter(liste).items():
        for f in (feuille, None):
            fois[f] += n
            fois[f, debut] += n
            for u, v in zip('<' + debut, debut + '>'):
                paires[f, u] += n
                paires[f, u, v] += n
    k = len({cle[2] for cle in paires if len(cle) == 3}) + 1

    def proba(x, f):
        q = 1.0
        for u, v in zip('<' + x, x + '>'):
            q *= (paires[None, u, v] - paires[f, u, v] + 0.1) / (paires[None, u] - paires[f, u] + 0.1 * k)
        return (fois[None, x] - fois[f, x] + 200 * q) / (fois[None] - fois[f] + 200)
    return proba


def resoudre(a):
    """Solution d'équations linéaires, par élimination ; la dernière colonne de a est le second membre."""
    for i in range(len(a)):
        a[i] = [v / a[i][i] for v in a[i]]
        a = [ligne if j == i else [v - ligne[i] * u for v, u in zip(ligne, a[i])] for j, ligne in enumerate(a)]
    return [ligne[-1] for ligne in a]


def melange(p, w=(1 / 6,) * 6):
    """Les six parts w les plus vraisemblables. p : les six probabilités de chaque début ; w : d'où partir.
    C'est le sommet de « somme des log(p w) − n × somme des w », pour w ≥ 0 : la somme des w y vaut 1.
    Méthode de Newton sur les parts libres. Une part qui touche zéro est mise de côté ; elle revient si, une fois les
    autres au sommet, la pente y est positive. La plus grande pente borne ce qui manque encore au logarithme."""
    n, w, libres = len(p), list(w), [k for k in range(6) if w[k] > 0]
    for _ in range(500):
        r = list(zip(*([v / t for v in ligne] for ligne, t in ((ligne, sum(map(mul, ligne, w))) for ligne in p))))
        pente = [sum(colonne) - n for colonne in r]
        if max(abs(pente[k]) for k in libres) < 1e-11:
            haute = max(range(6), key=pente.__getitem__)
            if pente[haute] < 1e-10:
                return w
            libres.append(haute)
        # Un rien de plus sur la diagonale : il y a une solution même si deux listes se confondent.
        sens = resoudre([[*(sum(map(mul, r[i], r[j])) * (1 + 1e-9 * (i == j)) for j in libres), pente[i]] for i in libres])
        ecart = math.sqrt(abs(sum(d * pente[k] for d, k in zip(sens, libres))))
        pas = 1.0 if ecart < 0.25 else 1 / (1 + ecart)            # ce pas raccourci monte toujours
        bord, touche = min([(-w[k] / d, k) for d, k in zip(sens, libres) if d < 0], default=(math.inf, None))
        for d, k in zip(sens, libres):
            w[k] += min(pas, bord) * d
        if bord <= pas:
            w[touche] = 0.0
            libres.remove(touche)
    assert max(pente) < 1e-6, 'le mélange le plus vraisemblable est introuvable'
    return w


def devant_am(mots):
    """Les quatre parts, avec leur marge."""
    dedans, bouts = trier(mots)
    dedans = [(m.feuille, m.signes) for m in dedans if m.signes[-1] not in 'mg']
    rln = apprendre((f, re.sub('ai*[rln]$', '', mot)) for f, mot in dedans if re.search('ai*[rln]$', mot))
    y = apprendre((f, mot[:-1]) for f, mot in dedans if mot[-1] == 'y')
    entier = apprendre(dedans)
    sans_fin = apprendre((f, re.sub('([ao]i*[rln]|d?y|[osd])$', '', mot).rstrip('e')) for f, mot in dedans)
    coupe = apprendre((f, mot[:k]) for f, mot in dedans for k in range(1, len(mot)))
    p = defaultdict(list)                                         # par feuille, les six probabilités de chaque début
    for f, x in [(m.feuille, re.sub('ai*m$', '', m.signes)) for m in bouts if re.search('ai*m$', m.signes)]:
        entier_d = entier(x[:-1], f) if x[-1:] == 'd' and len(x) > 2 else 1e-12
        p[f].append((rln(x, f), y(x, f), entier(x, f), entier_d, sans_fin(x, f), coupe(x, f)))
    w = {None: [math.inf] * 6}                                    # avec moins de deux feuilles, rien n'est calculé
    if len(p) > 1:
        w[None] = melange(sum(p.values(), []))
        w.update({f: melange(sum((p[g] for g in p if g != f), []), w[None]) for f in p})
    return {nom: marge(lambda parts: 100 * sum(parts[0][k] for k in rangs), [w]) for nom, rangs in PARTS.items()}


# ------------------------------------------------------------------ Marges et réponses
def marge(calcul, scribes):
    """(valeur, bas, haut). scribes : pour chacun, {feuille ôtée, ou None: ce dont le calcul a besoin}."""
    tout = [s[None] for s in scribes]
    valeur, variance, n = calcul(tout), 0.0, 0
    for i, s in enumerate(scribes):
        r = [calcul(tout[:i] + [s[f]] + tout[i + 1:]) for f in s if f is not None]
        if len(r) < 2 or not all(map(math.isfinite, [valeur] + r)):
            return valeur, -math.inf, math.inf
        moyenne = sum(r) / len(r)
        variance += (len(r) - 1) / len(r) * sum((v - moyenne) ** 2 for v in r)
        n += len(r) - 1
    z = 1.959964
    t = z + (z**3 + z) / (4 * n) + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * n**2) + (3 * z**7 + 19 * z**5 + 17 * z**3 - 15 * z) / (384 * n**3)
    return valeur, valeur - t * math.sqrt(variance), valeur + t * math.sqrt(variance)


def bornes(q, lectures):
    """Le plus bas des bas et le plus haut des hauts."""
    return min(marges[q][1] for marges in lectures), max(marges[q][2] for marges in lectures)


def juger(q, *lectures):
    """La réponse pour q (les mots en m ou g, ou une des quatre parts de la question 2), d'après les marges de ces lectures."""
    bas, haut = bornes(q, lectures)
    if q == MG:
        les_autres_y_sont = all(50 < marges[AUTRES][0] < math.inf for marges in lectures)
        return 'à sa place' if bas > 50 else 'pas à sa place' if haut < 50 and les_autres_y_sont else 'indécis'
    return 'surtout' if bas > 50 else 'oui' if bas > 100 / 3 else 'non' if haut < 100 / 3 else 'indécis'


def contraires(*reponses):
    return set(reponses) in ({'à sa place', 'pas à sa place'}, {'non', 'oui'}, {'non', 'surtout'})


def bilan(mesures, question, scribes):
    """La réponse, les marges des trois lectures, et les feuilles qui changent la réponse quand on les ôte pour de bon."""
    def refaire(sans):
        marges, reponses = {}, {}
        for t in ('ZL', 'IT', 'espaces sûrs'):
            m = [mesures.get((s, t, sans), mesures[s, t, None])[question] for s in scribes]
            marges[t] = m[0] if question == 'am' else {nom: marge(part, [un[nom] for un in m]) for nom in GROUPES}
        for q in PARTS if question == 'am' else [MG]:
            reponse, controle = juger(q, marges['ZL'], marges['IT']), juger(q, marges['espaces sûrs'])
            reponses[q] = 'indécis' if contraires(reponse, controle) else reponse
        return marges, reponses

    def montrer(reponses):
        return reponses if question == 'am' else reponses[MG]
    marges, reponses = refaire(None)
    autrement = {}
    for f in sorted({f for s, _, f in mesures if s in scribes and f}):
        if change := {q: r for q, r in refaire(f)[1].items() if r != reponses[q]}:
            autrement[f] = montrer(change)
    return {'réponse': montrer(reponses), **marges, 'la réponse change si on ôte la feuille': autrement}


def deux_indices(avant, page):
    """Le nom que prennent ensemble les réponses des deux indices. Si les quatre marges des autres derniers mots sont elles aussi
    tout entières au-dessus de 100, c'est toute la fin de la ligne qui est mieux à sa place : le mot n'est pas dit « choisi »."""
    (bas_avant, haut_avant), (bas_page, _) = [bornes(MG, [un['ZL'], un['IT']]) for un in (avant, page)]
    bas_autres, _ = bornes(AUTRES, [un[t] for un in (avant, page) for t in ('ZL', 'IT')])
    return {('à sa place', 'à sa place'): 'mot choisi pour sa place' if min(bas_avant, bas_page) > 100 >= bas_autres else 'mot à sa place',
            ('à sa place', 'pas à sa place'): 'mot accordé à son voisin',
            ('pas à sa place', 'à sa place'): 'mot de la page',
            ('pas à sa place', 'pas à sa place'): 'mot à part' if haut_avant < 0 else 'mot pris',
            }.get((avant['réponse'], page['réponse']), 'indécis')


# ------------------------------------------------------------------ Chiffres sans réponse
def trois_groupes(mots):
    dedans, bouts = trier(mots)
    return {"mots de l'intérieur": dedans, 'derniers mots en m ou g': [m for m in bouts if m.signes[-1] in 'mg'],
            AUTRES: [m for m in bouts if m.signes[-1] not in 'mg']}


def debuts_en_q(groupe):
    apres_y, apres_autre = [m for m in groupe if m.avant == 'y'], [m for m in groupe if m.avant not in 'y*?']
    return [n for suite in (apres_y, apres_autre) for n in (sum(m.signes[0] == 'q' for m in suite), len(suite))]


def rarete(dedans):
    """Deux fonctions : le premier signe d'un mot est-il rare (il ouvre moins de 5 % des mots de l'intérieur) ?
    Est-il presque absent (il en ouvre moins de 10, ou aucun) ?"""
    premiers = Counter(m.signes[0] for m in dedans)
    return lambda m: 20 * premiers[m.signes[0]] < len(dedans), lambda m: premiers[m.signes[0]] < 10


def premiers_rares(mots):
    rare, presque_absent = rarete(trier(mots)[0])
    return {nom: [100 * sum(map(rare, groupe)) / (len(groupe) or math.nan), sum(map(presque_absent, groupe))]
            for nom, groupe in trois_groupes(mots).items()}


def fin_de(mot):
    return next(nom for nom, motif in FINS.items() if re.search(motif, mot))


def fins_selon_la_place(mots):
    fins = {'avant-dernier': Counter(), 'dernier': Counter(), 'dernier du paragraphe': Counter(), 'intérieur': Counter()}
    for m in mots:
        dernier = 'dernier' if m.suivie else 'dernier du paragraphe' if m.fin else None
        place = 'intérieur' if m.apres > 1 else 'avant-dernier' if m.apres == 1 else dernier
        if place and m.cote[0] != '|' and m.avant not in '*?':
            fins[place][fin_de(m.signes)] += 1
    return {place: {'mots': sum(c.values()), **{nom: 100 * c[nom] / (sum(c.values()) or math.nan) for nom in FINS}} for place, c in fins.items()}


def plus_frequents(mots):
    """Les douze derniers mots en m ou g les plus fréquents, avec leurs comptes."""
    dedans, bouts = [Counter(m.signes for m in groupe) for groupe in trier(mots)]
    ecrits = {mot: [next((long for long, court in COURT.items() if court == signe), signe) for signe in mot] for mot in bouts}
    resultat = {}
    for mot in sorted((mot for mot in bouts if mot[-1] in 'mg'), key=lambda mot: (-bouts[mot], ecrits[mot]))[:12]:
        comptes = [bouts[mot], dedans[mot]]
        if coupe := re.fullmatch('(.*)([ao])i*m', mot):
            debut, voyelle = coupe.groups()
            en_rln = [autre for autre in dedans if re.fullmatch(debut + voyelle + 'i*[rln]', autre)]
            comptes += [sum(dedans[autre] for autre in en_rln), dedans[debut + 'y'], dedans[debut]]
        resultat[''.join(ecrits[mot])] = comptes
    return resultat


def effectifs(lignes, mots):
    suivies, (dedans, bouts) = [ligne for ligne in lignes if ligne.suivie], trier(mots)
    lisibles, calculer_a = [m for m in dedans if m.avant not in '*?'], habitudes(dedans)
    deux = lisibles, list(filter(rarete(dedans)[0], lisibles))
    return {"lignes suivies d'une autre": len(suivies), 'feuilles': len({ligne.feuille for ligne in suivies}),
            'pages': len({ligne.page for ligne in suivies}), "mots de l'intérieur": len(dedans),
            'dont en m ou g': sum(m.signes[-1] in 'mg' for m in dedans),
            "ce qu'ils gardent du lien prévu, en % : [tous, ceux dont le premier signe est rare]":
                {indice: [100 * rapport(*lien(groupe, indice, calculer_a)[None]) for groupe in deux] for indice in INDICES},
            'derniers mots mesurés': len(bouts), 'derniers mots en m ou g': sum(m.signes[-1] in 'mg' for m in bouts),
            'derniers mots en am': sum(fin_de(m.signes) == 'am' for m in bouts)}


# ------------------------------------------------------------------ Tout le calcul, puis la comparaison
def tout_calculer():
    fichiers = {'ZL': lire('ZL3b-n.txt'), 'IT': lire('IT2a-n.txt')}
    lignes = {(s, t): [ligne for ligne in fichiers[t] if ligne.scribe == s] for s in SCRIBES for t in fichiers}
    mots = {cle: mots_utilisables(siennes) for cle, siennes in lignes.items()}
    surs = {(s, 'espaces sûrs'): [m for m in mots[s, 'ZL'] if ',' not in m.cote] for s in SCRIBES}
    mesures = {}
    for (s, t), lus in {**mots, **surs}.items():
        for sans in {None, *(m.feuille for m in lus)}:            # une feuille ôtée pour de bon, ou aucune
            restent = [m for m in lus if m.feuille != sans]
            mesures[s, t, sans] = {**liens(restent, GROUPES), 'am': devant_am(restent)}
    question1 = {indice: {nom: bilan(mesures, indice, scribes) for nom, scribes in MAINS.items()} for indice in INDICES}
    for bilans in question1.values():
        commun = bilans['les trois ensemble']
        commun['scribes qui disent le contraire'] = [s for s in SCRIBES if contraires(bilans['scribe ' + s]['réponse'], commun['réponse'])]
    par_genre = {genre: {} for genre in GENRES}
    for t in fichiers:
        trois = [liens(mots[s, t], GENRES) for s in SCRIBES]
        for genre, motif in GENRES.items():
            par_genre[genre][t] = {'mots': sum(bool(re.search(motif, m.signes)) for s in SCRIBES for m in trier(mots[s, t])[1]),
                                   **{indice: marge(part, [un[indice][genre] for un in trois]) for indice in INDICES}}

    def partout(calcul):
        return {'scribe ' + s: {t: calcul(mots[s, t]) for t in fichiers} for s in SCRIBES}
    resultat = {
        'effectifs': {'scribe ' + s: {t: effectifs(lignes[s, t], mots[s, t]) for t in fichiers} for s in SCRIBES},
        '1. les deux indices ensemble': {nom: deux_indices(*(question1[indice][nom] for indice in INDICES)) for nom in MAINS},
        **{'1. à sa place ? ' + indice: question1[indice] for indice in INDICES},
        '2. devant am': {'scribe ' + s: bilan(mesures, 'am', (s,)) for s in SCRIBES},
        'sans réponse': {
            'à sa place ? par genre de mot': par_genre,
            'les débuts en q : [après y, sur, après une autre fin, sur]':
                partout(lambda siens: {nom: debuts_en_q(groupe) for nom, groupe in trois_groupes(siens).items()}),
            'les mots dont le premier signe est rare, en %, puis presque absent, en nombre': partout(premiers_rares),
            'fins selon la place, en %': partout(fins_selon_la_place),
            "les derniers mots en m ou g les plus fréquents dans ZL : "
            "[au bout ; à l'intérieur : lui-même, avec r, l ou n, avec y, sans sa fin]":
                {'scribe ' + s: plus_frequents(mots[s, 'ZL']) for s in SCRIBES}}}
    return json.loads(json.dumps(resultat), parse_float=lambda v: round(float(v), 1), parse_constant=lambda v: None)      # null : infini


def aplatir(x, chemin=''):
    """{chemin: valeur} pour chaque valeur du résultat."""
    if not x or not isinstance(x, (dict, list)):
        return {chemin: x}
    branches = x.items() if isinstance(x, dict) else enumerate(x, 1)
    return {c: v for cle, y in branches for c, v in aplatir(y, f'{chemin}/{cle}').items()}


def comparer(moi, lui):
    """Montre les désaccords et renvoie leur nombre. Deux nombres à une décimale s'accordent à 0,2 près ; le reste doit être pareil."""
    moi, lui = aplatir(moi), aplatir(lui)
    paires = {c: (moi.get(c, 'absent'), lui.get(c, 'absent')) for c in {**moi, **lui}}
    ecarts = {c: abs(a - b) for c, (a, b) in paires.items() if isinstance(a, float) and isinstance(b, (int, float))}
    faux = [c for c, (a, b) in paires.items() if (ecarts[c] > 0.2 + 1e-9 if c in ecarts else a != b)]
    for c in faux:
        print('DÉSACCORD', c, ':', paires[c][0], 'ici,', paires[c][1], 'dans RESULTAT.json')
    print(f'{len(paires)} valeurs comparées, plus grand écart {max(ecarts.values(), default=0):.1f}, {len(faux)} désaccord(s)')
    return len(faux)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--ecrire':
        Path(sys.argv[2]).write_text(json.dumps(tout_calculer(), ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    elif len(sys.argv) > 1:
        sys.exit(__doc__)
    else:
        autre = json.loads((Path(os.environ.get('SORTIE') or ICI) / 'RESULTAT.json').read_text(encoding='utf-8'))
        autre.pop('fichiers lus', None)
        sys.exit(1 if comparer(tout_calculer(), autre) else 0)

"""Second programme : il refait les calculs d'après METHODS.md seul, sans rien prendre au premier.

    python3 -B recompte.py                     refait tout et compare avec RESULTAT.json
    python3 -B recompte.py --ecrire FICHIER    écrit ses propres résultats dans FICHIER

Variables facultatives : DEPOT, la racine du dépôt ; SORTIE, le dossier de RESULTAT.json.
Un mot est ici une suite de signes : chedy est ('ch', 'e', 'd', 'y'). Son reste est ce qui suit le premier signe.
"""
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from statistics import fmean
from types import SimpleNamespace

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
DEPOT = Path(os.environ.get('DEPOT') or ICI.parent.parent)
FICHIERS = {'ZL': 'ZL3b-n.txt', 'IT': 'IT2a-n.txt'}
SIGNES = ('d', 'y', 's')
PARTS = ('ajouté', 'changé', 'déjà ainsi')
ALERTES = ('restes inconnus en trop', 'mots déjà connus en trop')
DEBUT, DESSIN, INTERIEUR, CONNU = 'début de ligne', 'après un dessin', 'intérieur', 'connu'
CLASSES = {                                                    # le nom de chaque classe, puis ses signes
    'a': 'a', 'ch ou sh': 'ch sh', 'cth, ckh, cph ou cfh': 'cth ckh cph cfh', 'k ou t': 'k t', 'p ou f': 'p f', 'o': 'o', 'q': 'q',
    'l ou r': 'l r', 'e': 'e', 'a, k ou t ensemble': 'a k t', 'd, y ou s': 'd y s'}
COLONNES = {
    'parts et alertes': '[valeur, bas, haut], en % du surplus',
    'restes connus': 'en % des ouvertures', 'mots déjà connus': 'en % des mots lus ajoutés ou changés',
    'mots manquants et retrouvés': 'attendus et vus : nombre de mots ; le reste : [valeur, demi-fourchette], en % du surplus',
    'mots de tête': "[mot, en tête, à l'intérieur, sans son premier signe à l'intérieur, % ajouté, % changé, % déjà ainsi]"}

# ---------------------------------------------------------------- Lecture
# Dans l'ordre : dessins, autres balises, lectures hésitantes, signes rares, puis accolades, apostrophes et blancs.
NETTOYAGE = (('<[-~]>', '|'), ('<[^>]*>', ''), (r'\[([^]:]*)[^]]*\]', r'\1'), (r'@\d+;', '*'), (r"[{}'\s]", ''))
SIGNE = re.compile('cth|ckh|cph|cfh|ch|sh|[a-z*?]')


@lru_cache(maxsize=None)
def lignes_lues(texte):
    """Pour chaque scribe, ses lignes P0 : (page, feuille, mots, coupures, ordinaire ou non). La coupure i vient juste après le mot i."""
    lignes, page, feuille, scribe = {'1': [], '2': [], '3': []}, None, None, None
    for ligne in (DEPOT / 'voynich_20261028' / 'data' / FICHIERS[texte]).read_text(encoding='utf-8').split('\n'):
        entete = re.match(r'<([^,>]+)>\s*<!(.*)>', ligne)
        if entete:
            page, valeurs = entete[1], dict(re.findall(r'\$(\w)=([^\s>]+)', entete[2]))
            feuille, scribe = valeurs['Q'] + valeurs.get('B', page), valeurs.get('H')
        marque = re.search(r'<@H=(\w)>', ligne)
        scribe = marque[1] if marque else scribe
        corps = re.match(r'<[^,>]+,(.)P0>(.*)', ligne)
        if corps and scribe in lignes:
            propre = corps[2]
            for motif, nouveau in NETTOYAGE:
                propre = re.sub(motif, nouveau, propre)
            morceaux = re.findall('([.,|]*)([^.,|]+)', propre)
            mots = [tuple(SIGNE.findall(m)) for _, m in morceaux]
            ordinaire = len(mots) >= 3 and '<%>' not in ligne and corps[1] != '='
            lignes[scribe].append((page, feuille, mots, [max(c, key='.,|'.index) for c, _ in morceaux[1:]], ordinaire))
    return lignes


@lru_cache(maxsize=None)
def mots_utilisables(texte, scribe, surs):
    """Mots utilisables (page, feuille, mot), rangés par place. Si surs est vrai, sans ceux qui touchent un espace douteux."""
    places = defaultdict(list)
    for page, feuille, mots, coupures, ordinaire in lignes_lues(texte)[scribe]:
        for i, mot in enumerate(mots):
            avant, apres = ([''] + coupures + [''])[i:i + 2]   # rien avant le premier mot, rien après le dernier
            if len(mot) < 2 or '*' in mot or '?' in mot or surs and ',' in (avant, apres):
                continue
            if avant not in ('', '|'):                         # mot connu : dans toute ligne, sauf en tête et après un dessin
                places[CONNU].append((page, feuille, mot))
            if ordinaire and apres:                            # le reste : lignes ordinaires, jamais le dernier mot
                place = DEBUT if i == 0 else DESSIN if avant == '|' else 'avant un dessin' if apres == '|' else INTERIEUR
                places[place].append((page, feuille, mot))
    return places


# ---------------------------------------------------------------- Trois probabilités et leur mélange
def probabilite(liste):
    """P(r) d'après une liste : la suite entière, plus sa chaîne de signes avec un poids de 200."""
    suites, paires, premiers = Counter(liste), Counter(), Counter()
    for suite, c in suites.items():
        for u, v in zip(('début',) + suite, suite + ('fin',)):
            paires[u, v] += c
            premiers[u] += c
    total, k = sum(suites.values()), 1 + len({v for _, v in paires})

    def p(suite):
        q = math.prod((paires[u, v] + 0.1) / (premiers[u] + 0.1 * k) for u, v in zip(('début',) + suite, suite + ('fin',)))
        return (suites[suite] + 200 * q) / (total + 200)
    return p


@lru_cache(maxsize=None)
def trois_probabilites(texte, scribe, surs, feuille, x):
    """P ajouté, P changé et P déjà ainsi derrière le signe x, d'après les mots intérieurs des autres feuilles."""
    ailleurs = [m for _, f, m in mots_utilisables(texte, scribe, surs)[INTERIEUR] if f != feuille]
    return [probabilite(liste) for liste in (ailleurs, [m[1:] for m in ailleurs if m[0] != x], [m[1:] for m in ailleurs if m[0] == x])]


def sommet(pente, haut):
    """Entre 0 et haut, le point où une pente décroissante s'annule, ou le bord exact. 22 partages en deux : juste à 2e-7 près."""
    bas = 0
    if pente(bas) <= 0:
        return bas
    if pente(haut) >= 0:
        return haut
    for _ in range(22):
        milieu = (bas + haut) / 2
        bas, haut = (milieu, haut) if pente(milieu) > 0 else (bas, milieu)
    return (bas + haut) / 2


def melange(chances):
    """a, b et 1 - a - b, sans espérance-maximisation. Il n'y a qu'un sommet : on cherche le meilleur a, avec le meilleur b pour ce a."""
    def meilleur_b(a):
        return sommet(lambda b: sum((pc - pd) / (a * pa + b * pc + (1 - a - b) * pd) for pa, pc, pd in chances), 1 - a)

    def pente(a):
        b = meilleur_b(a)
        termes = [(pa - pd, pc - pd, a * pa + b * pc + (1 - a - b) * pd) for pa, pc, pd in chances]
        # Si b veut encore monter, il est au bord a + b = 1 : a ne peut monter que si b descend d'autant.
        return sum(u / p for u, _, p in termes) - max(0, sum(v / p for _, v, p in termes))

    a = sommet(pente, 1)
    b = meilleur_b(a)
    return a, b, 1 - a - b


# ---------------------------------------------------------------- Tous les comptes d'un scribe dans une transcription
@lru_cache(maxsize=None)
def etude(texte, scribe, place, surs):
    """Un bilan au complet (None), puis un bilan sans chacune des feuilles. Un bilan compte, par signe, tout ce qui s'additionne."""
    places = mots_utilisables(texte, scribe, surs)
    interieurs, ouvertures = ([(f, m) for _, f, m in places[lieu]] for lieu in (INTERIEUR, place))
    feuilles = sorted({f for f, _ in ouvertures})

    # Ouvertures attendues : pour chacune, les parts ordinaires de sa page, ou de sa feuille si la page a moins de 10 mots intérieurs.
    debuts, attendus = defaultdict(Counter), Counter()
    for page, f, mot in places[INTERIEUR]:
        debuts[page][mot[0]] += 1
        debuts['feuille', f][mot[0]] += 1
    for page, f, _ in places[place]:
        compte = debuts[page] if sum(debuts[page].values()) >= 10 else debuts['feuille', f]
        for signe, c in compte.items():
            attendus[f, signe] += c / sum(compte.values())

    # Mots connus : ceux de toutes les feuilles. Restes connus d'une feuille : les mots intérieurs des autres, et ce qui suit leur premier signe.
    mots_connus = {m for _, _, m in places[CONNU]}
    ailleurs = {ici: {m for f, m in interieurs if f != ici} for ici in {f for f, _ in interieurs + ouvertures}}
    connus = {f: mots | {m[1:] for m in mots} for f, mots in ailleurs.items()}

    # Les ouvertures x r de chaque signe x : (feuille, r, trois probabilités). Puis ce que donne le hasard, quand x r vient d'un mot intérieur
    # de trois façons : x mis devant, x mis à la place du premier signe, x déjà là. Une part sans aucun mot vaut 0.
    # Pour les deux premières, h laisse de côté les mots en d, y ou s ; k garde ceux des listes « ajouté » et « changé », sur toutes les feuilles.
    autres, restes, h, k = [(f, m) for f, m in interieurs if m[0] not in SIGNES], {}, {}, {}
    for x in SIGNES:
        restes[x] = [(f, m[1:], [p(m[1:]) for p in trois_probabilites(texte, scribe, surs, f, x)]) for f, m in ouvertures if m[0] == x]
        facons = autres, [(f, m[1:]) for f, m in autres], [(f, m[1:]) for f, m in interieurs if m[0] == x]
        for ici in feuilles:                                   # h, la part de restes connus : sur cette feuille, à défaut sur toutes
            h[x, ici] = [fmean([r in connus[f] for f, r in liste if f == ici] or [r in connus[f] for f, r in liste] or [0]) for liste in facons]
        entiers, sans_premier = [m for _, m in interieurs], [m[1:] for _, m in interieurs if m[0] != x]
        for signe in {r[0] for _, r, _ in restes[x]}:          # k, la part de mots connus, quand r commence par ce signe
            k[x, signe] = [fmean([(x,) + r in mots_connus for r in liste if r[0] == signe] or [0]) for liste in (entiers, sans_premier)]

    # Une feuille laissée de côté aide toujours à connaître les mots des autres : les probabilités, h et k ne changent pas.
    bilans, explications = {}, defaultdict(list)
    for sans in [None] + feuilles:
        c = bilans[sans] = Counter(('vus', m[0]) for f, m in ouvertures if f != sans)
        for (f, signe), v in attendus.items():
            c['attendus', signe] += v if f != sans else 0
        for x in SIGNES:
            gardes = [mot for mot in restes[x] if mot[0] != sans]
            poids = melange([chances for _, _, chances in gardes])
            c['ajouté', x], c['changé', x] = poids[0] * len(gardes), poids[1] * len(gardes)
            for f, r, chances in gardes:
                produits = [w * p for w, p in zip(poids, chances)]
                pa, pc, pd = (v / sum(produits) for v in produits)     # la chance de chaque explication pour ce mot
                c['derrière', r[0]] += pa                      # rangé par premier signe du reste, le reste du bilan par signe x
                c['restes vus', x] += r in connus[f]
                c['restes attendus', x] += sum(w * v for w, v in zip(poids, h[x, f]))
                c['L', x] += pa + pc
                c['V', x] += pa + pc if (x,) + r in mots_connus else 0
                c['E', x] += pa * k[x, r[0]][0] + pc * k[x, r[0]][1]
                if sans is None:
                    explications[(x,) + r].append((pa, pc, pd))
    return SimpleNamespace(interieurs=interieurs, feuilles=feuilles, bilans=bilans, explications=explications)


# ---------------------------------------------------------------- Parts, alertes, marges et réponses
def somme(etudes, signes, rang=None, feuille=None):
    """Les comptes de ces signes chez ces scribes, sans une feuille d'un seul d'entre eux."""
    total = Counter()
    for i, e in enumerate(etudes):
        for (nom, signe), v in e.bilans[feuille if i == rang else None].items():
            total[nom] += v if signe in signes else 0
    return total


def avec_marge(etudes, calcul):
    """calcul() donne des chiffres nommés ; calcul(rang, feuille), les mêmes sans cette feuille. Ici, [valeur, t √variance]."""
    groupes, variances = [[calcul(i, f) for f in e.feuilles] for i, e in enumerate(etudes)], Counter()
    for g in groupes:                                          # un groupe par scribe
        for nom in g[0]:
            m = fmean(chiffres[nom] for chiffres in g)
            variances[nom] += (len(g) - 1) / len(g) * sum((chiffres[nom] - m) ** 2 for chiffres in g)
    n, z = sum(len(g) - 1 for g in groupes), 1.959964
    t = z + (z**3 + z) / (4 * n) + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * n**2) + (3 * z**7 + 19 * z**5 + 17 * z**3 - 15 * z) / (384 * n**3)
    return {nom: [v, t * math.sqrt(variances[nom])] for nom, v in calcul().items()}


def mesure(etudes, signes):
    """Une lecture : ouvertures, surplus, parts et alertes de ces signes chez ces scribes. L, V et E sont les sommes de la seconde alerte."""
    def pour_cent(*sans):
        c = somme(etudes, signes, *sans)
        surplus, L, V, E = c['vus'] - c['attendus'], c['L'], c['V'], c['E']
        ajoute, change = 100 * c['ajouté'] / surplus, 100 * c['changé'] / surplus
        inconnus = 100 * (c['restes attendus'] - c['restes vus']) / surplus
        connus = 100 * L * (V - E) / (L - E) / surplus if L - E >= 1e-9 else 0.0   # sous un milliardième : 0
        return dict(zip(PARTS + ALERTES, (ajoute, change, 100 - ajoute - change, inconnus, connus)))

    c = somme(etudes, signes)
    return {
        'ouvertures': c['vus'], 'surplus': c['vus'] - c['attendus'],
        **{nom: [v, v - marge, v + marge] for nom, (v, marge) in avec_marge(etudes, pour_cent).items()},
        'restes connus, vus puis attendus': [100 * c['restes ' + nom] / (c['vus'] or 1) for nom in ('vus', 'attendus')],
        'mots déjà connus, vus puis attendus': [100 * c[nom] / c['L'] if c['L'] > 0.05 else 0.0 for nom in ('V', 'E')]}


def reponses(*lectures):
    """Les réponses d'une ou de deux lectures. Un excès est ignoré jusqu'à 10 % du surplus et compte en entier au-dessus. Après 20, il bloque."""
    sortie, exces = {}, [[lecture[nom][0] for nom in ALERTES] for lecture in lectures]
    retenus = [[v if v > 10 else 0 for v in deux] for deux in exces]               # chaque lecture garde ses deux excès
    trop_inconnus, trop_connus = (max(valeurs) > 20 for valeurs in zip(*exces))    # une seule lecture suffit
    for nom in PARTS:
        # Un reste inconnu élargit tout. Un mot connu de trop était sans doute déjà ainsi : il ne joue que dans ce sens.
        vers_le_bas, vers_le_haut, bloquees = (0, 1, ['non']) if nom == 'déjà ainsi' else (1, 0, ['oui', 'surtout'])
        bas = min(lecture[nom][1] - inconnus - vers_le_bas * connus for lecture, (inconnus, connus) in zip(lectures, retenus))
        haut = max(lecture[nom][2] + inconnus + vers_le_haut * connus for lecture, (inconnus, connus) in zip(lectures, retenus))
        reponse = 'surtout' if bas > 50 else 'oui' if bas > 100 / 3 else 'non' if haut < 100 / 3 else 'indécis'
        sortie[nom] = 'indécis' if trop_inconnus or trop_connus and reponse in bloquees else reponse
    return sortie if all(lecture['surplus'] > 0 for lecture in lectures) else dict.fromkeys(PARTS, 'indécis')


def question(scribes, signes=SIGNES, place=DEBUT):
    """La mesure dans les deux transcriptions, puis le contrôle, qui peut seulement retirer une réponse."""
    zl, it, controle = (mesure([etude(texte, s, place, surs) for s in scribes], signes)
                        for texte, surs in (('ZL', False), ('IT', False), ('ZL', True)))
    lues, sans_eux = reponses(zl, it), reponses(controle)
    retenues = {nom: 'indécis' if {lues[nom], sans_eux[nom]} in ({'non', 'oui'}, {'non', 'surtout'}) else lues[nom] for nom in PARTS}
    return {'ZL': zl, 'IT': it, 'réponses lues': lues,
            'espaces sûrs, dans ZL': controle, 'réponses sans eux': sans_eux, 'réponses retenues': retenues}


# ---------------------------------------------------------------- Chiffres sans réponse
def details(texte, scribe):
    """Tout ce que la méthode donne sans réponse pour un scribe, au début des lignes."""
    e = etude(texte, scribe, DEBUT, False)

    def classe(signes):
        def pour_cent(*sans):
            c, tous = somme([e], signes, *sans), somme([e], SIGNES, *sans)
            surplus = tous['vus'] - tous['attendus']
            manquants, derriere = 100 * (c['attendus'] - c['vus']) / surplus, 100 * c['derrière'] / surplus
            return {'manquants': manquants, 'derrière un signe ajouté': derriere, 'écart': manquants - derriere}

        c = somme([e], signes)
        return {'attendus': float(c['attendus']), 'vus': c['vus'], **avec_marge([e], pour_cent)}

    dedans, tete = Counter(m for _, m in e.interieurs), e.explications
    # Mots d'un seul signe lisible. Un signe qui n'est seul qu'en fin de ligne n'entre pas dans la liste.
    seuls = Counter((m[0], 'tête' if i == 0 else 'milieu') for _, _, mots, _, ordinaire in lignes_lues(texte)[scribe] if ordinaire
                    for i, m in enumerate(mots[:-1]) if len(m) == 1 and m[0] not in '*?')
    return {
        'par signe': {x: {nom: v for nom, v in mesure([e], [x]).items() if nom in PARTS} for x in SIGNES},
        'mots manquants et retrouvés': {nom: classe(signes.split()) for nom, signes in CLASSES.items()},
        'mots de tête': [
            [''.join(m), len(tete[m]), dedans[m], dedans[m[1:]]] + [round(100 * fmean(chances)) for chances in zip(*tete[m])]
            for m in sorted(tete, key=lambda m: (-len(tete[m]), m))[:25]],
        "mots d'un seul signe : [en tête, à l'intérieur]": {
            x: [seuls[x, 'tête'], seuls[x, 'milieu']] for x in sorted({x for x, _ in seuls}, key=lambda x: (-seuls[x, 'tête'], x))}}


# ---------------------------------------------------------------- Résultats et comparaison
def calcule():
    """Tous les chiffres. Un aller-retour par JSON arrondit les décimaux à un chiffre (le + 0.0 change -0.0 en 0.0)."""
    return json.loads(json.dumps({
        '1. par scribe': {'scribe ' + s: question(s) for s in '123'},
        '2. par signe, scribes réunis': {x: question('123', [x]) for x in SIGNES},
        '3. après un dessin, scribe 1': question('1', place=DESSIN),
        'sans réponse': {'après un dessin, scribe 2': {t: mesure([etude(t, '2', DESSIN, False)], SIGNES) for t in FICHIERS},
                         **{'scribe ' + s: {t: details(t, s) for t in FICHIERS} for s in '123'}}
    }), parse_float=lambda v: round(float(v), 1) + 0.0)


def aplatit(v, chemin=()):
    """Toutes les valeurs d'un résultat, rangées par chemin."""
    if not v or not isinstance(v, (dict, list)):
        return {chemin: v}
    return {c: w for cle, x in (v.items() if isinstance(v, dict) else enumerate(v)) for c, w in aplatit(x, chemin + (cle,)).items()}


def compare(mien, sien):
    """Un décimal peut s'écarter de 0,2 et un pour cent entier de 1. Les autres nombres et les mots doivent être égaux."""
    mien, sien = aplatit(mien), aplatit({section: sien.get(section, 'absent') for section in mien})
    plus_grand, desaccords = {float: (0, 'aucun'), int: (0, 'aucun')}, []
    for chemin in {**mien, **sien}:
        ici, autre, nom = mien.get(chemin, 'absent'), sien.get(chemin, 'absent'), ' > '.join(map(str, chemin))
        permis = 0.2 if isinstance(ici, float) else 1 if 'mots de tête' in chemin and chemin[-1] in (4, 5, 6) else 0
        ecart = 0 if ici == autre else math.inf                # deux mots différents, ou une valeur absente
        if type(ici) in plus_grand and type(autre) in plus_grand:
            ecart = abs(ici - autre)
            plus_grand[type(ici)] = max(plus_grand[type(ici)], (ecart, nom), key=lambda e: e[0])
        if not ecart <= permis + 1e-9:                         # écrit ainsi, un NaN est aussi un désaccord
            desaccords.append(f'{nom} : {ici} ici, {autre} dans RESULTAT.json')
    print(f'{sum(c in sien for c in mien)} valeurs comparées. Plus grand écart :',
          '{:.1f} pour un décimal ({}), {} pour un nombre entier ({}).'.format(*plus_grand[float], *plus_grand[int]))
    print(*desaccords, f'{len(desaccords)} désaccord(s).', sep='\n')
    return 1 if desaccords else 0


if __name__ == '__main__':
    if len(sys.argv) == 1:
        premier = json.loads((Path(os.environ.get('SORTIE') or ICI) / 'RESULTAT.json').read_text(encoding='utf-8'))
        sys.exit(compare(calcule(), premier))
    if len(sys.argv) != 3 or sys.argv[1] != '--ecrire':
        sys.exit('Usage : python3 -B recompte.py [--ecrire FICHIER]')
    Path(sys.argv[2]).write_text(json.dumps({'colonnes': COLONNES, **calcule()}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

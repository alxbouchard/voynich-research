#!/usr/bin/env python3
"""Second programme de l'étude 173, écrit à partir du texte METHODS.md, sans ouvrir le premier.

Quand le scribe allait à la ligne, tenait-il déjà le mot suivant ? L'étude cherche un lien entre le blanc laissé au bout
d'une ligne et la largeur naturelle du premier mot de la ligne suivante. Ce programme refait les nombres publiés avec sa
propre lecture des transcriptions et de la carte des mots, puis il les compare. Quelques détails manquaient dans la première
version du texte : ils ont été trouvés en essayant plusieurs lectures sur les faux manuscrits et sur ESSAIS.json.

    python3 -B recompte.py --essais    refait ESSAIS.json, sauf les livres fabriqués
    python3 -B recompte.py             refait tout RESULTAT.json

Le fichier à vérifier est à côté du programme. S'il manque, rien n'est calculé. Le dépôt est deux dossiers plus haut, ou à
l'endroit donné par la variable DEPOT. Python 3.9 ou plus, aucune bibliothèque à installer, aucun accès au réseau.

Avec --essais, la réponse reste cachée : le programme s'arrête s'il est sur le point de rapprocher un blanc et la largeur du
premier mot de la ligne suivante. Pour compter les lignes utilisables, tous les mots ont alors la largeur 1.

Règles de comparaison
- Un nombre sans tirage au sort doit être le même à 0,0001 près.
- Une marge vient des tirages de ce programme, 10 000 comme dans le texte. La borne basse publiée doit tomber entre ses
  centiles 1,5 et 3,5, la borne haute entre ses centiles 96,5 et 98,5.
- La réponse doit être la même. Si elle diffère seulement parce qu'une limite, 0 ou 0,055, tombe dans ces intervalles, elle
  est dite « au bord » et ne compte pas comme un écart.
- Sans chaque feuille à son tour, le texte annonce 2 000 tirages : les intervalles ont un centile de plus de chaque côté. Le
  nombre de réponses semblables est « au bord » s'il est possible en tenant compte de ces intervalles.
- Une valeur qui manque d'un côté est un vrai écart.

Code de sortie : 0 sans vrai écart, 1 s'il y en a, 2 s'il n'y avait rien à comparer.
"""
import gzip
import json
import math
import os
import random
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean, median, pstdev
from types import SimpleNamespace

ICI = Path(__file__).resolve().parent
ZL = 'voynich_20261028/data/ZL3b-n.txt'
IT = 'voynich_20261028/data/IT2a-n.txt'
CARTE = 'research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz'
SCRIBES = '123'
LIMITE = 0.055
TIRAGES, TIRAGES_SANS = 10000, 2000
TOLERANCE = 0.0001
AUTRES = (-3, -2, -1, 0, 2, 3, 4)
CLASSES = (('blanc de 0.0 à 0.1 mot', 0, 0.1), ('blanc de 0.1 à 0.3 mot', 0.1, 0.3), ('blanc de 0.3 ou plus mot', 0.3, math.inf))
ILLISIBLE = '?'


# --- Lecture des transcriptions et de la carte ---

def couper(texte):
    """Les mots d'une ligne : première lecture de [a:b], morceaux recollés aux espaces douteux, coupure aux dessins."""
    texte = re.sub(r'<!.*?>', '', texte)
    texte = re.sub(r'<[-~]>', '.', texte)
    texte = re.sub(r'<.*?>', '', texte)
    texte = re.sub(r'\[([^]:]*)[^]]*]', r'\1', texte)
    return [mot for mot in texte.replace(',', '').split('.') if mot]


def signes(mot):
    """Les signes d'un mot. Les accolades et les apostrophes sont retirées avant la coupure : c'h est donc un seul signe."""
    trouves = re.findall(r'c[tkpf]h|[cs]h|[a-z]|@\d+;|[*?]', re.sub(r"[{}']", '', mot))
    return [s if s.isalpha() else ILLISIBLE for s in trouves]


def lettres(mot):
    return re.sub('[^a-z]', '', mot)


def lire(chemin):
    """Les lignes de paragraphe (P0), dans l'ordre du fichier. `suite` : une autre ligne du même paragraphe vient après."""
    lignes, variables = [], {}
    for brute in chemin.read_text(encoding='latin-1').split('\n'):
        entete = re.match(r'<([^.,>]+)>\s*(<!.*)?$', brute)
        if entete:
            variables = dict(re.findall(r'\$(\w)=([^\s>])', entete.group(2) or ''))
        trouve = re.match(r'<([^.,>]+)\.(\d+),.(..)>\s*(.*)$', brute)
        if not trouve:
            continue
        page, numero, genre, texte = trouve.groups()
        variables.update(re.findall(r'<@(\w)=(.)>', texte))
        lignes.append(SimpleNamespace(
            page=page, numero=int(numero), genre=genre, scribe=variables.get('H'), feuille=(variables.get('Q'), variables.get('B')),
            ouvre='<%>' in texte, ferme='<$>' in texte, mots=couper(texte), suite=False))
    for ligne, apres in zip(lignes, lignes[1:]):
        ligne.suite = (ligne.genre == apres.genre == 'P0' and ligne.page == apres.page and apres.numero == ligne.numero + 1
                       and ligne.scribe == apres.scribe and not ligne.ferme and not apres.ouvre)
    return [ligne for ligne in lignes if ligne.genre == 'P0']


def placer(lignes, carte):
    """Pose les mots sur les photographies. Rend les pages : {(page, photographie): lignes dans l'ordre}."""
    pages = defaultdict(list)
    for ligne in lignes:
        if ligne.scribe not in tuple(SCRIBES):
            continue
        ligne.places = {}
        for rang, mot in enumerate(ligne.mots, 1):
            fiche = carte.get(f'{ligne.page}.{ligne.numero}.w{rang}')
            if fiche and lettres(fiche['eva']) == lettres(mot):
                ligne.places[rang] = fiche['image'], fiche['ink']
        if not ligne.places:
            continue
        ligne.signes = [signes(mot) for mot in ligne.mots]
        photo = ligne.places[max(ligne.places)][0]
        ligne.boites = {rang: boite for rang, (image, boite) in ligne.places.items() if image == photo}
        dernieres = [ligne.boites[rang] for rang in sorted(ligne.boites)[-3:]]
        ligne.hauteur = 6 * sum(haut + bas for _, haut, _, bas in dernieres) // len(dernieres)     # en douzièmes de pixel
        ligne.bout = ligne.boites[len(ligne.mots)][2] if len(ligne.mots) in ligne.boites else None
        pages[ligne.page, photo].append(ligne)
    for page in pages.values():
        page.sort(key=lambda ligne: ligne.numero)
    return dict(pages)


# --- Largeur naturelle des signes ---

def moindres_carres(mots, garde, echelle):
    """Une largeur par signe et une constante (clé vide), pour des mots (page, signes comptés, largeur mesurée)."""
    rang = {s: i for i, s in enumerate(garde + [''])}
    taille = len(rang)
    table = [[0.0] * (taille + 1) for _ in range(taille)]
    for page, compte, largeur in mots:
        e = echelle[page]
        termes = [(rang[s], n * e) for s, n in compte.items()] + [(taille - 1, e)]
        for i, x in termes:
            for j, y in termes:
                table[i][j] += x * y
            table[i][taille] += x * largeur
    for i in range(taille):
        pivot = max(range(i, taille), key=lambda r: abs(table[r][i]))
        table[i], table[pivot] = table[pivot], table[i]
        table[i] = [x / table[i][i] for x in table[i]]
        for r in range(taille):
            if r != i and table[r][i]:
                table[r] = [x - table[r][i] * y for x, y in zip(table[r], table[i])]
    return {s: table[i][taille] for s, i in rang.items()}


def somme(largeurs, compte):
    return largeurs[''] + sum(n * largeurs[s] for s, n in compte.items())


def mesurer_signes(pages):
    """Les largeurs des signes de chaque scribe, et le mot moyen de chaque page : (mesuré, naturel).

    Un mot intérieur compte sur sa propre photographie, même si la ligne finit sur une autre (f101v). La page écrite par deux
    scribes (f115r) a une échelle pour chacun, mais un seul mot moyen."""
    interieurs = defaultdict(list)
    for (page, _), lignes in pages.items():
        for ligne in lignes:
            for rang, (photo, boite) in ligne.places.items():
                mot = ligne.signes[rang - 1]
                if 2 <= rang <= len(ligne.mots) - 2 and ILLISIBLE not in mot:
                    interieurs[ligne.scribe].append(((page, photo), Counter(mot), boite[2] - boite[0]))
    tables, par_page = {}, defaultdict(list)
    for scribe, mots in sorted(interieurs.items()):
        vus = Counter()
        for _, compte, _ in mots:
            vus.update(compte)
        garde = sorted(s for s, n in vus.items() if n >= 15)
        mots = [mot for mot in mots if all(s in garde for s in mot[1])]
        echelle = {page: 1.0 for page, _, _ in mots}
        for _ in range(3):
            table = moindres_carres(mots, garde, echelle)
            proches = [(p, c, largeur) for p, c, largeur in mots if abs(largeur - echelle[p] * somme(table, c)) < 60]
            table = moindres_carres(proches, garde, echelle)
            mesure, naturel = Counter(), Counter()
            for page, compte, largeur in mots:
                mesure[page] += largeur
                naturel[page] += somme(table, compte)
            echelle = {page: mesure[page] / naturel[page] for page in echelle}
        tables[scribe] = table
        for page, compte, largeur in mots:
            par_page[page].append((largeur, somme(table, compte)))
    commun = [paire for paires in par_page.values() for paire in paires]
    moyens = {}
    for page in pages:
        paires = par_page[page] if len(par_page[page]) >= 10 else commun
        moyens[page] = fmean(p[0] for p in paires), fmean(p[1] for p in paires)
    return tables, moyens


# --- L'étude ---

def une(page, ligne):
    """La largeur 1 pour tous les mots : sert à compter les lignes sans rien apprendre des largeurs."""
    return 1.0


class Etude:
    def __init__(self, racine, essais):
        self.essais = essais
        with gzip.open(racine / CARTE, 'rt', encoding='utf-8') as flux:
            carte = json.load(flux)[1]
        self.pages = placer(lire(racine / ZL), carte)
        self.it = {(ligne.page, ligne.numero): signes(ligne.mots[0]) for ligne in lire(racine / IT)}
        self.signes, self.mot_moyen = mesurer_signes(self.pages)
        self.unites = {page: lignes[0].feuille + (lignes[0].scribe,) for page, lignes in self.pages.items()}
        self.trier()

    def trier(self):
        """Range chaque ligne qui continue : lue, ou laissée de côté pour la première raison rencontrée."""
        self.suivies, self.mesurees, self.lues = [], [], []      # (page, rang de la ligne, blanc)
        self.comptes = {scribe: Counter() for scribe in SCRIBES}
        for page, lignes in self.pages.items():
            for i, ligne in enumerate(lignes):
                if not ligne.suite:
                    continue
                suivante = lignes[i + 1] if i + 1 < len(lignes) else None
                suivie = suivante is not None and suivante.numero == ligne.numero + 1 and suivante.scribe == ligne.scribe
                connu = suivie and self.naturelle(page, suivante) is not None
                blanc = self.blanc(page, i) if ligne.bout is not None and len(ligne.mots) >= 4 else None
                if suivie:
                    self.suivies.append((page, i))
                if suivie and blanc is not None:
                    self.mesurees.append((page, i, blanc))
                if ligne.bout is None:
                    motif = 'bout inconnu'
                elif len(ligne.mots) < 4:
                    motif = 'moins de 4 mots'
                elif not connu:
                    motif = 'premier mot de la suivante inconnu'
                elif blanc is None:
                    motif = 'bord inconnu, dépassé ou trop loin'
                else:
                    motif = 'lues'
                    self.lues.append((page, i, blanc))
                self.comptes[ligne.scribe].update(('en tout', motif))

    def blanc(self, page, i):
        """Le blanc au bout de la ligne i, en mots, ramené entre 0 et 0,5 ; None si la ligne est laissée de côté."""
        lignes, mot = self.pages[page], self.mot_moyen[page][0]
        voisines = [(abs(autre.hauteur - lignes[i].hauteur), j, autre.bout) for j, autre in enumerate(lignes)
                    if autre.suite and autre.bout is not None and j not in (i, i + 1)]
        bouts = [bout for _, _, bout in sorted(voisines)[:6]]
        if len(bouts) < 2:
            return None
        milieu = median(bouts)
        bouts = [bout for bout in bouts if abs(bout - milieu) <= mot / 2]
        if len(bouts) < 2:
            return None
        blanc = (fmean(bouts) - lignes[i].bout) / mot
        return min(max(blanc, 0.0), 0.5) if -0.5 <= blanc <= 2 else None

    # Quatre façons de mesurer le premier mot d'une ligne, en mots moyens de sa page. None : largeur inconnue.
    def naturelle(self, page, ligne, mot=None):
        table, mot = self.signes[ligne.scribe], ligne.signes[0] if mot is None else mot
        return somme(table, Counter(mot)) / self.mot_moyen[page][1] if mot and all(s in table for s in mot) else None

    def selon_it(self, page, ligne):
        mot = self.it.get((ligne.page, ligne.numero))
        return self.naturelle(page, ligne, mot) if mot else None

    def sans_ouverture(self, page, ligne):
        mot = ligne.signes[0]
        return self.naturelle(page, ligne, mot[1:] if len(mot) >= 3 and mot[0] in ('d', 'y', 's') else mot)

    def sur_photo(self, page, ligne):
        boite = ligne.boites.get(1)
        return (boite[2] - boite[0]) / self.mot_moyen[page][0] if boite else None

    def couples(self, largeur, decalage=1, lignes=None):
        """(page, blanc, largeur du premier mot situé `decalage` lignes plus bas). Seul endroit où les deux se rencontrent."""
        if self.essais and decalage == 1 and largeur is not une:
            raise SystemExit('ARRÊT : avec --essais, un blanc ne doit pas rencontrer le premier mot de la ligne suivante.')
        resultat = []
        for page, i, blanc in self.lues if lignes is None else lignes:
            j = i + decalage
            valeur = largeur(page, self.pages[page][j]) if 0 <= j < len(self.pages[page]) else None
            if valeur is not None:
                resultat.append((page, blanc, valeur))
        return resultat

    def place(self, page, i):
        """La place de la ligne dans son paragraphe. Une ligne à la fois première et avant-dernière est dite première."""
        if self.pages[page][i].ouvre:
            return 'première'
        return 'avant-dernière' if self.pages[page][i + 1].ferme else 'autre'

    def sommes(self, couples):
        """Pour chaque unité, les sommes xy, xx et yy des écarts aux moyennes de la page."""
        par_page = defaultdict(list)
        for page, x, y in couples:
            par_page[page].append((x, y))
        sommes = defaultdict(lambda: [0.0, 0.0, 0.0])
        for page, valeurs in par_page.items():
            mx, my = fmean(v[0] for v in valeurs), fmean(v[1] for v in valeurs)
            total = sommes[self.unites[page]]
            for x, y in valeurs:
                total[0] += (x - mx) * (y - my)
                total[1] += (x - mx) ** 2
                total[2] += (y - my) ** 2
        return dict(sommes), len(par_page)

    def lien(self, nom, couples):
        sommes, pages = self.sommes(couples)
        return {'lien': correlation(sommes.values()), 'lignes': len(couples), 'marge': Marge(nom, list(sommes.values()), TIRAGES),
                'pages': pages, 'unités': len(sommes)}

    def autres_lignes(self):
        return {f'{d:+d}': self.lien(f'ligne {d:+d}', self.couples(self.naturelle, d)) for d in AUTRES}


def correlation(sommes):
    xy, xx, yy = map(sum, zip(*sommes))
    return xy / math.sqrt(xx * yy) if xx > 0 and yy > 0 else 0.0


def reponse(bas, haut):
    if bas > 0:
        return 'oui'
    if haut < 0:
        return "non, et même l'inverse"
    return 'non' if haut < LIMITE else 'indécis'


class Marge:
    """Une marge tirée ici : ses deux bornes, et les deux intervalles où les bornes publiées doivent tomber."""
    def __init__(self, nom, sommes, tirages):
        alea, n, tires = random.Random(f'recompte 172, {nom}'), len(sommes), []
        for _ in range(tirages):
            xy = xx = yy = 0.0
            for a, b, c in alea.choices(sommes, k=n):
                xy += a
                xx += b
                yy += c
            tires.append(xy / math.sqrt(xx * yy) if xx > 0 and yy > 0 else 0.0)
        tires.sort()
        de_plus = 1 if tirages == TIRAGES_SANS else 0
        bas, basse, basses, hautes, haute, haut = (tires[int(p * tirages / 100)] for p in (
            1.5 - de_plus, 2.5, 3.5 + de_plus, 96.5 - de_plus, 97.5, 98.5 + de_plus))
        self.bornes, self.intervalles = (basse, haute), ((bas, basses), (hautes, haut))
        self.reponse = reponse(basse, haute)
        juste_sous = [x - 1e-9 for x in (0, LIMITE) if hautes <= x - 1e-9 <= haut]
        self.possibles = {reponse(x, y) for x in (bas, basses) for y in (hautes, haut, *juste_sous)}


class Reponse:
    """Une réponse ou un nombre de réponses, avec les valeurs que les intervalles des marges permettent aussi."""
    def __init__(self, valeur, possibles):
        self.valeur, self.possibles = valeur, possibles


# --- Les deux fichiers à refaire ---

def refaire_essais(etude):
    comptees = etude.couples(une)
    lues, premiers, suivants, moyenne = etude.lues, [], defaultdict(list), {}
    # Premiers mots seuls : toutes les lignes qui n'ouvrent pas un paragraphe. Leur moyenne sert de référence à chaque page.
    for page, lignes in etude.pages.items():
        largeurs = [w for w in (etude.naturelle(page, ligne) for ligne in lignes if not ligne.ouvre) if w is not None]
        premiers += largeurs
        moyenne[page] = fmean(largeurs) if largeurs else None
    # Largeur du mot suivant selon la place, sur toutes les lignes suivies : aucun blanc n'est lu ici.
    for page, i in etude.suivies:
        largeur = etude.naturelle(page, etude.pages[page][i + 1])
        if largeur is not None:
            suivants[etude.place(page, i)].append(largeur - moyenne[page])
    # Blancs seuls, sur les lignes lues.
    blancs = defaultdict(list)
    for page, i, blanc in lues:
        blancs[etude.place(page, i)].append(blanc)
    tous = [blanc for _, _, blanc in lues]
    # Lien dû aux seules moyennes par place : leur covariance sur les lignes lues, divisée par les deux écarts-types.
    poids = {p: len(blancs[p]) / len(lues) for p in blancs}
    blanc_moyen, mot_moyen = (sum(poids[p] * fmean(v[p]) for p in blancs) for v in (blancs, suivants))
    commun = sum(poids[p] * (fmean(blancs[p]) - blanc_moyen) * (fmean(suivants[p]) - mot_moyen) for p in blancs)
    return {
        'lignes': {'lues': len(comptees), 'pages': len({page for page, _, _ in comptees}),
                   'feuilles': len({etude.unites[page] for page, _, _ in comptees}), 'par scribe': etude.comptes},
        'blanc, en mots': {'en tout': pstdev(tous), 'par scribe': {
            s: pstdev(blanc for page, i, blanc in lues if etude.pages[page][i].scribe == s) for s in SCRIBES}},
        'premier mot, en mots': {'moyenne': fmean(premiers), 'écart-type': pstdev(premiers)},
        'place dans le paragraphe': {
            'par place': {p: {'lignes': len(blancs[p]), 'blanc': fmean(blancs[p]),
                              'premier mot de la ligne suivante, écart à la page': fmean(suivants[p])} for p in blancs},
            'lien que ces moyennes feraient à elles seules': commun / (pstdev(tous) * pstdev(sum(suivants.values(), [])))},
        'autres lignes': etude.autres_lignes(),
    }


def refaire_resultat(etude, publiee):
    lues, mesurees, page_de = etude.lues, etude.mesurees, etude.pages
    couples = etude.couples(etude.naturelle)
    mesure = etude.lien('mesure', couples)

    def garder(condition):
        return etude.couples(etude.naturelle, lignes=[(page, i, blanc) for page, i, blanc in lues if condition(page, i)])

    lectures = {f'scribe {s}': garder(lambda page, i: page_de[page][i].scribe == s) for s in SCRIBES}
    lectures['premier mot lu et coupé par IT'] = etude.couples(etude.selon_it, lignes=mesurees)
    lectures["premier mot sans son d, y ou s d'ouverture"] = etude.couples(etude.sans_ouverture)
    lectures['premier mot mesuré sur la photo'] = etude.couples(etude.sur_photo, lignes=mesurees)
    lectures['lignes qui ne finissent ni par m ni par g'] = garder(lambda page, i: page_de[page][i].signes[-1][-1] not in ('m', 'g'))
    lectures['sans la première ligne des paragraphes'] = garder(lambda page, i: not page_de[page][i].ouvre)
    lectures["sans l'avant-dernière ligne des paragraphes"] = garder(lambda page, i: not page_de[page][i + 1].ferme)

    par_page = defaultdict(list)
    for page, _, largeur in couples:
        par_page[page].append(largeur)
    selon = {}
    for nom, debut, fin in CLASSES:
        ecarts = [largeur - fmean(par_page[page]) for page, blanc, largeur in couples if debut <= blanc < fin]
        selon[nom] = {'lignes': len(ecarts), 'mot suivant': fmean(ecarts)}

    sommes, _ = etude.sommes(couples)
    liens, marges = [], []
    for unite in sommes:
        reste = [valeurs for autre, valeurs in sommes.items() if autre != unite]
        liens.append(correlation(reste))
        marges.append(Marge(f'sans {unite}', reste, TIRAGES_SANS))
    sures = sum(marge.possibles == {publiee} for marge in marges)
    permises = sum(publiee in marge.possibles for marge in marges)
    return {
        'mesure': mesure,
        'réponse': Reponse(mesure['marge'].reponse, mesure['marge'].possibles),
        'lectures en plus, sans effet sur la réponse': {nom: etude.lien(nom, valeurs) for nom, valeurs in lectures.items()},
        'autres lignes': etude.autres_lignes(),
        'selon le blanc': selon,
        'sans une feuille': {
            'feuilles': len(sommes), 'lien, du plus faible au plus fort': [min(liens), max(liens)],
            'même réponse': Reponse(sum(marge.reponse == publiee for marge in marges), range(sures, permises + 1))},
    }


# --- Comparaison ---

def ecrire(valeur):
    if isinstance(valeur, float):
        return f'{valeur:.4f}'
    if isinstance(valeur, (tuple, list)):
        return 'entre ' + ' et '.join(map(ecrire, valeur))
    return 'absent' if valeur is None else str(valeur)


def comparer(publie, refait, nom=''):
    """Rend une liste (nom, publié, refait, verdict), un élément par valeur. Verdict : 'égal', 'au bord' ou 'écart'."""
    if isinstance(refait, Marge):
        if not (isinstance(publie, list) and len(publie) == 2):
            return [(nom, publie, refait.bornes, 'écart')]
        return [(f'{nom}, borne {cote}', borne, intervalle, 'égal' if intervalle[0] <= borne <= intervalle[1] else 'écart')
                for cote, borne, intervalle in zip(('basse', 'haute'), publie, refait.intervalles)]
    if isinstance(refait, Reponse):
        verdict = 'égal' if publie == refait.valeur else 'au bord' if publie in refait.possibles else 'écart'
        return [(nom, publie, refait.valeur, verdict)]
    if isinstance(publie, dict) or isinstance(refait, dict):
        gauche, droite = (x if isinstance(x, dict) else {} for x in (publie, refait))
        return [ligne for cle in {**gauche, **droite} for ligne in comparer(gauche.get(cle), droite.get(cle), f'{nom} > {cle}' if nom else cle)]
    if isinstance(publie, list) and isinstance(refait, list) and len(publie) == len(refait):
        return [ligne for k, (a, b) in enumerate(zip(publie, refait), 1) for ligne in comparer(a, b, f'{nom} ({k})')]
    nombres = all(isinstance(x, (int, float)) for x in (publie, refait))
    egal = abs(publie - refait) <= TOLERANCE + 1e-12 if nombres else publie == refait
    return [(nom, publie, refait, 'égal' if egal else 'écart')]


def main():
    if sys.argv[1:] not in ([], ['--essais']):
        print('Usage : python3 -B recompte.py [--essais]. Rien n\'a été calculé.')
        return 2
    depart, essais = time.time(), sys.argv[1:] == ['--essais']
    fichier = ICI / ('ESSAIS.json' if essais else 'RESULTAT.json')
    if not fichier.exists():
        print(f'{fichier.name} manque à côté du programme : rien à comparer, rien n\'a été calculé.')
        return 2
    racine = Path(os.environ.get('DEPOT') or ICI.parents[1])
    absents = [nom for nom in (ZL, IT, CARTE) if not (racine / nom).exists()]
    if absents:
        print('Fichiers introuvables dans le dépôt : ' + ', '.join(absents) + '. Rien n\'a été comparé.')
        return 2
    publie = json.loads(fichier.read_text(encoding='utf-8'))
    etude = Etude(racine, essais)
    if essais:
        publie.pop('livres fabriqués', None)
        refait = refaire_essais(etude)
    else:
        refait = refaire_resultat(etude, publie.get('réponse'))

    print(f'{fichier.name}, valeurs retrouvées par groupe')
    toutes = []
    for groupe in {**publie, **refait}:
        valeurs = comparer(publie.get(groupe), refait.get(groupe), groupe)
        toutes += valeurs
        bonnes, bord = (sum(v[3] in permis for v in valeurs) for permis in (('égal', 'au bord'), ('au bord',)))
        print(f'  {groupe} : {bonnes} sur {len(valeurs)}' + (f', dont {bord} au bord' if bord else ''))
    if essais:
        print('  livres fabriqués : non refaits')
    ecarts = [v for v in toutes if v[3] == 'écart']
    for titre, verdict in (('Vrais écarts', 'écart'), ('Au bord', 'au bord')):
        liste = [v for v in toutes if v[3] == verdict]
        print(f'{titre} : {len(liste) or "aucun"}')
        for nom, a, b, _ in liste:
            print(f'  {nom} : publié {ecrire(a)}, refait {ecrire(b)}')
    print(f'Total : {len(toutes) - len(ecarts)} sur {len(toutes)}')
    if essais:
        print('Réponse de ce programme : non calculée')
    else:
        mesure = refait['mesure']
        print(f"Réponse de ce programme : {mesure['marge'].reponse}. Lien {mesure['lien']:.4f}, marge de "
              + ' à '.join(f'{x:.4f}' for x in mesure['marge'].bornes))
    print(f'Durée : {time.time() - depart:.0f} s')
    return 1 if ecarts else 0


if __name__ == '__main__':
    sys.exit(main())

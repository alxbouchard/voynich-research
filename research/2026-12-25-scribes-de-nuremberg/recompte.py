#!/usr/bin/env python3
"""Second programme de l'étude 169, écrit à part, sans rien importer du premier. Python 3.9 ou plus, bibliothèque standard.

  python3 -B recompte.py --voynich                                       les deux transcriptions du Voynich, comparées à ETALONNAGE.json
  python3 -B recompte.py --livres 2 LIVRE_2                              le livre 2 (dossier, ou labels.zip), comparé à ETALONNAGE.json
  python3 -B recompte.py --livres 3,4,5 labels.zip                       les livres fermés, comparés à RESULTAT.json

Deux comparaisons. D'abord les effets quand on apprend une seule fois, sur toutes les lignes : aucun hasard, les nombres doivent être égaux.
Ensuite les réponses, avec d'autres tirages au sort que ceux du premier programme : elles peuvent changer tout près d'une limite.
"""
import argparse, collections, difflib, itertools, json, math, multiprocessing, os, pathlib, random, re, statistics, unicodedata, zipfile
import xml.etree.ElementTree as ET

ICI = pathlib.Path(__file__).resolve().parent
DEPOT = pathlib.Path(os.environ.get('DEPOT') or ICI.parent.parent)
PONCTUATION, TROU = set('/.=-~$:;,|+Ɉ'), '…'
LETTRES_L = {'ſ': 's', 'ı': 'i', 'ȷ': 'j', 'ꝛ': 'r', 'ʒ': 'z', 'Ʒ': 'z'}
APPRIS, TIRAGES, TOURS, GRAINE = 2500, 10, 1000, 169
PLACES = ('ouvre', 'ferme', 'paragraphe', 'premiere')
MESURES = ['ordre', 'voisins', 'retour', 'favori_ouvre', 'favori_ferme', 'meme', 'favori_paragraphe', 'favori_premiere', 'ouvre', 'ferme',
           'paragraphe', 'premiere']
REGLES = {'1': 'ordre', '2': 'voisins', '4': 'favori_ouvre', '5': 'favori_ferme', '6': 'meme', '7': 'favori_paragraphe'}      # la 3 à part ; la 8 sans verdict

def nom(e):                      # nom de la balise, sans l'espace de noms
    return e.tag.rsplit('}', 1)[-1]

def marcher(e, lire_del=True, etat=(False, False, False), bloc=None):
    """Les caractères d'un élément : (caractère, biffé, ajouté, suppléé, bloc)."""
    t = nom(e)
    etat = (etat[0] or (t == 'del' and lire_del), etat[1] or t in ('add', 'note'), etat[2] or t == 'ex')
    bloc = e.get('type') if t == 'div' else bloc
    for c in (TROU if t == 'gap' else '') + (e.text or ''):
        yield (c,) + etat + (bloc,)
    for f in e:
        yield from marcher(f, lire_del, etat, bloc)
        for c in f.tail or '':
            yield (c,) + etat + (bloc,)

def mots_ecrits(caracteres):
    return [list(g) for blanc, g in itertools.groupby(caracteres, lambda c: c[0].isspace()) if not blanc]

def signes(mot):
    """Signes non biffés, lettre et diacritiques réunis (NFC) : [texte, biffé, ajouté, suppléé, bloc]."""
    out = []
    for c in mot:
        if out and unicodedata.combining(c[0]):
            out[-1][0] = unicodedata.normalize('NFC', out[-1][0] + c[0])
        else:
            out.append(list(c))
    return [s for s in out if not s[1]]

def mot_version(mot, version):
    """Les signes d'un mot écrit, dans la version S, V ou L."""
    out = []
    if version == 'L':
        nu = ''.join(c for s in signes(mot) for c in unicodedata.normalize('NFD', s[0]) if not unicodedata.combining(c)).lower()
        out = [LETTRES_L.get(c, c) for c in nu if c.isalpha() or c == TROU]
    for supplee, groupe in itertools.groupby(signes(mot) if version != 'L' else (), lambda s: s[3]):
        out += ['*'] if supplee else [s[0] for s in groupe if version == 'V' or s[0][0] not in PONCTUATION]
    return tuple(out)

def mots_version(ecrits, version):
    """Mots gardés d'une ligne. En V, un mot de ponctuation rejoint le mot précédent, ou le suivant s'il ouvre la ligne."""
    out, attente = [], ()
    for w in filter(None, (mot_version(m, version) for m in ecrits)):
        if any(s[0] not in PONCTUATION for s in w):
            out.append(attente + w)
            attente = ()
        elif out:
            out[-1] += w
        else:
            attente += w
    return out or ([attente] if attente else [])

def reduire(mot):
    r = ''.join(mot_version(mot, 'L'))
    for a, b in (('w', 'uu'), ('v', 'u'), ('j', 'i'), ('y', 'i'), ('cz', 'z')):
        r = r.replace(a, b)
    return r

def cle_vue(livre, image):
    """Deux pages en regard ont le même numéro d'image (_left, _right)."""
    return livre, re.sub(r'(_left|_right)?\.\w+$', '', image)

def lire_lettre(octets, livre, numero):
    """Toutes les lignes de la lettre, dans l'ordre du fichier, avec leur bloc, leur place et leur rôle."""
    lignes, normal = [], []
    for rang, el in enumerate(ET.fromstring(octets)):
        if nom(el) == 'div':
            normal += marcher(el, lire_del=False)
        for tl in (x for x in el.iter() if nom(el) == 'Page' and nom(x) == 'TextLine'):
            points = [tuple(map(float, p.split(','))) for f in tl if nom(f) == 'Baseline' for p in f.get('points', '').split()]
            ecrits, image = mots_ecrits(c for u in tl.iter() if nom(u) == 'Unicode' for c in marcher(u)), el.get('imageFilename', '')
            if points and ecrits:                                                        # sans tracé ni mot, pas de ligne
                lignes.append({
                    'lettre': (livre, numero), 'page': (livre, image), 'vue': cle_vue(livre, image), 'rang': rang, 'scribe': tl.get('writerID') or '',
                    'ecrits': ecrits, 'x0': min(x for x, _ in points), 'x1': max(x for x, _ in points), 'y': statistics.fmean(y for _, y in points)})
    a = [(r, i) for i, l in enumerate(lignes) for r in map(reduire, l['ecrits']) if r]
    b = [(r, m[0][4]) for m, r in ((m, reduire(m)) for m in mots_ecrits(normal)) if r]
    votes, precedent = [collections.Counter() for _ in lignes], None
    for i, j, n in difflib.SequenceMatcher(None, [x[0] for x in a], [x[0] for x in b], autojunk=False).get_matching_blocks():
        for k in range(n):
            votes[a[i + k][1]][str(b[j + k][1])] += 1
    for l, v in zip(lignes, votes):
        l['propre'] = min(v, key=lambda t: (-v[t], t)) if v else None
        l['bloc'] = precedent = l['propre'] or precedent
        l.update(corps=False, ouvre=False, suite=None)
    if not any(bloc == 'addressee' for _, bloc in b):                                    # titre, charte ou liste : pas une lettre
        return []
    placer(lignes)
    return lignes

def placer(lignes):
    """Marque les lignes de corps, celle qui ouvre la lettre et la suite de chacune."""
    debut = next((i for i, l in enumerate(lignes) if l['propre'] == 'content'), len(lignes))
    for _, page in itertools.groupby(lignes, lambda l: l['rang']):
        page = list(page)
        longue = max(l['x1'] - l['x0'] for l in page)
        larges = [l for l in page if l['x1'] - l['x0'] > 0.6 * longue]
        larges = [l for l in larges if l['bloc'] == 'content'] or larges
        g, d = (statistics.median(l[x] for l in larges or page) for x in ('x0', 'x1'))
        if d <= g:
            continue
        marge = [l for l in page if abs(l['x0'] - g) / (d - g) <= 0.10]
        marge = sorted(marge, key=lambda l: l['y'])
        fin = [(l['x1'] - g) / (d - g) for l in marge]
        ecart = [abs(q['y'] - p['y']) for p, q in zip(marge, marge[1:])]
        pleins = [e for e, p, q in zip(ecart, fin, fin[1:]) if p > 0.7 and q > 0.7]
        pas = statistics.median(pleins) if pleins else 0
        for i, l in enumerate(marge):
            insere = 0 < i < len(marge) - 1 and fin[i] < 0.40 and ecart[i] < 0.65 * pas and ecart[i - 1] < 1.4 * 0.65 * pas
            l['corps'] = l['bloc'] == 'content' and not insere
    corps = [i for i, l in enumerate(lignes) if l['corps'] and i >= debut]
    for i, l in enumerate(lignes):
        l['corps'], l['ouvre'] = i in corps, i in corps[:1]
    for i, j in zip(corps, corps[1:]):
        lignes[i]['suite'] = j if (lignes[i]['rang'], lignes[i]['scribe']) == (lignes[j]['rang'], lignes[j]['scribe']) else None

class Ligne:
    """Une ligne prête à compter. sur[i] : la jonction entre les mots i et i + 1 est sûre. suite : la ligne qui continue."""
    def __init__(self, lettre, page, vue, scribe, mots, sur, ouvre, net1, net2):
        mots = [(TROU,) if TROU in w else w for w in mots]                               # un mot douteux ne sert à rien
        self.lettre, self.page, self.vue, self.scribe, self.mots, self.sur = lettre, page, vue, scribe, mots, sur
        self.ouvre, self.net1, self.net2, self.suite = ouvre, net1 and mots[0][0] != TROU, net2 and mots[-1][-1] != TROU, None

def lignes_version(lettres, version):
    out = []
    for lettre in lettres:
        faites = {}
        for i, l in enumerate(lettre):
            mots = mots_version(l['ecrits'], version) if l['corps'] and l['scribe'].isdigit() else []
            if mots:
                net = [not any(c[1] or c[2] or c[0] == TROU for c in m) for m in l['ecrits']]
                faites[i] = Ligne(l['lettre'], l['page'], l['vue'], 'N' + l['scribe'], mots, [True] * len(mots), l['ouvre'], net[0], net[-1])
        for i, x in faites.items():
            x.suite = faites.get(lettre[i]['suite'])
        out += faites.values()
    return out

def lire_nuremberg(source, livres):
    if pathlib.Path(source).is_dir():
        fichiers = sorted((f for f in pathlib.Path(source).glob('*.xml') if f.stem.isdigit()), key=lambda f: int(f.stem))
        return [lire_lettre(f.read_bytes(), 0, int(f.stem)) for f in fichiers]
    with zipfile.ZipFile(source) as z:
        noms = [re.search(r'diplomatic-regularised/Band(\d+)/(\d+)\.xml$', n) for n in z.namelist()]
        noms = sorted((int(m.group(1)), int(m.group(2)), m.string) for m in noms if m and m.group(1) in livres)
        return [lire_lettre(z.read(n), livre, numero) for livre, numero, n in noms]

def lire_voynich(chemin):
    """Lignes P0 d'une transcription : un paragraphe tient lieu de lettre, une feuille pliée de vue."""
    out, avant, entete, main = [], None, {}, None
    for texte in chemin.read_text(encoding='utf-8').split('\n'):
        m = re.match(r'<(f\w+)>\s+<!(.*?)>', texte)
        if m:
            entete = dict(re.findall(r'\$(\w)=(\S)', m.group(2)), page=m.group(1))
            main = entete.get('H')
        m = re.match(r'<f\w+\.(\d+),(.)(\w\w)>\s*(.*)', texte)
        if not m:
            continue
        t = re.sub(r'<![^>]*>', '', m.group(4))
        main = (re.findall(r'<@H=(\w)>', t) or [main])[-1]
        if m.group(3) != 'P0':
            continue
        numero, meme_rang, ouvre, ferme = int(m.group(1)), m.group(2) == '=', '<%>' in t, '<$>' in t
        t = re.sub(r'<[^>]*>', '', re.sub(r'<[-~]>', '|', t))                          # un dessin sépare deux mots
        t = re.sub(r'\[([^:\[\]]*):[^\]]*\]', r'\1', t)                                  # première lecture
        t = re.sub(r"[{}']", '', re.sub(r'@\d+;', '?', t).replace('*', '?'))
        mots = [tuple(re.findall(r'c[tkpf]h|[cs]h|[a-z' + TROU + ']', w)) for w in re.split(r'[.,|]', t.replace('?', TROU))]
        x = Ligne(0, entete['page'], entete['Q'] + entete['B'], main, mots, [s == '.' for s in re.findall(r'[.,|]', t)], ouvre, not meme_rang, True)
        voisines = avant and (avant[0].page, avant[0].scribe) == (x.page, x.scribe) and not ouvre and not avant[2]
        if voisines and numero == avant[1] + 1 and not meme_rang:
            avant[0].suite = x
        x.lettre = (avant[0].lettre if avant else 0) + (not avant or avant[0].suite is not x)
        avant = (x, numero, ferme)
        out.append(x)
    return out

def entiers(mots):
    return [m for m in mots if TROU not in m]

def couples(l):
    """Couples de signes différents dans les mots d'une ligne, dans l'ordre écrit."""
    return [p for m in entiers(l.mots) for p in itertools.combinations(m, 2) if p[0] != p[1]]

def jonctions(l):
    """(dernier signe, premier signe du mot suivant, mot gauche, mot droit) dans une ligne."""
    return [(a[-1], b[0], (id(l), i), (id(l), i + 1)) for i, (a, b) in enumerate(zip(l.mots, l.mots[1:])) if l.sur[i] and TROU not in (a[-1], b[0])]

def releve(l, place):
    """Cas de la ligne à la place dite et cas de comparaison, chacun un ensemble de signes."""
    if place in ('ouvre', 'ferme'):
        bout, bon = (0, l.net1 and not l.ouvre) if place == 'ouvre' else (-1, l.net2 and l.suite is not None)
        return ([{l.mots[bout][bout]}], [{m[bout]} for m in l.mots[1:-1] if m[bout] != TROU]) if bon and len(l.mots) >= 3 else ([], [])
    cas = [set(m) for m in entiers(l.mots[1:])] if place == 'premiere' else [{l.mots[0][0]}] if l.net1 else []
    return (cas, []) if l.ouvre else ([], cas)

def apprendre(lignes):
    """Tables apprises : ordre des signes, jonctions, et pour chaque place les signes favoris et les notes."""
    js = [j for l in lignes for j in jonctions(l)]
    t = {'ordre': collections.Counter(p for l in lignes for p in couples(l)), 'ab': collections.Counter(j[:2] for j in js),
         'a': collections.Counter(j[0] for j in js), 'b': collections.Counter(j[1] for j in js), 'n': len(js), 'favoris': {}, 'notes': {}}
    for p in PLACES:
        ici, ailleurs = ([s for l in lignes for s in releve(l, p)[k]] for k in (0, 1))
        n, na = len(ici), len(ailleurs)
        ici, ailleurs = (collections.Counter(s for e in x for s in e) for x in (ici, ailleurs))
        t['favoris'][p] = {s for s, c in ici.items() if na and c >= 5 and c >= 0.005 * n and c / n >= 2 * (ailleurs[s] + 0.5) / na}
        m = {s: 4 * (ici[s] + ailleurs[s]) / (n + na) for s in set(ici) | set(ailleurs)}
        t['notes'][p] = {s: math.log2((ici[s] + x) / (n + 4)) - math.log2((ailleurs[s] + x) / (na + 4)) for s, x in m.items()}
    return t

def gagne(a, b):
    return 0.5 if abs(a - b) < 1e-9 else float(a > b)

def apparier(js):
    """Chaque jonction va avec la suivante de la page qui n'a aucun mot commun avec elle ; celles qu'on saute sont perdues."""
    i = 0
    while i < len(js):
        j = next((j for j in range(i + 1, len(js)) if not {js[i][2], js[i][3]} & {js[j][2], js[j][3]}), None)
        if j is None:
            return
        yield js[i], js[j]
        i = j + 1

def mesurer(lignes, t):
    """{mesure: {vue: [quatre sommes]}} pour les lignes d'un scribe."""
    c = {m: collections.defaultdict(quatre) for m in MESURES}
    pages, lettres, note = collections.OrderedDict(), collections.OrderedDict(), t['notes']

    def compter(mesure, vue, *valeurs):
        for i, v in enumerate(valeurs):
            c[mesure][vue][i] += v

    def lien(x, y):
        return math.log2((t['ab'][x, y] + 1) / (t['a'][x] * t['b'][y] / max(t['n'], 1) + 1))

    def moyenne(l):
        mots = [math.fsum(note['premiere'].get(s, 0) for s in set(m)) for m in entiers(l.mots[1:])]
        return statistics.fmean(mots) if mots else None

    for l in lignes:
        pages.setdefault(l.page, []).append(l)
        lettres.setdefault(l.lettre, []).append(l)
        for a, b in couples(l):
            compter('ordre', l.vue, gagne(t['ordre'][a, b], t['ordre'][b, a]), 1)
        for p in PLACES:
            ici, ailleurs = releve(l, p)
            compter('favori_' + p, l.vue, *(f(x) for x in (ici, ailleurs) for f in (lambda e: sum(bool(s & t['favoris'][p]) for s in e), len)))
            if p in ('ouvre', 'ferme') and ici and ailleurs:
                n = [note[p].get(s, 0) for e in ici + ailleurs for s in e]
                compter(p, l.vue, statistics.fmean(gagne(n[0], x) for x in n[1:]), 1)
    for liste in pages.values():
        dedans = [j for l in liste for j in jonctions(l)]
        retours = [(l.mots[-1][-1], l.suite.mots[0][0], (id(l), 'fin'), (id(l.suite), 'début')) for l in liste
                   if l.suite is not None and l.net2 and l.suite.net1]
        for cle, js in (('voisins', dedans), ('retour', retours)):
            for (a, b, _, _), (x, y, _, _) in apparier(js):
                compter(cle, liste[0].vue, gagne(lien(a, b) + lien(x, y), lien(a, y) + lien(x, b)), 1)
    for liste in lettres.values():
        memes(liste, compter)
        for l in liste:
            for p, valeur in (('paragraphe', lambda q: note['paragraphe'].get(q.mots[0][0], 0) if q.net1 else None), ('premiere', moyenne)) if l.ouvre else ():
                v, autres = valeur(l), [x for x in (valeur(q) for q in liste if not q.ouvre) if x is not None]
                if v is not None and autres:
                    compter(p, l.vue, statistics.fmean(gagne(v, x) for x in autres), 1)
    return c

def memes(liste, compter):
    """Règle 6 : lignes voisines ouvertes par le même signe, et leur nombre attendu si les lignes de chaque suite étaient dans un ordre au hasard."""
    suites = [[]]
    for l in (l for l in liste if l.net1 and not l.ouvre):
        if suites[-1] and suites[-1][-1].suite is not l:
            suites.append([])
        suites[-1].append(l)
    for s in suites:
        n, premiers = len(s), collections.Counter(l.mots[0][0] for l in s)
        for l, m in zip(s, s[1:]):
            compter('meme', l.vue, l.mots[0][0] == m.mots[0][0], sum(k * (k - 1) for k in premiers.values()) / (n * (n - 1)))

def quatre():
    return [0.0] * 4

def effets(c, poids=None):
    """Les effets, en points, à partir des sommes par vue (poids : nombre de fois où chaque vue est tirée)."""
    out = {}
    for m, vues in c.items():
        a, b, x, y = (sum((1 if poids is None else poids[v]) * s[i] for v, s in vues.items()) for i in range(4))
        if m.startswith('favori_'):
            out[m] = 100 * (a / b - x / y) if b and y else None
        else:
            out[m] = (100 * (1 - a / b) if m == 'meme' else 100 * a / b - 50) if b else None
    return out

def intervalles(c, rng):
    vues, tires = sorted({v for x in c.values() for v in x}, key=str), collections.defaultdict(list)
    for _ in range(TOURS if len(vues) >= 4 else 0):
        for m, x in effets(c, collections.Counter(rng.choices(vues, k=len(vues)))).items():
            tires[m] += [] if x is None else [x]
    return {m: [sorted(x)[int(q * (len(x) - 1) + 0.5)] for q in (0.025, 0.975)] for m, x in tires.items() if x}

def tirer(lignes, rng):
    """Des lettres entières au hasard, jusqu'à 2 500 lignes."""
    lettres, out = [list(g) for _, g in itertools.groupby(lignes, lambda l: l.lettre)], []
    rng.shuffle(lettres)
    while len(out) < APPRIS:
        out += lettres.pop()
    return out

LIGNES = {}

def cumuler(total, testees, autres, rng):
    """Ajoute les comptes des lignes essayées, moyenne de dix tirages d'apprentissage parmi les autres (ou d'un seul s'il y a peu de lignes)."""
    tours = TIRAGES if len(autres) > APPRIS else 1
    for _ in range(tours):
        for m, x in mesurer(testees, apprendre(tirer(autres, rng) if tours > 1 else autres)).items():
            for v, y in x.items():
                total[m][v] = [p + q / tours for p, q in zip(total[m][v], y)]

def juger_un(tache):
    """Un scribe : ses effets sans tirage, puis ses comptes moyens et leurs intervalles avec dix tirages d'apprentissage."""
    version, scribe = tache
    lignes = LIGNES[version]
    testees = [l for l in lignes if l.scribe == scribe]
    vues = {l.vue for l in testees}
    autres = [l for l in lignes if l.scribe != scribe and l.vue not in vues]
    if not testees or not autres:
        return tache, None
    rng, total = random.Random('%s-%s-%s' % (GRAINE, version, scribe)), {m: collections.defaultdict(quatre) for m in MESURES}
    cumuler(total, testees, autres, rng)
    return tache, (len(testees), effets(mesurer(testees, apprendre(autres))), effets(total), intervalles(total, rng), total)

def juger_seul(scribe):
    """Le même scribe, version S, jugé sur ses propres habitudes : on apprend sur une vue sur deux, dans l'ordre de leur nom, et on essaie sur l'autre."""
    lignes = [l for l in LIGNES['S'] if l.scribe == scribe]
    vues, rng, total = sorted({l.vue for l in lignes}), random.Random('%s-seul-%s' % (GRAINE, scribe)), {m: collections.defaultdict(quatre) for m in MESURES}
    for moitie in (set(vues[::2]), set(vues[1::2])) if len(vues) > 1 else ():
        cumuler(total, [l for l in lignes if l.vue in moitie], [l for l in lignes if l.vue not in moitie], rng)
    return scribe, intervalles(total, rng)

def reponse(regle, ic, limite):
    """METHODS.md, « Decision ». ic : intervalles d'un scribe ou du bureau ; limite : moitié de l'effet du scribe le moins marqué du Voynich."""
    def place(m, l):
        return 'absent' if m not in ic else 'dessus' if ic[m][0] > l else 'dessous' if ic[m][1] < l else 'à cheval'
    if REGLES.get(regle, 'retour') not in ic:                                            # moins de quatre vues
        return 'non mesurable'
    if regle == '3':
        if place('voisins', limite['2']) != 'dessus':
            return 'sans objet'
        return {'dessous': 'retrouvée', 'dessus': 'non retrouvée'}.get(place('retour', limite['2']), 'indécise')
    return {'dessus': 'retrouvée', 'dessous': 'non retrouvée'}.get(place(REGLES[regle], limite[regle]), 'indécise')

def conditions(ic, seuls, limite, seconde, premier):
    """METHODS.md, « Decision » : numéros des conditions qui manquent, pour chaque règle de 3 à 6. ic[version][scribe] : intervalles."""
    dit = {v: {s: {r: reponse(r, x, limite) for r in '1234567'} for s, x in S.items()} for v, S in ic.items()}
    S, out = dit['S'], {}
    for r in '3456':
        faux = {
            '1': S[premier][r] != 'non retrouvée' or S['bureau'][r] != 'non retrouvée' or any(x[r] == 'retrouvée' for x in S.values()),
            '2': r in '45' and any(reponse(r, x, limite) == 'retrouvée' for x in seuls.values()),
            '3': r == '4' and (ic['S']['bureau']['ouvre'][1] >= seconde or any('ouvre' in x and x['ouvre'][0] > seconde for x in seuls.values())),
            '4': any(dit[v][s][r] == 'retrouvée' for v in dit if v != 'S' for s in (premier, 'bureau')),
            '5': any(S['bureau'][k] != 'retrouvée' for k in '127')}
        out[r] = [n for n, f in faux.items() if f]
    return out

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--voynich', action='store_true')
    p.add_argument('--livres')
    p.add_argument('source', nargs='?')
    o = p.parse_args()
    etalon = json.loads((ICI / 'ETALONNAGE.json').read_text(encoding='utf-8'))
    limite = {r: x / 2 for r, x in etalon['repere'].items()}
    if o.voynich:
        LIGNES.update({n[:2]: lire_voynich(DEPOT / 'voynich_20261028' / 'data' / (n + '.txt')) for n in ('ZL3b-n', 'IT2a-n')})
        mains, premier = ['1', '2', '3'], etalon['voynich']
    elif o.source and o.livres:
        lettres = lire_nuremberg(o.source, o.livres.split(','))
        LIGNES.update({v: lignes_version(lettres, v) for v in 'SVL'})
        mains = sorted({l.scribe for l in LIGNES['S']})
        premier = etalon['livre_2'] if o.livres == '2' else json.loads((ICI / 'RESULTAT.json').read_text(encoding='utf-8'))
    else:
        raise SystemExit(__doc__)
    ecarts, accord, desaccord = [], 0, []
    with multiprocessing.get_context('fork').Pool() as pool:
        resultats = {t: r for t, r in pool.map(juger_un, [(v, m) for v in LIGNES for m in mains], chunksize=1) if r}
        for v in LIGNES:
            total = {m: collections.defaultdict(quatre) for m in MESURES}
            for (w, s), r in resultats.items():                                          # le bureau : les seuls scribes du premier programme
                for m, x in r[4].items() if w == v and s in premier['effets'][v] else ():
                    for vue, y in x.items():
                        total[m][vue] = [p + q for p, q in zip(total[m][vue], y)]
            if not o.voynich:
                resultats[v, 'bureau'] = (0, None, effets(total), intervalles(total, random.Random(GRAINE)), None)
        seuls = {} if o.voynich else dict(pool.map(juger_seul, [m for m in mains if m in premier['effets']['S']], chunksize=1))
    for (v, scribe), (n, sans, avec, ic, _) in sorted(resultats.items()):
        if scribe not in premier['effets'][v]:
            continue
        for m, x in (sans or {}).items():
            y = premier['effets'][v][scribe]['sans_tirage'].get(m.replace('_', ' '))
            assert (x is None) == (y is None), (v, scribe, m, x, y)
            ecarts += [] if x is None else [(abs(x - y), v, scribe, m)]
        for r in '1234567':
            a, b = reponse(r, ic, limite), premier['verdicts'][v][r][scribe]
            accord += a == b
            desaccord += [] if a == b else ['%s %s, règle %s : %s ici, %s dans le premier programme' % (v, scribe, r, a, b)]
        print('%-3s %-7s' % (v, scribe) + '  '.join('%s %.1f [%.1f ; %.1f]' % (m, avec[m], *ic[m]) for m in MESURES if avec[m] is not None and m in ic))
    print('\nEffets sans tirage : %d comparés, plus grand écart %.1e (%s)' % (len(ecarts), max(ecarts)[0], ' '.join(max(ecarts)[1:])))
    print('Réponses, avec d’autres tirages : %d pareilles, %d différentes' % (accord, len(desaccord)))
    for x in desaccord:
        print('  ' + x)
    if seuls:
        seconde = min(statistics.fmean(S[m]['mesures']['ouvre']['effet'] for S in etalon['voynich']['effets'].values()) for m in '123') / 2
        ic = {v: {s: x[3] for (w, s), x in resultats.items() if w == v and s in premier['effets'][v]} for v in LIGNES}
        ici = conditions(ic, seuls, limite, seconde, 'bureau' if o.livres == '2' else 'N9')
        la = {r: [x[0] for x in m] for r, m in premier['conclusions']['manque'].items()}
        print('Chaque scribe sur ses propres habitudes : ' + ' ; '.join('%s %s' % (s, ' '.join('%s [%.1f ; %.1f]' % (m, *x[m]) for m in (
            'favori_ouvre', 'ouvre', 'favori_ferme') if m in x)) for s, x in seuls.items()))
        for r in '3456':
            print('Règle %s, conditions qui manquent : %s ici, %s dans le premier programme' % (r, ' '.join(ici[r]) or 'aucune', ' '.join(la[r]) or 'aucune'))

if __name__ == '__main__':
    main()

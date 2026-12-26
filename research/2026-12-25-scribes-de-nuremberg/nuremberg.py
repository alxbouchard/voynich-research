#!/usr/bin/env python3
"""Lit les lettres de Nuremberg (version diplomatique) et les ramène à des lignes de mots faits de signes.

Bibliothèque standard seule, aucun réseau. Le texte vient de l'archive labels.zip (voir METHODS.md), jamais copiée dans le dépôt.
Le scribe « 9 » de l'archive s'appelle ici N9, pour ne pas le confondre avec ceux du Voynich.

Trois façons de noter le même texte :
  S  les signes que les éditeurs distinguent, sans la ponctuation ; une abréviation est un signe, noté *
  V  la même chose avec la ponctuation, collée au mot qui la précède
  L  les lettres rétablies : abréviations développées, minuscules, variantes de forme réunies
"""
import difflib, glob, html, os, re, statistics, unicodedata, zipfile
from collections import Counter, defaultdict

BALISE = re.compile(r"<(/?)([A-Za-z]+)([^>]*?)(/?)>")
FORMES = {"ſ": "s", "ı": "i", "ȷ": "j", "ꝛ": "r", "ʒ": "z", "Ʒ": "z"}
PONCTUATION = set("/.=-~$:;,|+Ɉ")
MARGE, COURTE, SERREE = 0.10, 0.40, 0.65      # tolérance à la marge, largeur d'un mot isolé, interligne d'un ajout


# ------------------------------------------------------------- du XML aux mots

def caracteres(u):
    """Suite de (caractère, raturé, ajouté, développé). Une lacune donne « … »."""
    pile, i = [], 0

    def etat(c):
        return c, "del" in pile, "add" in pile or "note" in pile, "ex" in pile
    for m in BALISE.finditer(u):
        for c in html.unescape(u[i:m.start()]):
            yield etat(c)
        i = m.end()
        ferme, nom, _, seule = m.groups()
        if nom == "gap":
            yield etat("…")
        elif ferme:
            if nom in pile:
                del pile[len(pile) - 1 - pile[::-1].index(nom)]
        elif not seule:
            pile.append(nom)
    for c in html.unescape(u[i:]):
        yield etat(c)


def mots_bruts(u):
    mots, w = [], []
    for x in caracteres(u):
        if not x[0].isspace():
            w.append(x)
        elif w:
            mots.append(w); w = []
    return mots + [w] if w else mots


def grappes(s):
    """Une lettre et ses marques suscrites font un seul signe."""
    r = []
    for c in unicodedata.normalize("NFC", s):
        if unicodedata.combining(c) and r:
            r[-1] += c
        else:
            r.append(c)
    return r


def signes(mot, version):
    """Signes d'un mot, sans ses lettres raturées."""
    if version == "L":
        s = "".join(c for c, d, _, _ in mot if not d)
        s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).lower()
        s = "".join(FORMES.get(c, c) for c in s)
        return tuple(c for c in s if c.isalpha() or c == "…")
    r, tas, developpe = [], "", False
    for c, d, _, e in mot:
        if d:
            continue
        if e:
            if not developpe:
                r += grappes(tas) + ["*"]; tas = ""
        else:
            tas += c
        developpe = e
    r += grappes(tas)
    return tuple(g for g in r if version == "V" or g[0] not in PONCTUATION)


def cle(mot):
    """Forme réduite, pour apparier la version diplomatique et la version normalisée."""
    s = "".join(signes(mot, "L"))
    for a, b in (("w", "uu"), ("v", "u"), ("j", "i"), ("y", "i"), ("cz", "z")):
        s = s.replace(a, b)
    return s


def blocs(normalisee):
    """Mots de la version normalisée, avec leur bloc : adresse, contenu, « de même », billet joint…"""
    r, bloc = [], None
    normalisee = re.sub(r"</?del\b[^>]*>", "", normalisee)     # une lettre annulée est barrée en entier, mais elle a été écrite
    for m in re.finditer(r'<div type="([^"]+)"[^>]*>|<ab\b[^>]*(?<!/)>(.*?)</ab>', normalisee, re.S):
        if m.group(1):
            bloc = m.group(1)
        else:
            r += [(cle(w), bloc) for w in mots_bruts(m.group(2)) if cle(w)]
    return r


def lettre(xml, livre, numero):
    """Lignes d'une lettre dans l'ordre du fichier : page, scribe, place, mots, bloc."""
    i = xml.find('<div type="regularised">')
    i = len(xml) if i < 0 else i
    lignes, page = [], None
    for m in re.finditer(r'<Page\b[^>]*imageFilename="([^"]*)"|<TextLine\b([^>]*)>(.*?)</TextLine>', xml[:i], re.S):
        if m.group(3) is None:
            page = "%s %s" % (livre, os.path.splitext(m.group(1))[0]); continue
        u = re.search(r"<Unicode>(.*?)</Unicode>", m.group(3), re.S)
        b = re.search(r'<Baseline points="([^"]*)"', m.group(3))
        mots = mots_bruts(u.group(1)) if u else []
        xy = [(float(x), float(y)) for x, y in re.findall(r"(-?[\d.]+),(-?[\d.]+)", b.group(1))] if b else []
        if not mots or not xy:
            continue
        s = re.search(r'writerID="([^"]*)"', m.group(2))
        lignes.append(dict(livre=livre, lettre=numero, page=page, vue=re.sub(r"_(left|right)$", "", page), main=s.group(1) if s else "?",
                           x0=min(x for x, _ in xy), x1=max(x for x, _ in xy), y=sum(y for _, y in xy) / len(xy), bruts=mots))
    A = [(k, cle(w)) for k, L in enumerate(lignes) for w in L["bruts"] if cle(w)]
    B = blocs(xml[i:])
    vote = [Counter() for _ in lignes]
    for x in difflib.SequenceMatcher(None, [c for _, c in A], [c for c, _ in B], autojunk=False).get_matching_blocks():
        for j in range(x.size):
            vote[A[x.a + j][0]][B[x.b + j][1]] += 1
    for L, v in zip(lignes, vote):
        L["bloc"] = max(sorted(v), key=v.get) if v else None
        L["adresse"] = any(b == "addressee" for _, b in B)
    return lignes


def fichiers(source, livres):
    """(texte XML, livre, numéro) de chaque lettre. source : dossier d'un livre déjà extrait, ou archive ZIP."""
    num = lambda n: int(re.search(r"(\d+)\.xml$", n).group(1))
    if os.path.isdir(source):
        for n in sorted(glob.glob(os.path.join(source, "*.xml")), key=num):
            with open(n, encoding="utf-8") as f:
                yield f.read(), str(livres[0]), num(n)
        return
    with zipfile.ZipFile(source) as z:
        for b in livres:
            for n in sorted((n for n in z.namelist() if re.search(r"diplomatic-regularised/Band%s/\d+\.xml$" % b, n)), key=num):
                yield z.read(n).decode("utf-8"), str(b), num(n)


def une(a):
    return lettre(*a)


def lire(source, livres, carte=map):
    """Toutes les lettres. carte : map, ou la méthode map d'un groupe de processus."""
    return list(carte(une, fichiers(source, livres)))


# ------------------------------------------------- les lignes ordinaires du corps

def corps(T):
    """Lignes du corps de la lettre : elles partent de la marge, appartiennent au contenu et ne sont pas glissées entre deux autres."""
    connu = None
    for i, L in enumerate(T):
        connu = L["bloc"] or connu
        L["i"], L["bloc2"], L["role"] = i, connu, "autre"
    premier = next((L["i"] for L in T if L["bloc"] == "content"), None)
    if premier is None:
        return []
    pages = defaultdict(list)
    for L in T:
        pages[L["page"]].append(L)
    for P in pages.values():
        large = 0.6 * max(L["x1"] - L["x0"] for L in P)
        G = [L for L in P if L["x1"] - L["x0"] >= large]
        G = [L for L in G if L["bloc2"] == "content"] or G
        g, d = statistics.median(L["x0"] for L in G), statistics.median(L["x1"] for L in G)
        for L in P:
            L["gauche"], L["droite"] = (L["x0"] - g) / ((d - g) or 1), (L["x1"] - g) / ((d - g) or 1)
        M = sorted((L for L in P if abs(L["gauche"]) <= MARGE), key=lambda L: L["y"])
        pas = [b["y"] - a["y"] for a, b in zip(M, M[1:]) if a["droite"] > .7 and b["droite"] > .7]
        pas = statistics.median(pas) if pas else 0
        for a, L, b in zip([None] + M, M, M[1:] + [None]):
            glisse = a and b and L["droite"] < COURTE and b["y"] - L["y"] < SERREE * pas and L["y"] - a["y"] < 1.4 * SERREE * pas
            if L["i"] >= premier and L["bloc2"] == "content" and not glisse:
                L["role"] = "corps"
    return [L for L in T if L["role"] == "corps"]


def net(mot):
    """Mot ni raturé, ni ajouté, ni lacunaire."""
    return not any(d or a or c == "…" for c, d, a, _ in mot)


def lignes(textes, version):
    """Forme commune à tous les textes comparés (voir epreuve.py)."""
    r = []
    for T in textes:
        if not T or not T[0]["adresse"]:      # titre, charte ou liste : pas une lettre
            continue
        C, avant = corps(T), None
        for k, L in enumerate(C):
            mots = []
            for w in L["bruts"]:
                s = signes(w, version)
                if s and mots and version == "V" and (all(c[0] in PONCTUATION for c in s) or all(c[0] in PONCTUATION for c in mots[-1])):
                    mots[-1] += s
                elif s:
                    mots.append(s)
            if not mots or not L["main"].isdigit():      # ligne vide dans cette version, ou signée par plusieurs scribes
                avant = None; continue
            mots = [None if "…" in w else w for w in mots]
            X = dict(unite=L["vue"], page=L["page"], main="N" + L["main"], par=(L["livre"], L["lettre"]), debut=k == 0, fin=k == len(C) - 1,
                     net0=net(L["bruts"][0]), net1=net(L["bruts"][-1]), mots=mots, sur=[True] * (len(mots) - 1), suite=False, retour=False)
            if avant is not None and (avant["page"], avant["main"]) == (X["page"], X["main"]):
                X["suite"] = avant["retour"] = True
            r.append(X); avant = X
    return r

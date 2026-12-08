"""Lecture des transcriptions IVTFF et découpage des mots en un ou deux morceaux.

Aucune valeur phonétique n'est attribuée ici.
"""
import collections
import math
import random
import re

LETTRES = "abcdefghilmnopqrstuxyz"  # 22 lettres : j->i, k->c, v->u, w->uu


def normaliser(texte):
    import unicodedata
    t = unicodedata.normalize("NFD", texte.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = t.replace("æ", "ae").replace("œ", "oe").replace("ß", "ss")
    t = t.replace("w", "uu").replace("j", "i").replace("k", "c").replace("v", "u")
    return "".join(c for c in t if c in LETTRES)


def lire_ivtff(chemin, virgule_espace=True):
    """Retourne une liste de pages : dict(folio, langue, lignes=[[mots]]).

    Seules les lignes de prose (type de locus commençant par P) sont gardées.
    Un mot contenant un signe illisible ou rare est remplacé par None.
    """
    pages = []
    page = None
    for brut in open(chemin, encoding="latin-1"):
        ligne = brut.rstrip("\n")
        if ligne.startswith("#") or not ligne.startswith("<"):
            continue
        m = re.match(r"<(f\w+)>\s+<!(.*)>", ligne)
        if m:
            lang = re.search(r"\$L=(\w)", m.group(2))
            page = dict(folio=m.group(1), langue=lang.group(1) if lang else "?", lignes=[])
            pages.append(page)
            continue
        m = re.match(r"<(f\w+)\.(\d+\w*),([^>]*)>\s*(.*)", ligne)
        if not m or page is None:
            continue
        if not m.group(3)[1:2] == "P":
            continue
        t = m.group(4)
        t = re.sub(r"<![^>]*>", "", t)           # commentaires
        t = re.sub(r"<[^>]*>", " ", t)            # marques de paragraphe, dessins
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)  # variantes : première lecture
        t = t.replace("{", "").replace("}", "")
        t = re.sub(r"@\d+;?", "?", t)
        t = t.replace(",", " " if virgule_espace else "")
        t = re.sub(r"[.\s]+", " ", t).strip()
        mots = []
        for w in t.split(" "):
            w = w.replace("!", "").replace("%", "")
            if not w:
                continue
            mots.append(w if re.fullmatch(r"[a-z]+", w) else None)
        if mots:
            page["lignes"].append(mots)
    return [p for p in pages if p["lignes"]]


def decouper(compte, passes=12, graine=1, bits_par_signe=4.3):
    """Découpage glouton à longueur de description minimale.

    compte : Counter mot -> occurrences. Retourne dict mot -> (prefixe, suffixe)
    ou (mot, None) pour un mot gardé entier.
    """
    rnd = random.Random(graine)
    U = collections.Counter(); P = collections.Counter(); S = collections.Counter()
    ana = {}
    # Départ : coupe la plus partagée entre types, pour sortir du minimum « tout entier ».
    tp = collections.Counter(); ts = collections.Counter()
    for w in compte:
        for i in range(1, len(w)):
            tp[w[:i]] += 1; ts[w[i:]] += 1
    NB = 0
    for w, n in compte.items():
        if len(w) < 2:
            ana[w] = (w, None); U[w] += n; continue
        i = max(range(1, len(w)), key=lambda i: math.log(tp[w[:i]]) + math.log(ts[w[i:]]))
        ana[w] = (w[:i], w[i:]); P[w[:i]] += n; S[w[i:]] += n; NB += n
    NU = sum(U.values())
    mots = sorted(compte)

    def cout(c, N, n, typ):
        neuf = (len(typ) + 1) * bits_par_signe if c == 0 else 0.0
        return neuf - n * math.log2((c + n) / (N + n))

    for _ in range(passes):
        rnd.shuffle(mots)
        chg = 0
        for w in mots:
            n = compte[w]
            a = ana[w]
            if a[1] is None:
                U[w] -= n; NU -= n
                if U[w] == 0: del U[w]
            else:
                P[a[0]] -= n; S[a[1]] -= n; NB -= n
                if P[a[0]] == 0: del P[a[0]]
                if S[a[1]] == 0: del S[a[1]]
            tot = NU + NB + n
            piU = (NU + n + 1) / (tot + 2); piB = (NB + n + 1) / (tot + 2)
            best = (cout(U.get(w, 0), NU, n, w) - n * math.log2((NU + n + 1) / (tot + 2)), (w, None))
            for i in range(1, len(w)):
                p, s = w[:i], w[i:]
                c = (cout(P.get(p, 0), NB, n, p) + cout(S.get(s, 0), NB, n, s)
                     - n * math.log2((NB + n + 1) / (tot + 2)))
                if c < best[0]:
                    best = (c, (p, s))
            b = best[1]
            if b != a: chg += 1
            ana[w] = b
            if b[1] is None:
                U[w] += n; NU += n
            else:
                P[b[0]] += n; S[b[1]] += n; NB += n
        if chg == 0:
            break
    return ana

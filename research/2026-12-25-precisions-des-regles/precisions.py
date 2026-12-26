#!/usr/bin/env python3
"""Exceptions et précisions ajoutées le 25 décembre 2026 à la page « Les règles des scribes ».

Tout est compté après coup, sur des pages déjà connues. Bibliothèque standard seule, aucun réseau, rien n'est modifié.

    python3 -B precisions.py              écrit PRECISIONS.json à côté du programme
    python3 -B precisions.py --verifier   recalcule et compare avec PRECISIONS.json
"""
import json, os, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(ICI), "2026-12-22-regles-des-scribes"))
import regles as R          # noqa: E402
import comparer as C        # noqa: E402

SORTIE = os.path.join(ICI, "PRECISIONS.json")
HAUT = {"k": "k", "ckh": "k", "t": "t", "cth": "t", "p": "p", "cph": "p", "f": "f", "cfh": "f"}    # les grandes lettres
MG = {"m", "g"}
GENRES = {"avec un e": lambda w: "e" in w,
          "en ly ou ry": lambda w: w[-1] == "y" and w[-2:-1] in (("l",), ("r",)),
          "en ey": lambda w: w[-2:] == ("e", "y"),
          "en dy": lambda w: w[-2:] == ("d", "y"),
          "autre y": lambda w: w[-1] == "y" and w[-2:-1] not in (("e",), ("d",)),
          "en ain, aiin": lambda w: w[-2:] == ("i", "n")}
TEXTES = range(3001, 3007)          # tirages du procédé de copie, pour chacun des deux groupes


def net(w):
    return not R.DOUTEUX & set(w)


def hautes(w):
    return [k for k, s in enumerate(w) if s in HAUT]


def marge(par_feuille, calcul):
    """Valeur, puis bornes à 95 % quand on retire au sort des feuilles pliées entières."""
    if not par_feuille:
        return None
    v = calcul([sum(x) for x in zip(*par_feuille.values())])
    b = R.intervalle(par_feuille, calcul, R.GRAINE)
    return None if v is None else [round(x, 3) for x in [v] + (b or [])]


# ------------------------------------------------------------ règle 2 : sh appelle q

def q_ensuite(lignes):
    """Mots suivants en q, selon la fin et le début du mot d'avant : [cas, sur]. Espaces sûrs, comme à la règle 2."""
    d = defaultdict(lambda: [0, 0])
    for L in lignes:
        for w, b, s in zip(L["mots"], L["mots"][1:], L["seps"]):
            if s == "." and len(w) > 1 and net(w) and net(b):
                x = d["fin en y" if w[-1] == "y" else "autre fin", w[0] if w[0] in ("sh", "ch") else "autre"]
                x[0] += b[0] == "q"; x[1] += 1
    return {f"{a}, début {b}": d[a, b] for a in ("fin en y", "autre fin") for b in ("sh", "ch", "autre")}


def sh_contre_ch(lignes, meme):
    """Deux mots qui ne diffèrent que par leur premier signe, sh ou ch (shey, chey) : le suivant est-il en q ?
    On ne compare que des mots de la même page, ou de la même feuille et du même tiers de ligne. Ni premier ni dernier mot."""
    cases, d = defaultdict(lambda: [0, 0, 0, 0]), defaultdict(lambda: [0.0, 0.0, 0.0])
    for L in lignes:
        n = len(L["mots"])
        for i in range(1, n - 2):
            w, b = L["mots"][i], L["mots"][i + 1]
            if L["seps"][i] == "." and len(w) > 1 and w[0] in ("sh", "ch") and net(w) and net(b):
                x = cases[L["feuille"], L["page"] if meme == "page" else 3 * i // n, w[1:]]
                k = 0 if w[0] == "sh" else 2
                x[k] += b[0] == "q"; x[k + 1] += 1
    for (feuille, _, _), (a, n, b, m) in cases.items():
        if n and m:
            p, x = n * m / (n + m), d[feuille]
            x[0] += p * a / n; x[1] += p * b / m; x[2] += p
    return {"q après sh": marge(d, lambda t: 100 * t[0] / t[2] if t[2] else None),
            "q après ch": marge(d, lambda t: 100 * t[1] / t[2] if t[2] else None),
            "écart": marge(d, lambda t: 100 * (t[0] - t[1]) / t[2] if t[2] else None)}


# ------------------------------------------------------------ règle 3 : k ou t par-dessus un mot

def meme_grande_lettre(lignes, saut):
    """Deux mots à k ou t, voisins (saut 1) ou séparés par un mot sans grande lettre (saut 2) : portent-ils la même ?
    Hasard, calculé sans tirage : on rebat k et t entre mots de même page, même place et même genre. Mots différents, lettre à part."""
    mots, couples, d = [], [], defaultdict(lambda: [0, 0.0, 0])
    for L in lignes:
        if L["debut"]:
            continue
        n, rang = len(L["mots"]), []
        for i, w in enumerate(L["mots"]):
            h = hautes(w)
            if not net(w) or len(h) > 1 or (h and HAUT[w[h[0]]] not in "kt"):
                rang.append("autre")
            elif not h:
                rang.append("sans")
            else:
                k = h[0]
                place = i if i < 2 else "fin" if i == n - 1 else ("quart", 4 * i // n)
                rang.append(len(mots))
                mots.append((L["feuille"], (L["page"], place, w[0] == "q", len(w[k]) > 1), HAUT[w[k]] == "t", w[:k] + ("#",) + w[k + 1:]))
        for i in range(n - saut):
            a, b = rang[i], rang[i + saut]
            if type(a) is int and type(b) is int and mots[a][3] != mots[b][3] and (saut == 1 or rang[i + 1] == "sans"):
                couples.append((a, b))
    t, n = Counter(), Counter()
    for _, g, est_t, _ in mots:
        t[g] += est_t; n[g] += 1
    for a, b in couples:
        (f, g, x, _), (_, h, y, _) = mots[a], mots[b]
        if g == h:
            p = (t[g] * (t[g] - 1) + (n[g] - t[g]) * (n[g] - t[g] - 1)) / (n[g] * (n[g] - 1))
        else:
            p = (t[g] * t[h] + (n[g] - t[g]) * (n[h] - t[h])) / (n[g] * n[h])
        d[f][0] += x == y; d[f][1] += p; d[f][2] += 1
    return {"couples": len(couples), "même lettre": marge(d, lambda s: 100 * s[0] / s[2] if s[2] else None),
            "de plus que le hasard": marge(d, lambda s: 100 * (s[0] - s[1]) / s[2] if s[2] else None)}


# ------------------------------------------------------------ règles 4 et 5 : la place le long de la ligne

def le_long(lignes, quoi):
    """sh (face à ch) ou t (face à k) : [cas, sur] par cinquième de ligne, puis pente du début au bout, en points sur cent,
    entre mots de la même feuille qui ne diffèrent que par ce signe. Lignes sans dessin, six mots ou plus, hors première ligne
    de paragraphe. Ni premier ni dernier mot."""
    cinq, cases, d = [[0, 0] for _ in range(5)], defaultdict(lambda: [0, 0, 0.0, 0.0, 0.0]), defaultdict(lambda: [0.0, 0.0])
    for L in lignes:
        n = len(L["mots"])
        if L["debut"] or not (L["debut_net"] and L["fin_nette"]) or n < 6 or "|" in L["seps"]:
            continue
        for i in range(1, n - 1):
            w = L["mots"][i]
            h = hautes(w)
            if not net(w) or len(w) < 2:
                continue
            if quoi == "sh" and w[0] in ("sh", "ch"):
                oui, reste = w[0] == "sh", w[1:]
            elif quoi == "t" and len(h) == 1 and HAUT[w[h[0]]] in "kt":
                k = h[0]
                oui, reste = HAUT[w[k]] == "t", w[:k] + ("#" * len(w[k]),) + w[k + 1:]
            else:
                continue
            x = i / (n - 1)
            c = cinq[min(4, int(5 * x))]
            c[0] += oui; c[1] += 1
            s = cases[L["feuille"], reste]
            s[0] += 1; s[1] += oui; s[2] += x; s[3] += x * oui; s[4] += x * x
    for (feuille, _), (n, y, x, xy, xx) in cases.items():       # moindres carrés, un niveau propre à chaque reste de mot
        d[feuille][0] += xy - y * x / n; d[feuille][1] += xx - x * x / n
    return {"par cinquième": cinq, "du début au bout, même reste": marge(d, lambda t: 100 * t[0] / t[1] if t[1] else None)}


# ------------------------------------------------------------ règle 5 : ce qui change encore au bout de la ligne

def derniers_mots(lignes, genre, cloture):
    """Derniers mots de ce genre : [vus, attendus], puis le rapport. Attendus : leur part à l'intérieur des lignes de la même page.
    Lignes de quatre mots ou plus, non arrêtées par un dessin : celles qui continuent, ou celles qui ferment un paragraphe."""
    bon, page, d = GENRES[genre], defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0.0])
    for L in lignes:
        if len(L["mots"]) > 3:
            for w in filter(net, L["mots"][1:-1]):
                page[L["page"]][0] += bon(w); page[L["page"]][1] += 1
    for L in lignes:
        w = L["mots"][-1]
        if len(L["mots"]) > 3 and L["seps"][-1] != "|" and net(w) and page[L["page"]][1]:
            if L["fin"] if cloture else L["retour"] and L["fin_nette"]:
                a, b = page[L["page"]]
                d[L["feuille"]][0] += bon(w); d[L["feuille"]][1] += a / b
    return {"vus": sum(x[0] for x in d.values()), "attendus": round(sum(x[1] for x in d.values()), 2),
            "rapport": marge(d, lambda t: t[0] / t[1] if t[1] else None)}


# ------------------------------------------------------------ règle 7 : le haut de la page et le mot d'ouverture

def haut_de_page(lignes):
    """La première ligne de la page s'ouvre-t-elle par une grande lettre ? Attendu si les pages coupaient un texte suivi n'importe où :
    la part des autres lignes de la page. Pages d'au moins quatre lignes, tous scribes."""
    pages, r = defaultdict(list), {"toutes": [0, 0, 0.0], "dernier cahier": [0, 0, 0.0]}
    for L in lignes:
        pages[L["page"]].append((L["mots"][0][0] in HAUT, L["feuille"][0]))
    for p in pages.values():
        if len(p) > 3:
            for k in ("toutes", "dernier cahier"):
                if k == "toutes" or p[0][1] == "T":
                    r[k][0] += p[0][0]; r[k][1] += 1; r[k][2] += sum(x for x, _ in p[1:]) / (len(p) - 1)
    return {k: {"cas": a, "sur": n, "attendus": round(e, 2)} for k, (a, n, e) in r.items()}


def mot_d_ouverture(lignes):
    """Mot qui ouvre un paragraphe par une grande lettre : en contient-il une autre ? Attendus, d'après les mots de l'intérieur des
    autres lignes : grande lettre ajoutée à l'aveugle devant un mot, ou mise à l'aveugle à la place de son premier signe."""
    a = n = avec = apres = deux = tous = 0
    for L in lignes:
        w = L["mots"][0]
        if L["debut"]:
            if net(w) and w[0] in HAUT and len(w) > 1:
                n += 1; a += len(hautes(w)) > 1
            continue
        for w in filter(net, L["mots"][1:-1]):
            tous += 1; avec += bool(hautes(w)); apres += bool(hautes(w[1:])); deux += len(hautes(w)) > 1
    return {"cas": a, "sur": n, "ajout à l'aveugle, %": round(100 * avec / tous, 2), "remplacement à l'aveugle, %": round(100 * apres / tous, 2),
            "mots ordinaires à deux grandes lettres, %": round(100 * deux / tous, 3)}


# ------------------------------------------------------------ règle 9 : les fins de paragraphe du bas des pages

def cloture_mg(lignes):
    """Dernier mot en m ou g : [cas, sur] pour les lignes qui continuent, les fins de paragraphe dans la page, et celles du bas de la page."""
    d = {k: [0, 0] for k in ("suite", "dans la page", "bas de page")}
    for L in lignes:
        z = L["mots"][-1][-1]
        if L["fin_nette"] and z not in R.DOUTEUX and (L["retour"] or L["fin"]):
            x = d["suite" if L["retour"] else "bas de page" if L["bas"] else "dans la page"]
            x[0] += z in MG; x[1] += 1
    return d


# ------------------------------------------------------------ répétitions

def meme_rang(lignes, limite):
    """Même mot au même rang de la ligne suivante, pages B : [vus, attendus si les mots de la page étaient rebattus]."""
    pages, vus, att = defaultdict(list), 0, 0.0
    for L in lignes:
        if L["langue"] == "B":
            pages[L["page"]].append(L["mots"])
    for p in pages.values():
        c = Counter(w for l in p for w in l)
        n = sum(c.values())
        for l, m in zip(p, p[1:]):
            for a, b in list(zip(l, m))[:limite]:
                if net(a) and net(b):
                    vus += a == b; att += (c[a] - 1) / (n - 1)
    return [vus, round(att, 2)]


def deux_fois(lignes):
    """Même mot deux fois de suite : vus, attendus si l'on rebat les mots de la ligne, puis ceux de la page."""
    vus, ligne, page = 0, 0.0, defaultdict(lambda: [Counter(), 0])
    for L in lignes:
        if L["main"] in tuple("123") and len(L["mots"]) > 1:
            m = L["mots"]
            vus += sum(a == b and net(a) for a, b in zip(m, m[1:]))
            ligne += sum(k * (k - 1) for w, k in Counter(m).items() if net(w)) / len(m)
            page[L["page"]][0].update(m); page[L["page"]][1] += len(m) - 1
    att = 0.0
    for c, couples in page.values():
        n = sum(c.values())
        att += couples * sum(k * (k - 1) for w, k in c.items() if net(w)) / (n * (n - 1))
    return {"vus": vus, "attendus dans la ligne": round(ligne, 2), "attendus dans la page": round(att, 2)}


# ------------------------------------------------------------ calcul

def commun(l):
    """Mesures faites aussi sur les textes du procédé de copie."""
    return {"sh contre ch, même page": sh_contre_ch(l, "page"), "sh contre ch, même tiers de ligne": sh_contre_ch(l, "place"),
            "même grande lettre au mot voisin": meme_grande_lettre(l, 1), "même grande lettre par-dessus un mot": meme_grande_lettre(l, 2),
            "sh le long de la ligne": le_long(l, "sh"), "t le long de la ligne": le_long(l, "t"), "mot d'ouverture": mot_d_ouverture(l)}


def mesurer(tache):
    texte, qui = tache
    if texte == "procédé de copie":
        l = []
        for g in TEXTES:                                   # chaque tirage garde ses pages à part
            for L in C.procede(qui, g):
                L["page"] = (g, L["page"]); l.append(L)
        return tache, commun(l)
    l = R.lire(texte)
    if qui == "tous":
        return tache, {"haut de page": haut_de_page(l), "même mot deux fois de suite": deux_fois(l),
                       "même mot au même rang, cinq premiers mots": meme_rang(l, 5), "même mot au même rang, toute la ligne": meme_rang(l, None)}
    for L, M in zip(l, l[1:] + [{"page": None}]):          # avant de trier par scribe : f115r a deux mains
        L["bas"] = L["page"] != M["page"]
    l = [L for L in l if L["main"] == qui]
    r = {"mot suivant en q": q_ensuite(l), "fin en m ou g": cloture_mg(l), **commun(l)}
    for g in GENRES:
        r[f"dernier mot {g}"] = {"bout de ligne": derniers_mots(l, g, False), "fin de paragraphe": derniers_mots(l, g, True)}
    return tache, r


def main():
    taches = [(t, q) for t in ("ZL", "IT") for q in ("1", "2", "3", "tous")] + [("procédé de copie", g) for g in "AB"]
    r = defaultdict(dict)
    with Pool(min(4, os.cpu_count() or 1)) as p:
        for (t, q), v in p.imap(mesurer, taches):
            r[t][q] = v
    texte = json.dumps(r, ensure_ascii=False, indent=1) + "\n"
    if "--verifier" in sys.argv:
        with open(SORTIE, encoding="utf-8") as f:
            sys.exit(0 if f.read() == texte and not print("PRECISIONS.json : identique") else "PRECISIONS.json : différent")
    with open(SORTIE, "w", encoding="utf-8") as f:
        f.write(texte)


if __name__ == "__main__":
    main()

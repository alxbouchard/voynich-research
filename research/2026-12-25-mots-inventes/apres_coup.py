#!/usr/bin/env python3
"""Étude 177, après coup : ces calculs ont été choisis APRÈS avoir vu la réponse. Ils cherchent à la casser et à la comprendre. Ils ne prouvent rien.

    python3 -B apres_coup.py    feuilles fermées et scribe 3 : écrit APRES_COUP.json
"""
import functools, json, os, random, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inventer as I                                                        # noqa: E402
X, R = I.X, I.R
BLOCS, TIRAGES, LIVRES, A_DIX = (0, 10, 5, 3), 30, 8, 40
textes = functools.lru_cache(None)(I.textes_connus)


def lire(nom, h, sorte="ordinaires"):
    r = []
    for i, x in enumerate(X.lignes(nom, h, True)):
        for w in [w for w in x["mots"] if X.net(w)] if sorte == "tous les mots de la ligne" else X.ordinaires(x):
            r.append((x["feuille"], x["page"], w if sorte == "« q » gardé" else I.sans_q(w), i))
    return r


def couper(W, alea, bloc):
    """Les ciseaux, avec des habitudes prises sur « bloc » lignes de suite au lieu de la page entière (0)."""
    P, premier = defaultdict(list), {}
    for x in W:
        premier.setdefault(x[1], x[3]); P[x[1], (x[3] - premier[x[1]]) // bloc if bloc else 0].append(x)
    return [(f, p, w, i) for l in P.values() for (f, p, _, i), w in zip(l, I.echanger([x[2] for x in l], alea))]


def mesurer(W, alea, bloc=0, n=TIRAGES):
    """Ajout page par page, ajout en tout, puis rapports des paires proches, identiques et à un signe près."""
    v, p = I.formes(W), I.paires(W); s = [couper(W, alea, bloc) for _ in range(n)]
    F, Q = [I.formes(x) for x in s], [I.paires(x) for x in s]
    return [round(100 * (sum(f[i] for f in F) / n / v[i] - 1), 2) for i in (0, 1)] + [round(n * p[i] / sum(q[i] for q in Q), 2) for i in (0, 1)]


def compter(W):
    """Mots différents page par page, additionnés pour chaque feuille ; puis les mots de chaque feuille."""
    P, F = defaultdict(set), defaultdict(set)
    for f, p, w, _ in W:
        P[f, p].add(w); F[f].add(w)
    n = Counter()
    for (f, _), s in P.items():
        n[f] += len(s)
    return n, F


def sans_une_feuille(W, alea):
    """Les réponses A et B, en ôtant chaque feuille à son tour. Pire cas : la feuille sans laquelle le plus de livres à dix mots recopiés sur cent
    sont aussi bas que le manuscrit, puis celle sans laquelle l'ajout en tout est le plus grand. « None » : aucune feuille ôtée."""
    def ajouts(W, n):
        v, V = compter(W); s = [compter(couper(W, alea, 0)) for _ in range(n)]
        page, tout = {}, {}
        for o in [None] + sorted(v):
            g = [f for f in v if f != o]
            page[o] = 100 * (sum(x[f] for x, _ in s for f in g) / n / sum(v[f] for f in g) - 1)
            tout[o] = 100 * (sum(len(set().union(*(Y[f] for f in g))) for _, Y in s) / n / len(set().union(*(V[f] for f in g))) - 1) if n > 8 else 0
        return page, tout
    mains = {f: I.Main(v) for f, v in I.par_feuille(W).items()}
    page, tout = ajouts(W, 60); B = [ajouts(I.copiste(W, .10, alea, mains), 8)[0] for _ in range(A_DIX)]
    part = {o: sum(b[o] <= page[o] for b in B) / A_DIX for o in page}
    pire, haut = max(part, key=lambda o: (part[o], page[o])), max(tout, key=tout.get)
    return {"feuilles": len(page) - 1, "A, pire cas": [pire, round(page[pire], 2), round(part[pire], 3)], "B, pire cas": [haut, round(tout[haut], 2)]}


def presque_copiste(W, part, alea):
    """Un faux livre inventé où, avec la chance « part », le mot est pris parmi ceux de la feuille qui sont à un signe d'un mot tout proche."""
    P = I.par_feuille(W); mains, sortes = {f: I.Main(v) for f, v in P.items()}, {f: sorted(set(v)) for f, v in P.items()}
    r, page = [], defaultdict(list)
    for f, p, _, i in W:
        choix, w = [w for j, w in page[p] if i - j <= I.PRES and len(w) > 2], None
        if choix and alea.random() < part:
            u = alea.choice(choix); v = [x for x in sortes[f] if len(x) > 2 and R.proches(u, x)]
            w = alea.choice(v) if v else None
        w = w or mains[f].ecrire(alea); page[p].append((i, w)); r.append((f, p, w, i))
    return r


def longueurs(W, alea):
    """Mots d'un à trois signes, de quatre à sept, de huit, de neuf et plus : dans le vrai texte, puis après les ciseaux. Et l'écart-type des longueurs."""
    def dire(V):
        n = [len(x[2]) for x in V]; m = sum(n) / len(n)
        c = Counter("court" if x < 4 else "moyen" if x < 8 else "8" if x == 8 else "9" for x in n)
        return [c["court"], c["moyen"], c["8"], c["9"], (sum((x - m) ** 2 for x in n) / len(n)) ** .5]
    v, s = dire(W), [dire(couper(W, alea, 0)) for _ in range(TIRAGES)]
    m = [sum(x[i] for x in s) / TIRAGES for i in range(5)]
    return {"1 à 3, 4 à 7, 8, 9 et plus": [v[:4], [round(x, 1) for x in m[:4]]], "écart-type": [round(v[4], 3), round(m[4], 3)],
            "fausses pages aussi resserrées, sur %d" % TIRAGES: sum(x[4] <= v[4] for x in s)}


def favoris(W, alea, n=60):
    """Mots trop fréquents, ou trop rares, pour les habitudes de signes de leur page (à plus de trois écarts-types), et part du texte en trop."""
    v = Counter(x[2] for x in W); a, b = Counter(), Counter()
    for _ in range(n):
        for w, k in Counter(x[2] for x in couper(W, alea, 0)).items():
            a[w] += k; b[w] += k * k
    z = sorted(((v[w] - a[w] / n) / max((b[w] / n - (a[w] / n) ** 2) ** .5, .6), "".join(w), v[w], round(a[w] / n)) for w in set(v) | set(a))
    en_trop = sum(x - y for s, _, x, y in z if s > 3)
    dire = lambda l: ["%s %d pour %d" % x[1:] for x in l]
    return {"part du texte en trop, sur 100": round(100 * en_trop / len(W), 1), "trop fréquents": dire([x for x in z[::-1] if x[0] > 3 and x[2] >= 10][:10]),
            "trop rares": dire([x for x in z if x[0] < -3 and x[3] >= 10][:10]), "les six plus fréquents": dire(sorted(z, key=lambda x: -x[2])[:6])}


def enchainements(W):
    """Combien de passages différents la main doit savoir, et combien suffisent pour neuf passages sur dix."""
    n = sorted((k for _, c in I.Main([x[2] for x in W]).c.values() for k in c), reverse=True); s, k = 0, 0
    while s < .9 * sum(n):
        s += n[k]; k += 1
    return {"différents": len(n), "font neuf passages sur dix": k}


def exemple(page):
    """Une page, vraie puis inventée : combien de ses mots existent ailleurs dans le manuscrit ?"""
    L = R.lire("ZL"); ailleurs = {w for x in L if x["page"] != page for w in x["mots"]}
    V, F = ([w for x in P for w in x["mots"]] for P in ([x for x in L if x["page"] == page], I.une_page(page)))
    return {k: {"mots": len(P), "existent ailleurs": sum(w in ailleurs for w in P)} for k, P in (("manuscrit", V), ("page inventée", F))}


def dictionnaire(W, texte, ordre, alea):
    """Un code mot à mot : chaque mot du texte a son mot à lui, inventé avec les habitudes du scribe, et toujours le même. « ordre » : les mots reçoivent
    leur code quand ils arrivent (les plus fréquents ont donc les plus faciles), ou dans le désordre."""
    m, L, pris = I.Main([x[2] for x in W]), textes()[texte][:len(W)], []
    vus, sortes = set(), list(dict.fromkeys(L))
    while len(pris) < len(sortes):
        c = m.ecrire(alea)
        if c not in vus:
            vus.add(c); pris.append(c)
    if ordre == "désordre":
        alea.shuffle(pris)
    code = dict(zip(sortes, pris))
    return [(f, p, code[w], i) for (f, p, _, i), w in zip(W, L)]


def travail(t):
    alea = random.Random("177 après coup %s" % (t,)); quoi, nom, h = t[:3]; W = lire(nom, h, t[3] if quoi == "définitions" else "ordinaires")
    if quoi == "définitions":
        return t, mesurer(W, alea)
    if quoi == "blocs":
        return t, mesurer(W, alea, t[3])
    if quoi == "copie tout près":
        W = presque_copiste(W, .05, alea) if t[4] else I.copiste(W, .05, alea, {f: I.Main(v) for f, v in I.par_feuille(W).items()}, True)
        return t, mesurer(W, alea, t[3], 8)
    if quoi == "textes connus":
        C = I.couler(textes()[t[3]], W)
        return t, mesurer(C, alea, 0, 10) + [favoris(C, alea, 30)["part du texte en trop, sur 100"]]
    if quoi == "enchaînements à savoir":
        return t, enchainements(W)
    if quoi in ("une feuille ôtée", "longueur des mots"):
        return t, (sans_une_feuille if quoi == "une feuille ôtée" else longueurs)(W, alea)
    if quoi == "favoris":
        return t, favoris(W if t[3] == "manuscrit" else I.couler(textes()[t[3]], W), alea)
    if quoi == "code mot à mot":
        C = dictionnaire(W, *t[3:], alea)
        return t, mesurer(C, alea, 0, 10) + [favoris(C, alea, 30)["part du texte en trop, sur 100"]]
    B = [I.copiste(W, 0, alea, {f: I.Main(v) for f, v in I.par_feuille(W).items()}) for _ in range(20)]     # habitudes de la feuille même
    dix = lambda B: sum(k for _, k in Counter(x[2] for x in B).most_common(10)) / len(B)
    return t, {"mots différents": [I.formes(W)[1], round(sum(I.formes(b)[1] for b in B) / 20)],
               "part des dix plus fréquents": [round(dix(W), 3), round(sum(map(dix, B)) / 20, 3)]}


if __name__ == "__main__":
    T = [("une feuille ôtée", n, h) for h in "321" for n in R.FICHIERS]
    T += [("définitions", "ZL", h, s) for h in "123" for s in ("ordinaires", "« q » gardé", "tous les mots de la ligne")]
    T += [("longueur des mots", n, h) for n in R.FICHIERS for h in "123"]
    T += [("blocs", n, h, b) for n in R.FICHIERS for h in "123" for b in BLOCS if n == "ZL" or b in (0, 3)]
    T += [("copie tout près", "ZL", h, b, c, k) for h in "123" for b in (0, 3) for c in (False, True) for k in range(LIVRES)]
    T += [("favoris", n, h, "manuscrit") for n in R.FICHIERS for h in "123"] + [("favoris", "ZL", "1", k) for k in I.LANGUES]
    T += [("textes connus", "ZL", h, k) for h in "123" for k in textes()] + [("enchaînements à savoir", "ZL", h) for h in "123"]
    T += [("code mot à mot", "ZL", h, k, o) for h in "123" for k in I.LANGUES for o in ("arrivée", "désordre")]
    T += [("habitudes de la feuille même", "ZL", h) for h in "123"]
    r, copies = {}, defaultdict(list)
    with Pool() as p:
        for t, x in p.imap(travail, T, chunksize=1):
            if t[0] == "copie tout près":
                copies[t[2], t[3], "un signe changé" if t[4] else "copie exacte"].append(x)
            else:
                r.setdefault(t[0], {})[", ".join(["scribe " + t[2], t[1]] + [str(y) for y in t[3:]])] = x
    r["cinq mots sur cent pris tout près"] = {"scribe %s, ZL, %d, %s" % k: [round(sum(y[i] for y in v) / len(v), 2) for i in range(4)]
                                              for k, v in copies.items()}
    r["la page f37v"] = exemple("f37v")
    r["lecture"] = "[ajout page par page, ajout en tout, paires identiques, paires à un signe près, et parfois la part du texte en trop sur 100]"
    with open(os.path.join(I.ICI, "APRES_COUP.json"), "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")
    for k, v in r.items():
        print(k, *([v] if isinstance(v, str) else ["   %s : %s" % y for y in v.items()]), sep="\n")

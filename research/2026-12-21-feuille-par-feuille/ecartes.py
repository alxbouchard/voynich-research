"""Quatre essais qui n'ont pas donné d'indice utilisable. Conservés pour éviter de les refaire."""
import collections
import random

import ivtff

TEMOINS = {
    "latin": ivtff.ROOT / "voynich_phase28/data/source_texts/latin.txt",
    "italien": ivtff.ROOT / "voynich_phase28/data/source_texts/italian.txt",
    "espagnol, Cervantes": ivtff.ROOT / "voynich_phase37/sources/cervantes.txt",
    "anglais, Doyle": ivtff.ROOT / "voynich_phase37/sources/doyle.txt",
    "français, Verne": ivtff.ROOT / "voynich_phase37/sources/verne.txt",
    "texte engendré, Timm et Schinner": ivtff.ROOT / "voynich_phase6/data/timm_generated_text.txt",
    "latin chiffré, Naibbe": ivtff.ROOT / "voynich_20261028/controls/generated/naibbe_ciphertext.txt",
}


def presque_copies(source, tirages=30, graine=4):
    """Paires de mots à un signe près, sur la même ligne et sur la suivante, face à la page mélangée."""
    meta, _, lignes = ivtff.charger("ZL")
    pages = collections.defaultdict(list)
    for l in lignes:
        if meta[l["page"]].get("L") in ("A", "B"):
            pages[l["page"]].append(ivtff.mots(l))
    if source:
        flux, neuf = iter(ivtff.temoin(source)[3000:]), {}
        for p, v in pages.items():
            t = [[next(flux, None) for _ in x] for x in v]
            t = [x for x in t if None not in x]
            if t:
                neuf[p] = t
        pages = neuf
    pages = [[[g for g in x[1:-1] if ivtff.lisible(g) and len(g) > 3] for x in v]
             for v in pages.values() if len(v) >= 8]
    formes = sorted({g for p in pages for x in p for g in x})
    connu, voisins, trou = set(formes), collections.defaultdict(set), collections.defaultdict(list)
    for g in formes:
        for i in range(len(g)):
            trou[g[:i], g[i + 1:]].append(g)
            court = g[:i] + g[i + 1:]
            if len(court) > 3 and court in connu:
                voisins[g].add(court)
                voisins[court].add(g)
    for v in trou.values():
        for a in v:
            voisins[a].update(b for b in v if b != a)

    def taux(pages):
        n, t = [0, 0], [0, 0]
        for p in pages:
            c = [collections.Counter(x) for x in p]
            for i, a in enumerate(c):
                k = sum(a.values())
                n[0] += sum(m * a[v] for g, m in a.items() for v in voisins[g] if v > g and v in a)
                t[0] += k * (k - 1) / 2
                if i + 1 < len(c):
                    b = c[i + 1]
                    n[1] += sum(m * b[v] for g, m in a.items() for v in voisins[g] if v in b)
                    t[1] += k * sum(b.values())
        return [x / y for x, y in zip(n, t)]

    obs, rng, hasard = taux(pages), random.Random(graine), []
    for _ in range(tirages):
        q = []
        for p in pages:
            m = [g for x in p for g in x]
            rng.shuffle(m)
            m = iter(m)
            q.append([[next(m) for _ in x] for x in p])
        hasard.append(taux(q))
    return dict(mots=sum(len(x) for p in pages for x in p),
                meme_ligne=obs[0] / (sum(h[0] for h in hasard) / tirages),
                ligne_suivante=obs[1] / (sum(h[1] for h in hasard) / tirages))


def coupure_de_mot(edition):
    """Si m notait un mot coupé, la ligne suivante commencerait par un reste de mot, moins connu."""
    meta, _, lignes = ivtff.charger(edition)
    vocabulaire = {g for l in lignes for s in l["segments"] for g in s[1:-1]}
    c = {True: [0, 0, 0, 0], False: [0, 0, 0, 0]}
    for l in lignes:
        if not l["suite"] or meta[l["page"]].get("L") != "B":
            continue
        a, b = ivtff.mots(l)[-1], ivtff.mots(l["suite"])[0]
        if ivtff.lisible(a) and ivtff.lisible(b) and len(a) > 1:
            m = a[-1] in "mg"
            x = c[m]
            x[0] += 1
            x[1] += b in vocabulaire
            x[2] += len(b)
            x[3] += (a[:-1] if m else a) + b in vocabulaire
    return {("après m ou g" if m else "après une autre finale"): dict(
        lignes=x[0], mot_suivant_connu=100 * x[1] / x[0], longueur=x[2] / x[0],
        reunion_connue=100 * x[3] / x[0]) for m, x in c.items()}


def signe_remplace(edition, tirages=199, graine=5):
    """Quelle finale m remplace-t-il ? Deux indices qui se contredisent."""
    meta, _, lignes = ivtff.charger(edition)
    suffixes = (("aiin", "ain"), ("ain", "ain"), ("ar", "ar"), ("al", "al"), ("am", "am"))

    def couper(g):
        return next(((g[:-len(s)], k) for s, k in suffixes if g.endswith(s)), None)

    dedans, bout, cible = collections.defaultdict(collections.Counter), collections.Counter(), []
    for l in lignes:
        if meta[l["page"]].get("L") != "B":
            continue
        g = ivtff.mots(l)
        for i, x in enumerate(g):
            z = couper(x) if ivtff.lisible(x) else None
            if z and i == len(g) - 1 and l["suite"]:
                bout[z[1]] += 1
                if z[1] == "am":
                    cible.append((ivtff.feuille(meta, l["page"]), z[0]))
            elif z and 0 < i < len(g) - 1:
                dedans[z[1]][z[0]] += 1
    trois = ("ain", "ar", "al")
    radicaux = {r for k in trois for r in dedans[k]} | {r for _, r in cible}
    p = {k: {r: (dedans[k][r] + .2) / (sum(dedans[k].values()) + .2 * len(radicaux))
             for r in radicaux} for k in trois}

    def melange(v):
        w = dict.fromkeys(trois, 1 / 3)
        for _ in range(200):
            t = dict.fromkeys(trois, 0)
            for r, n in v.items():
                s = sum(w[k] * p[k][r] for k in trois)
                for k in trois:
                    t[k] += n * w[k] * p[k][r] / s
            w = {k: x / sum(v.values()) for k, x in t.items()}
        return w

    par, rng = ivtff.grouper(cible), random.Random(graine)
    noms, tous = sorted(par), collections.Counter(r for _, r in cible)
    b = [melange(collections.Counter(r for _ in noms for r in par[noms[int(rng.random() * len(noms))]]))
         for _ in range(tirages)]
    n, m = sum(sum(c.values()) for c in dedans.values()), sum(bout.values())
    return dict(mots_en_am=len(cible), selon_les_radicaux={
        k: dict(part=100 * v, intervalle_95=[100 * x for x in ivtff.quantiles(z[k] for z in b)])
        for k, v in melange(tous).items()},
        part_interieure={k: 100 * sum(dedans[k].values()) / n for k in trois},
        part_en_bout_de_ligne={k: 100 * bout[k] / m for k in trois})


def partage_par_page(edition, langue, tirages=200, graine=11):
    """Une page sur deux ou une feuille sur deux : combien de vocabulaire commun entre les moitiés ?"""
    meta, ordre, lignes = ivtff.charger(edition)
    t = collections.defaultdict(list)
    for l in lignes:
        if meta[l["page"]].get("L") == langue:
            t[l["page"]] += [g for g in ivtff.mots(l) if ivtff.lisible(g)]
    pages = [p for p in ordre if t.get(p)]

    def commun(h):
        a = [g for p in pages if p in h for g in t[p]]
        b = [g for p in pages if p not in h for g in t[p]]
        x, y = set(a), set(b)
        return ((sum(g in x for g in b) / len(b) + sum(g in y for g in a) / len(a)) / 2,
                (len(x & y) / len(x) + len(x & y) / len(y)) / 2)

    feuilles, rng, r = sorted({ivtff.feuille(meta, p) for p in pages}), random.Random(graine), []
    n = sum(len(t[p]) for p in pages)
    while len(r) < tirages:
        k = set(rng.sample(feuilles, len(feuilles) // 2))
        h = {p for p in pages if ivtff.feuille(meta, p) in k}
        if .45 < sum(len(t[p]) for p in h) / n < .55:
            r.append(commun(h))
    a = commun(set(pages[::2]))
    return {nom: dict(une_page_sur_deux=a[i], une_feuille_sur_deux=sum(x[i] for x in r) / len(r),
                      intervalle_95=ivtff.quantiles(x[i] for x in r))
            for i, nom in enumerate(("mots couverts", "formes communes"))}


def calculer():
    r = {"presque-copies": {"Voynich": presque_copies(None)}}
    for nom, chemin in TEMOINS.items():
        r["presque-copies"][nom] = presque_copies(chemin.relative_to(ivtff.ROOT).as_posix())
    for ed in ("ZL", "IT"):
        r[f"mot coupé, Currier B, {ed}"] = coupure_de_mot(ed)
        r[f"signe remplacé par m, Currier B, {ed}"] = signe_remplace(ed)
        for langue in "BA":
            r[f"partage du corpus, Currier {langue}, {ed}"] = partage_par_page(ed, langue)
    return r

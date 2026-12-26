#!/usr/bin/env python3
"""Second programme de l'étude 174, écrit d'après METHODS.md, sans rien reprendre d'ordre.py ni de regles.py.

Il relit les deux transcriptions à sa façon, refait les notes et compare avec ESSAIS.json, puis avec RESULTAT.json s'il existe.
Tant que RESULTAT.json n'existe pas, il ne calcule rien d'autre, chez le scribe 3, que le nombre de passages.
    python3 -B recompte.py
"""
import itertools, json, math, os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.environ.get("DEPOT") or os.path.join(ICI, "..", "..")
TEXTES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
DOUBLES = ("cth", "ckh", "cph", "cfh", "ch", "sh")


def tete(texte):
    """Premier signe lisible ou non d'une ligne : une chaîne, None s'il est illisible, "" si la ligne n'a aucun signe."""
    texte = re.sub(r"<[^>]*>", "", texte)
    while True:                                                            # [a:b:c] -> a
        i = texte.find("[")
        j = texte.find("]", i)
        if i < 0 or j < 0:
            break
        texte = texte[:i] + texte[i + 1:j].split(":")[0] + texte[j + 1:]
    texte = re.sub(r"@[0-9]+;", "?", texte)
    texte = "".join(c for c in texte if c.islower() or c in "?*")
    if not texte:
        return ""
    return None if texte[0] in "?*" else next((d for d in DOUBLES if texte.startswith(d)), texte[0])


def paragraphes(nom):
    """[(scribe, feuille, [premier signe de chaque ligne])], dans l'ordre du fichier."""
    r, feuille, main, page = [], None, None, None
    avant = None                                                           # (page, numéro, scribe, paragraphe fini ?) du dernier passage lu
    for ligne in open(os.path.join(DEPOT, "voynich_20261028", "data", TEXTES[nom]), encoding="utf-8"):
        if not ligne.startswith("<f"):
            continue
        cle, reste = ligne[1:].split(">", 1)
        if "." not in cle:                                                 # en-tête de page
            v = dict(x[1:].split("=") for x in re.findall(r"\$[A-Z]=[^\s>]+", reste))
            page, main, feuille, avant = cle, v.get("H"), v.get("Q", "?") + v.get("B", cle), None
            continue
        numero, code = cle.split(".", 1)[1].split(",")
        change = re.search(r"<@H=(.)>", reste)
        main = change.group(1) if change else main
        signe = tete(reste)
        if signe == "":
            avant = None
            continue
        if code[1:] != "P0":
            avant = None
            continue
        if code[0] == "=":
            signe = None
        if avant == (page, int(numero) - 1, main, False) and code[0] in "+*" and "<%>" not in reste:
            r[-1][2].append(signe)
        else:
            r.append((main, feuille, [signe]))
        avant = (page, int(numero), main, "<$>" in reste)
    return r


def lignes_gardees(p):
    """Lignes d'un paragraphe sauf la première : (signe, place)."""
    s = p[2][1:]
    return [(x, "%d/%d" % (min(i, 2), min(len(s) - 1 - i, 2))) for i, x in enumerate(s)]


def couples(P, ecart=1):
    return [(p[1], a, b) for p in P for s in [lignes_gardees(p)] for a, b in zip(s, s[ecart:]) if a[0] is not None and b[0] is not None]


def sens(P):
    vus = {}
    for _, (u, _), (v, _) in couples(P):
        vus[u, v] = vus.get((u, v), 0) + 1
    return lambda u, v: math.log(vus.get((u, v), 0) + 2) - math.log(vus.get((v, u), 0) + 2)


def notes(P, w, ecart=1):
    """{feuille : (note, passages)} et le nombre de passages dans chaque sens."""
    signes = {}                                                            # place -> liste des signes, chaque ligne une fois
    for p in P:
        s = lignes_gardees(p)
        for i, (x, place) in enumerate(s):
            voisins = [s[j][0] for j in (i - ecart, i + ecart) if 0 <= j < len(s)]
            if x is not None and any(v is not None for v in voisins):
                signes.setdefault(place, []).append(x)
    attendu, r, pour, contre = {}, {}, 0, 0
    for f, (u, p), (v, q) in couples(P, ecart):
        if (p, q) not in attendu:
            A, B = signes[p], signes[q]
            attendu[p, q] = sum(A.count(x) * B.count(y) * w(x, y) for x in set(A) for y in set(B)) / len(A) / len(B)
        t = w(u, v)
        n, k = r.get(f, (0.0, 0))
        r[f] = (n + t - attendu[p, q], k + 1)
        pour, contre = pour + (t > 1e-9), contre + (t < -1e-9)
    return r, pour, contre


def retourner(v):
    """Part des façons de changer des signes qui donnent une somme au moins aussi grande que la vraie."""
    tout = [sum(s * x for s, x in zip(S, v)) for S in itertools.product((1, -1), repeat=len(v))]
    return sum(x >= tout[0] - 1e-9 for x in tout) / len(tout)


def reponse(N, force):
    f = sorted(set(N["ZL"]) | set(N["IT"]))
    x = [sum(N[t].get(k, (0, 0))[0] for t in N) / 2 for k in f]
    m = [sum(N[t].get(k, (0, 0))[1] * force[t] for t in N) / 2 for k in f]
    oui, non = retourner([a - .2 * b for a, b in zip(x, m)]), retourner([.75 * b - a for a, b in zip(x, m)])
    return oui, non, sum(x) / sum(m), "oui" if oui <= .05 else "non" if non <= .05 else "indécis"


def lire_json(nom):
    chemin = os.path.join(ICI, nom)
    return json.load(open(chemin, encoding="utf-8")) if os.path.exists(chemin) else None


def principal():
    E, R, faux, vus = lire_json("ESSAIS.json"), lire_json("RESULTAT.json"), 0, 0

    def comparer(quoi, a, b, marge=.0051):
        nonlocal faux, vus
        vus += 1
        if a != b and not (isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) <= marge):
            faux += 1; print("DIFFÉRENT", quoi, a, b)
    force, N, trois, deux, un = {}, {}, {}, {}, {}
    for t in TEXTES:
        P = paragraphes(t)
        trois[t] = [p for p in P if p[0] == "3"]
        prises = {p[1] for p in trois[t] if len(p[2]) > 2}
        un[t] = {h: [p for p in P if p[0] == h and p[1] not in prises] for h in "12"}
        deux[t] = un[t]["1"] + un[t]["2"]
        comparer(t + " passages du scribe 3", len(couples(trois[t])), E["scribe 3"][t]["passages"])
        somme = [0.0, 0]
        for a, b in (("1", "2"), ("2", "1")):
            w = sens(un[t][a])
            for e in (1, 2, 3):
                n, pour, contre = notes(un[t][b], w, e)
                z = E["scribes 1 et 2"]["%s, appris chez %s, jugé chez %s, à %d ligne%s" % (t, a, b, e, "s" * (e > 1))]
                comparer((t, a, b, e, "note"), sum(x for x, _ in n.values()), z["note"])
                comparer((t, a, b, e, "passages"), sum(k for _, k in n.values()), z["passages"])
                comparer((t, a, b, e, "sens"), [pour, contre], [z["habituel"], z["autre"]])
                if e == 1:
                    somme[0] += sum(x for x, _ in n.values()); somme[1] += sum(k for _, k in n.values())
        force[t] = somme[0] / somme[1]
        comparer(t + " force attendue", force[t], E["force attendue"][t], .000051)
    if R:
        for t in TEXTES:
            n, pour, contre = notes(trois[t], sens(deux[t]))
            N[t] = n
            comparer((t, "scribe 3, sens"), [pour, contre], [R[t]["habituel"], R[t]["autre"]])
            comparer((t, "scribe 3, note"), sum(x for x, _ in n.values()), R[t]["note"])
            comparer((t, "scribe 3, feuilles"), sorted(n), sorted(R[t]["par_feuille"]))
            for f in n:
                comparer((t, f), n[f][0], R[t]["par_feuille"][f][0]); comparer((t, f, "passages"), n[f][1], R[t]["par_feuille"][f][1])
            for nom, w, e in (("sens du scribe 1 seul", sens(un[t]["1"]), 1), ("sens du scribe 2 seul", sens(un[t]["2"]), 1),
                              ("à deux lignes", sens(deux[t]), 2), ("à trois lignes", sens(deux[t]), 3)):
                g, pour, contre = notes(trois[t], w, e)
                z = R[t]["autres lectures"][nom]
                comparer((t, nom), sum(x for x, _ in g.values()), z["note"]); comparer((t, nom, "sens"), [pour, contre], [z["habituel"], z["autre"]])
            C = {h: couples(P) for h, P in (("1", un[t]["1"]), ("2", un[t]["2"]), ("3", trois[t]))}
            for nom, z in R[t]["passages"].items():
                u, v = nom.split(" → ")
                for h in C:
                    comparer((t, nom, h), [sum((a[0], b[0]) == c for _, a, b in C[h]) for c in ((u, v), (v, u))], z[h])
        for quoi, garde in [("épreuve", None)] + [(f, f) for f in R["sans une feuille"]]:
            r = reponse({t: {k: x for k, x in N[t].items() if k != garde} for t in N}, force)
            z = R["épreuve"] if garde is None else R["sans une feuille"][garde]
            for a, b in zip(r, ("hasard du oui", "hasard du non", "force", "réponse")):
                comparer((quoi, b), a, z[b], .000051)
        print("Réponse du second programme :", reponse(N, force)[3])
    print("%d valeurs comparées, %d différentes" % (vus, faux))
    return faux


if __name__ == "__main__":
    sys.exit(bool(principal()))

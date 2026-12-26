#!/usr/bin/env python3
"""Ce que fait la plume au bord de la ligne, chez les scribes de Nuremberg. Comptes annoncés, sans décision. Étude 169.

    python3 -B complements.py --essai LIVRE_2                   dossier du livre 2, ou labels.zip (ETALONNAGE.json)
    python3 -B complements.py --livres-fermes labels.zip        livres 3, 4 et 5 (RESULTAT.json)

  bord        lignes qui s'arrêtent au même bord que leurs voisines, puis la même chose si les mêmes mots étaient écrits à la suite
  premier     longueur du premier mot d'une ligne, comparée aux mots du milieu des mêmes lignes
  dernier     longueur du dernier mot, comparée aux mêmes
  coupe       lignes qui finissent au milieu d'un mot
  abreviation mots abrégés au bout de la ligne, puis au milieu
  ponctuation mots suivis d'une ponctuation au bout de la ligne, puis au milieu
  formule     lettres (ou paragraphes du Voynich) ouvertes par un mot qui en ouvre une autre du même scribe

Les longueurs sont comptées en signes. Une lettre dont le corps est écrit par plusieurs scribes est laissée de côté.
Pour comparer, le programme juge aussi chaque scribe du Voynich sur ses propres habitudes, comme epreuve.py le fait à Nuremberg (chez_soi).
"""
import math, os, random, statistics, sys
from collections import Counter, defaultdict
from multiprocessing import Pool

import epreuve as E
import nuremberg as N

JUSTE, ACCORD, TIRAGES_SUITE = 1.4, 3.0, 10      # en signes
MESURES = {"bord": ("juste", "suite"), "premier": ("premier", "milieu"), "dernier": ("dernier", "milieu"), "coupe": ("coupe", None),
           "abreviation": ("abrege au bout", "abrege au milieu"), "ponctuation": ("ponctue au bout", "ponctue au milieu"), "formule": ("formule", None)}


def tombent_juste(fins):
    """fins : bouts de lignes voisines, en signes. Le bord vient des deux lignes les plus proches, si elles s'accordent."""
    juste = n = 0
    for i, x in enumerate(fins):
        d = sorted((abs(i - j), y) for j, y in enumerate(fins) if j != i)[:2]
        if len(d) == 2 and abs(d[0][1] - d[1][1]) <= ACCORD:
            n += 1; juste += abs(x - (d[0][1] + d[1][1]) / 2) <= JUSTE
    return [juste, n]


def a_la_suite(mots, colonne):
    """Bouts des lignes si les mêmes mots étaient écrits à la suite, sans rien ajuster. Un blanc vaut un signe, un demi s'il faut serrer."""
    fins, x = [], 0.0
    for w in mots:
        if x and x + .5 + w > colonne:
            fins.append(x); x = w
        else:
            x += w + (1 if x else 0)
    return fins


def ponctue(w):
    s = N.signes(w, "V")
    return bool(s) and s[-1][0] in N.PONCTUATION


def une(a):
    """Comptes d'une lettre : [(vue, scribe, nom, somme, nombre)], et le premier mot de son corps."""
    xml, livre, numero = a
    T, r = N.lettre(xml, livre, numero), []
    C = N.corps(T) if T and T[0]["adresse"] else []
    if len({L["main"] for L in C}) != 1 or not C[0]["main"].isdigit():
        return r, None
    i = xml.find('<div type="regularised">')
    entiers = Counter(c for c, _ in N.blocs(xml[i:])) if i >= 0 else Counter()
    alea, groupes = random.Random("%s %s" % (livre, numero)), [[C[0]]]
    for x, y in zip(C, C[1:]):
        if x["page"] == y["page"]:
            groupes[-1].append(y)
        else:
            groupes.append([y])
    for P in groupes:
        larg = [[len(N.signes(w, "V")) for w in L["bruts"]] for L in P]
        avances = [(L["x1"] - L["x0"]) / (sum(k) + len(k) - 1) for L, k in zip(P, larg) if sum(k) > 8]
        R = P[:-1] if P[-1] is C[-1] else P
        if len(P) >= 4 and avances and statistics.median(avances) > 0:
            signe = statistics.median(avances)
            colonne = sorted((L["x1"] - L["x0"]) / signe for L in R)[int(.9 * (len(R) - 1))]
            r.append((P[0], "juste", *tombent_juste([L["x1"] / signe for L in R])))
            for _ in range(TIRAGES_SUITE):
                mots = [w * max(.2, 1 + alea.gauss(0, .3 / math.sqrt(w))) for k in larg for w in k if w]
                a, n = tombent_juste(a_la_suite(mots, colonne))
                r.append((P[0], "suite", a / TIRAGES_SUITE, n / TIRAGES_SUITE))
        for x, y in zip(P, P[1:]):
            M = [w for w in x["bruts"] if N.signes(w, "S")]
            if len(M) >= 3 and N.net(M[-1]):
                milieu = M[1:-1]
                r += [(x, "dernier", len(N.signes(M[-1], "S")), 1), (x, "milieu", sum(len(N.signes(w, "S")) for w in milieu), len(milieu)),
                      (x, "abrege au bout", "*" in N.signes(M[-1], "S"), 1), (x, "abrege au milieu", sum("*" in N.signes(w, "S") for w in milieu), len(milieu))]
                B = x["bruts"]
                suivi = lambda k: ponctue(B[k]) or (k + 1 < len(B) and not N.signes(B[k + 1], "S") and ponctue(B[k + 1]))
                ecrits = [k for k, w in enumerate(B) if N.signes(w, "S")]
                r += [(x, "ponctue au bout", suivi(ecrits[-1]), 1), (x, "ponctue au milieu", sum(suivi(k) for k in ecrits[1:-1]), len(milieu))]
                if x is not C[0] and N.net(M[0]):
                    r.append((x, "premier", len(N.signes(M[0], "S")), 1))
            u, v = [w for w in x["bruts"] if N.cle(w)], [w for w in y["bruts"] if N.cle(w)]
            if u and v:                                # le signe de coupure est souvent écrit à part : on prend le dernier et le premier vrais mots
                u, v = N.cle(u[-1]), N.cle(v[0])
                r.append((x, "coupe", bool(entiers[u + v]) and not (entiers[u] and entiers[v]), 1))
    premier = next((N.signes(w, "S") for w in C[0]["bruts"] if N.signes(w, "S")), None)
    return [(L["vue"], "N" + L["main"], nom, float(a), n) for L, nom, a, n in r], (C[0]["vue"], "N" + C[0]["main"], premier)


def formules(P):
    """P : (unité, scribe, premier mot). Le mot ouvre-t-il aussi une autre lettre du même scribe ?"""
    n = Counter((m, w) for _, m, w in P)
    return [(u, m, "formule", float(n[m, w] > 1), 1) for u, m, w in P]


def bilan(R, mains):
    """Moyenne de chaque compte et intervalle à 95 %, en tirant au sort des vues entières."""
    S = {}
    for nom, garde in [(m, {m}) for m in mains] + [(E.BUREAU, set(mains))]:
        U = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))
        for u, m, k, a, n in R:
            if m in garde:
                x = U[u][k]; x[0] += a; x[1] += n
        V = [U[u] for u in sorted(U)]

        def valeurs(W):
            t = E.somme(W); f = lambda k: t[k][0] / t[k][1] if k in t and t[k][1] else None
            r = {}
            for q, (a, b) in MESURES.items():
                x, y = f(a), f(b) if b else None
                if x is not None and (b is None or y):
                    if q in ("premier", "dernier"):
                        r[q] = (100 * (x / y - 1), x, y)
                    else:
                        r[q] = (100 * (x - (y or 0)), 100 * x, None if y is None else 100 * y)
            return r
        if not V:
            continue
        alea, tir = random.Random(E.GRAINE), defaultdict(list)
        for _ in range(E.TIRAGES):
            for q, x in valeurs([V[int(alea.random() * len(V))] for _ in V]).items():
                tir[q].append(x[0])
        S[nom] = {}
        for q, (e, x, y) in valeurs(V).items():
            s = sorted(tir[q])
            S[nom][q] = dict(effet=round(e, 1), ic95=[round(s[int(.025 * len(s))], 1), round(s[int(.975 * len(s))], 1)] if len(V) >= 4 else None,
                             bout=round(x, 2), milieu=None if y is None else round(y, 2))
    return S


def voynich():
    """Les mêmes comptes, quand ils ont un sens, sur les deux transcriptions du Voynich."""
    S = {}
    for t in ("ZL", "IT"):
        R, P = [], []
        X = E.voynich(t)
        for L in X:
            M = L["mots"]
            if L["debut"] and L["net0"] and M[0]:
                P.append((L["unite"], L["main"], M[0]))
            if len(M) >= 3 and L["retour"] and L["net1"] and M[-1]:
                u, m, D = L["unite"], L["main"], E.dedans(L)
                R += [(u, m, "dernier", float(len(M[-1])), 1), (u, m, "milieu", float(sum(map(len, D))), len(D))]
                if not L["debut"] and L["net0"] and M[0]:
                    R.append((u, m, "premier", float(len(M[0])), 1))
        S[t] = bilan(R + formules(P), "123")
        S[t].pop(E.BUREAU)
    return S


def nuremberg(source, livres, mains):
    with Pool() as p:
        F = list(p.imap(une, N.fichiers(source, livres), chunksize=20))
    return bilan([x for r, _ in F for x in r] + formules([q for _, q in F if q and q[2]]), mains)


def afficher(S):
    for nom, B in S.items():
        print("%-8s" % nom, "  ".join("%s %s %s (%s/%s)" % (q, b["effet"], b["ic95"], b["bout"], b["milieu"]) for q, b in B.items()))


if __name__ == "__main__":
    option = sys.argv[1] if len(sys.argv) > 1 else ""
    if option not in ("--essai", "--livres-fermes") or len(sys.argv) != 3:
        sys.exit(__doc__)
    ferme, source = option == "--livres-fermes", sys.argv[2]
    livres, mains = (E.LIVRES, E.FERMES) if ferme else (("2",), E.OUVERTS)
    if ferme:
        E.verifier_archive(source)
    V, B = voynich(), nuremberg(source, livres, mains)
    H = {"Voynich " + t: E.habitudes(E.voynich(t), "123") for t in ("ZL", "IT")}
    for t, S in [("Voynich " + t, S) for t, S in V.items()] + [("Nuremberg", B)]:
        print("\n" + t); afficher(S)
    for t, S in H.items():
        print("\nChez soi,", t)
        for m, b in S.items():
            x = b["mesures"]
            print("%-8s" % m, "  ".join("%s %s %s" % (k, x[k]["effet"], x[k]["ic95"]) for k in ("favori ouvre", "ouvre", "favori ferme", "ferme") if k in x),
                  " appris :", " | ".join(" ".join(sorted(f[p])) or "aucun" for p in ("ouvre", "ferme") for f in b["favoris"]))
    tout = dict(nuremberg=B, voynich=V, chez_soi=H)
    E.ranger("RESULTAT.json", complements=tout) if ferme else E.ranger("ETALONNAGE.json", complements_livre_2=tout)

#!/usr/bin/env python3
"""Contre-calcul hors ligne de la seule étape de visibilité du round 22.

Passer le répertoire research, puis, seulement après gel des deux lectures,
les fichiers A et B dans cet ordre. Sortie JSON sur la sortie standard.
Les empreintes attestent les CSV lus, pas les images qu'ils décrivent.
"""

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re
from statistics import median

BASE = "2026-12-14-manuscrits-apparentes/"
SOURCES = (
    (BASE + "catalogues/external.csv", "a1719ab0c86b1c4088672c8b15189e443a56a268ad4378beb00c9c74af5a7806"),
    (BASE + "catalogues/hash-external.csv", "4dfdec63df9f45b92759fd6f3e4f104bd065f94af91340fd645142ed1ff0b587"),
    (BASE + "resultats-complets/pilot.csv", "20ad137200e2c50a81e7046af68880051c85e64ed14bfebebd0ee9c8266eadb0"),
    (BASE + "resultats-complets/reserved.csv", "c47fe3f26e8f71020626683ae2329d5571bbe52c98c06f482d7f40c4e90d0d5d"),
    ("2026-12-15-feuilles-et-ombelles/resultats/sujets.csv", "fa7fd9b41b0a69651e851e3bce35dc6c795ed6d6fb31e9dfdc928667a2d215eb"),
)
PERMUTATIONS = {
    "A": "bac8a8914104c525bc4e9bf58dc7383b3ced64e3b8b123051b7e62c2e17eace1",
    "B": "56e6ac86decc5d60c77008efec96cf9051e322b7d814387977a2de897a9597d1",
}
REJETS = ("F", "R", "D", "S", "U")


def verifier(condition, erreur):
    if not condition:
        raise ValueError(erreur)


def empreinte(octets):
    return hashlib.sha256(octets).hexdigest()


def lire_table(racine, chemin, attendu):
    brut = (racine / chemin).read_bytes()
    verifier(empreinte(brut) == attendu, "empreinte CSV différente pour " + Path(chemin).name)
    return list(csv.DictReader(io.StringIO(brut.decode("utf-8"), newline=""), strict=True))


def index_unique(lignes, cle):
    index = {}
    for ligne in lignes:
        valeur = ligne[cle]
        verifier(valeur and valeur not in index, "clé vide ou répétée dans " + cle)
        index[valeur] = ligne
    return index


def population(racine):
    ext, fich, pilote, reserve, sujets = (lire_table(racine, *s) for s in SOURCES)
    par_item = index_unique(ext, "item")
    h = index_unique(fich, "item")
    index_unique(fich, "sha256")
    verifier(all(re.fullmatch("[a-f0-9]{64}", x["sha256"]) for x in fich), "SHA-256 invalide")
    verifier(set(h) == {x["item"] for x in ext if x["status"] != "missing"}, "inventaires divergents")

    def livre(code, nombre):
        lignes = [x for x in ext if x["book"] == code and x["status"] == "available"]
        verifier(len(lignes) == nombre, "effectif divergent pour " + code)
        index_unique(lignes, "catalogue")
        verifier(len({(x["label"], x["part"]) for x in lignes}) == nombre, "page et position répétées")
        for x in lignes:
            verifier(x["item"] == f"{code}-{int(x['catalogue']):04d}", "item mal formé")
            verifier(str(int(x["match"])) == x["match"], "identifiant de sujet non canonique")
        return index_unique(lignes, "match")

    jac, nap = livre("jac", 383), livre("nap", 405)
    index_unique([*jac.values(), *nap.values()], "url")
    communs = jac.keys() & nap.keys()

    def sequences(lignes):
        resultat = set()
        for x in lignes:
            suite = x["sequence"].split()
            verifier(len(suite) == 4 and par_item[x["query"]]["match"] == suite[0], "séquence incohérente")
            resultat.update(suite)
        return resultat

    anciens90 = sequences(pilote) | sequences(reserve)
    anciens138 = set(index_unique(sujets, "subject"))
    for x in sujets:
        verifier(all(par_item[x[k]]["match"] == x["subject"] for k in ("main", "second")), "sujet incohérent")
    anciens = anciens90 | anciens138
    # Un sujet de Naples sans correspondant à Vienne peut contaminer une page.
    pages_exclues = {nap[m]["label"] for m in nap.keys() & anciens}
    restants = communs - anciens
    paires = {m: nap[m] for m in sorted(restants, key=int) if nap[m]["label"] not in pages_exclues}
    pages = Counter(x["label"] for x in paires.values())
    verifier((len(communs), len(restants), len(paires), len(pages)) == (350, 202, 132, 66),
             "effectifs de sélection divergents")
    verifier(Counter(pages.values()) == {1: 11, 2: 44, 3: 11}, "distribution de pages divergente")
    dessins = index_unique([*jac.values(), *paires.values()], "item")
    verifier(len(dessins) == len({h[i]["sha256"] for i in dessins}) == 515, "doublon d'image")
    bilan = dict(jac=len(jac), nap_disponibles=len(nap), communs=len(communs),
                 anciens90=len(anciens90), anciens138=len(anciens138), anciens_distincts=len(anciens),
                 communs_retires=len(communs & anciens), restants=len(restants),
                 pages_nap_exclues=len(pages_exclues), retraits_par_page=len(restants)-len(paires),
                 paires=len(paires), pages_nap=len(pages), repartition=dict(sorted(Counter(pages.values()).items())),
                 pages_jac_des_paires=len({jac[m]["label"] for m in paires}), dessins=len(dessins))
    return bilan, jac, paires, dessins


def permutation(dessins, agent):
    def cle(item):
        return hashlib.sha256(f"R22-20261228|screen-{agent}|{item}".encode("ascii")).digest()
    ordre = sorted(dessins, key=cle)
    verifier(len({cle(i) for i in ordre}) == len(ordre) == 515, "collision ou longueur d'ordre erronée")
    verifier(empreinte(("\n".join(ordre) + "\n").encode("ascii")) == PERMUTATIONS[agent],
             "permutation différente pour " + agent)
    return ordre


def decoder(octets, agent):
    lignes = octets.decode("ascii").splitlines()
    verifier(len(lignes) == 26, f"{agent} doit avoir 26 lignes")
    codes = []
    for n, ligne in enumerate(lignes, 1):
        champs = [x for x in ligne.split(" ") if x]
        verifier(len(champs) == (16 if n == 26 else 21) and champs[0] == f"{n:02}",
                 f"{agent} rang ou longueur incorrects à la ligne {n}")
        for col, val in enumerate(champs[1:], 1):
            if val in REJETS:
                codes.append(val)
            else:
                verifier(bool(re.fullmatch("[0-9]{1,2}", val)) and int(val) in range(5, 96, 5),
                         f"{agent} code invalide à la ligne {n}, colonne {col}")
                codes.append(int(val))
    verifier(len(codes) == 515, "série incomplète")
    return codes


def plafond(poids):
    """Maximum exact de min(n1, n2) sur toute partition des pages entières."""
    atteignables = {0}
    for valeur in poids:
        atteignables = atteignables | {n + valeur for n in atteignables}
    total = max(atteignables)
    return max(min(n, total - n) for n in atteignables)


def croisement(univers, a, b):
    return dict(oui_oui=len(univers & a & b), oui_non=len((univers & a) - b),
                non_oui=len((univers & b) - a), non_non=len(univers - a - b),
                desaccords=len(univers & (a ^ b)))


def analyser(jac, paires, votes):
    univers = {"jac": {x["item"] for x in jac.values()}, "nap": {x["item"] for x in paires.values()}}
    univers["ensemble"] = univers["jac"] | univers["nap"]
    oui = {a: {i for i, v in serie.items() if isinstance(v, int)} for a, serie in votes.items()}
    oui["AB"] = oui["A"] & oui["B"]
    retenues = {a: {m for m, x in paires.items() if x["item"] in ids and jac[m]["item"] in ids}
                for a, ids in oui.items()}
    verifier(retenues["AB"] == (retenues["A"] & retenues["B"]), "intersection des paires incohérente")
    capacites = Counter(x["label"] for x in paires.values())
    par_page = {p: {"cibles": capacites[p]} for p in sorted(capacites, key=int)}
    bilan = {}
    for a, ids in oui.items():
        compte = Counter(paires[m]["label"] for m in retenues[a])
        for p, ligne in par_page.items():
            ligne[a] = compte[p]  # conserver aussi les pages sans aucune paire
        poids = [ligne[a] for ligne in par_page.values()]
        cap = plafond(poids)
        v, n, k = len(ids & univers["jac"]), len(ids & univers["nap"]), len(retenues[a])
        verifier(sum(poids) == k and k <= min(v, n), "comptes impossibles")
        # Les 48 absents sont exclus des 131. Les 48 présents sont inclus.
        tests = dict(paires=k >= 96, pages=cap >= 48, reserve_viennoise=v >= 131 + 48)
        bilan[a] = dict(jac=v, nap=n, dessins=v+n, paires=k, nap_seul=n-k,
                        jac_seul_parmi_cibles=sum(jac[m]["item"] in ids for m in paires)-k,
                        pages_positives=sum(x > 0 for x in poids), pages_nulles=poids.count(0),
                        distribution_pages=dict(sorted(Counter(poids).items())),
                        plafond_par_groupe=cap, partition_optimale=[cap, k-cap],
                        conditions_numeriques=tests)
    croises = {b: croisement(ids, oui["A"], oui["B"]) for b, ids in univers.items()}
    croises["paires"] = croisement(set(paires), retenues["A"], retenues["B"])
    motifs, ecarts = {}, {}
    for b, ids in univers.items():
        motifs[b] = {a: {c: sum(serie[i] == c for i in ids) for c in REJETS} for a, serie in votes.items()}
        delta = [abs(votes["A"][i]-votes["B"][i]) for i in ids & oui["AB"]]
        ecarts[b] = dict(n=len(delta), mediane=median(delta) if delta else None,
                         maximum=max(delta, default=None), repartition=dict(sorted(Counter(delta).items())))
    decision = "conditions numériques réunies, isolation et galerie à vérifier" if all(
        bilan["AB"]["conditions_numeriques"].values()) else "arrêt de faisabilité"
    return dict(effectifs=bilan, croisements=croises, rejets=motifs, ecarts_absolus_en_points=ecarts,
                decision_AB=decision, pages_nap=par_page)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("research", type=Path)
    parser.add_argument("--votes", type=Path, nargs=2, metavar=("A", "B"), help="deux lectures déjà gelées")
    parser.add_argument("--detail", action="store_true", help="inclure les 515 fiches, sans rang de permutation")
    args = parser.parse_args()
    try:
        bilan, jac, paires, dessins = population(args.research)
        ordres = {a: permutation(dessins, a) for a in "AB"}
        resultat = dict(population=bilan, sha256_ordres_lf=PERMUTATIONS)
        votes = {}
        if args.votes:
            verifier(not args.votes[0].samefile(args.votes[1]), "même fichier soumis deux fois")
            bruts = {a: f.read_bytes() for a, f in zip("AB", args.votes)}
            codes = {a: decoder(bruts[a], a) for a in "AB"}
            votes = {a: dict(zip(ordres[a], codes[a])) for a in "AB"}
            verifier(all(set(votes[a]) == set(dessins) for a in "AB"), "votes non bijectifs")
            resultat.update(sha256_votes={a: empreinte(bruts[a]) for a in "AB"},
                            series_de_codes_identiques=codes["A"] == codes["B"],
                            **analyser(jac, paires, votes))
        if args.detail:
            resultat["dessins"] = [
                dict(item=i, livre=x["book"], sujet=x["match"], page=x["label"], partie=x["part"],
                     cible=x["match"] in paires, **{a: serie[i] for a, serie in votes.items()})
                for i, x in sorted(dessins.items())]
        print(json.dumps(resultat, indent=2, ensure_ascii=False))
    except (ValueError, OSError, csv.Error, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

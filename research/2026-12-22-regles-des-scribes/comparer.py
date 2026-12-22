#!/usr/bin/env python3
"""Décisions par main, puis mêmes mesures sur des textes dont on connaît la fabrication.

    python3 -B comparer.py              lit REGLES.json, écrit COMPARAISON.json
    python3 -B comparer.py --verifier   recalcule et compare avec COMPARAISON.json

Textes : procédé de copie de l'étude 79, version 4, réglé sur A ou sur B (20 tirages chacun),
texte publié de Timm et Schinner, livre 16 de Pline. Bibliothèque standard seule, aucun réseau.
"""
import json, os, re, sys
from multiprocessing import Pool

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import regles as R          # noqa: E402

FAB = os.path.join(R.RACINE, "research/2026-12-19-fabrication")
GRAINES = range(3001, 3021)
REGLAGES = {"A": "REGLAGES4_A.json", "B": "REGLAGES4b.json"}
SANS_PARAGRAPHE = {"debut_de_paragraphe_ptkf", "premiere_ligne_pf", "suite_ou_cloture_mg"}
SANS_EVA = {"q_au_debut", "o_apres_q", "n_a_la_fin", "m_a_la_fin", "q_apres_y", "debut_de_ligne_dys", "fin_de_ligne_mg"}
# règle, mesures, côté attendu, valeur sans effet (nombre, ou nom d'une autre mesure du même texte)
REGLES = [
    ("q ouvre le mot, o le suit", ("q_au_debut", "o_apres_q"), ">", 0.9),
    ("n et m ferment le mot", ("n_a_la_fin", "m_a_la_fin"), ">", 0.9),
    ("ordre fixe des signes dans le mot", ("ordre_des_signes",), ">", "pline"),
    ("la fin d'un mot règle le début du suivant", ("raccord_dans_la_ligne",), ">", 0.5),
    ("ce raccord s'affaiblit au retour à la ligne", ("raccord_au_retour",), "<", "raccord_dans_la_ligne"),
    ("ce raccord s'affaiblit au passage d'un dessin", ("raccord_au_dessin",), "<", "raccord_dans_la_ligne"),
    ("q plus fréquent après y", ("q_apres_y",), ">", 0),
    ("d, y et s ouvrent les lignes", ("debut_de_ligne_dys",), ">", 0),
    ("premier mot de la ligne plus long", ("premier_mot_longueur",), ">", 0),
    ("dernier mot de la ligne plus court", ("dernier_mot_longueur",), "<", 0),
    ("deux lignes de suite évitent le même premier signe", ("meme_debut_deux_lignes",), "<", 1),
    ("m et g finissent les lignes", ("fin_de_ligne_mg",), ">", 0),
    ("m et g plus rares quand le paragraphe s'arrête", ("suite_ou_cloture_mg",), ">", 0),
    ("p, t, k et f ouvrent les paragraphes", ("debut_de_paragraphe_ptkf",), ">", 0),
    ("p et f dans la première ligne du paragraphe", ("premiere_ligne_pf",), ">", 0),
    ("mots voisins presque identiques", ("voisins_proches",), ">", 1),
    ("mots voisins identiques", ("voisins_identiques",), ">", 1),
]
DYS, MG, PTKF, PF = {"d", "y", "s"}, {"m", "g"}, {"p", "t", "k", "f"}, {"p", "f", "cph", "cfh"}


# ------------------------------------------------------------ mise en forme

def ligne(page, feuille, num, mots, debut, suite):
    return dict(page=page, feuille=feuille, langue=None, main="0", num=num, genre="P0", debut=debut, fin=False,
                debut_net=True, fin_nette=True, mots=mots, seps=["."] * (len(mots) - 1), suite=suite, retour=False)


def assembler(pages):
    """pages = [(nom, feuille, [(début de paragraphe ?, [mots en signes])])] -> lignes au format de regles.py."""
    lignes = []
    for nom, feuille, contenu in pages:
        for k, (para, mots) in enumerate(contenu):
            L = ligne(nom, feuille, k + 1, mots, para, k > 0 and not para)
            if k:
                lignes[-1]["retour"], lignes[-1]["fin"] = L["suite"], not L["suite"]
            lignes.append(L)
        lignes[-1]["fin"] = True
    return lignes


def feuilles_zl(groupe):
    """Pages ZL du groupe, dans l'ordre du fichier, avec leur feuille pliée."""
    with open(os.path.join(R.RACINE, R.FICHIERS["ZL"]), encoding="utf-8") as f:
        for l in f:
            m = re.match(r"<(f\w+)>\s+<!(.*)>", l)
            if m:
                v = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
                if v.get("L") == groupe:
                    yield m.group(1), v.get("Q", "?") + v.get("B", m.group(1))


def charger_procede():
    """Programmes d'origine de l'étude 79, importés sans modification."""
    if FAB not in sys.path:
        sys.path.insert(0, FAB)
    argv, sys.argv = sys.argv, [sys.argv[0]]
    os.environ.setdefault("SECTION", "A")
    import fabriquer3 as F3, fabriquer4 as F4
    sys.argv = argv
    return F3, F4


def procede(groupe, graine):
    F3, F4 = charger_procede()
    with open(os.path.join(FAB, REGLAGES[groupe]), encoding="utf-8") as f:
        reglages = json.load(f)
    mep, reserve, _, marques = F4.section(groupe, reglages["reserve"])
    F3.CHAINE.clear(); F3.CHAINE.update(F3.apprendre(reserve))
    pages = F4.fabriquer(mep, reserve, reglages, marques, graine)
    # F4.section retire les pages de moins de deux lignes : on retrouve leur nom avec le même filtre
    brutes = [p for p in F4.D.lire(os.path.join(F4.D.RACINE, R.FICHIERS["ZL"])) if p["langue"] == groupe]
    noms = list(feuilles_zl(groupe))
    assert len(noms) == len(brutes)
    noms = [n for n, p in zip(noms, brutes) if sum(any(l) for _, l in p["lignes"]) >= 2]
    assert len(noms) == len(pages) == len(mep)
    return assembler([(n, f, [(para, [R.signes(w) for w in l]) for (_, para), l in zip(m, p)])
                      for (n, f), m, p in zip(noms, mep, pages)])


def timm():
    """1 200 lignes, pages de 29 lignes d'après l'en-tête du fichier. Aucun paragraphe annoncé."""
    with open(os.path.join(R.RACINE, "voynich_phase6/data/timm_generated_text.txt"), encoding="utf-8") as f:
        l = [x.split() for x in f if x.strip() and not x.startswith("#")]
    return assembler([(f"t{i // 29}", f"t{i // 29}", [(k == 0, [R.signes(w) for w in x]) for k, x in enumerate(l[i:i + 29])])
                      for i in range(0, len(l), 29)])


def pline():
    """Prose latine. Un signe = une lettre. Les lignes sont celles de l'édition, pas d'un scribe."""
    charger_procede()
    from commun import normaliser
    pages, courant, para = [], [], True
    with open(os.path.join(R.RACINE, "voynich_20261028/controls/input/nathist_book16.txt"), encoding="utf-8") as f:
        for x in f:
            if re.fullmatch(r"\s*[\dIVXLC. ]*\s*", x):            # ligne vide ou numéro de chapitre
                para = para or bool(x.strip())
                continue
            mots = [tuple(w) for w in map(normaliser, x.split()) if w]
            if mots:
                courant.append((para or not courant, mots)); para = False
            if len(courant) == 30:
                pages.append(courant); courant = []
    if len(courant) > 1:
        pages.append(courant)
    return assembler([(f"p{i}", f"p{i}", c) for i, c in enumerate(pages)])


# ---------------------------------------------------------------- mesures

def par_moities(lignes):
    """Tables d'ordre et de raccord apprises sur une feuille sur deux, essayées sur les autres, puis l'inverse."""
    ordre = {f: i for i, f in enumerate(sorted({L["feuille"] for L in lignes}))}
    o, j, t, z = {}, {}, {}, {}
    for h in (0, 1):
        ici = [L for L in lignes if ordre[L["feuille"]] % 2 == h]
        la = [L for L in lignes if ordre[L["feuille"]] % 2 != h]
        to, tj = R.table_ordre(la), R.table_jonction(la)
        o.update(R.ordre(ici, to)); j.update(R.deux_choix(R.jonctions(ici), tj))
        t.update(R.deux_choix(R.retours(ici), tj)); z.update(R.deux_choix(R.jonctions(ici, "|"), tj))
    return o, j, t, z


def comptes(lignes):
    o, j, t, z = par_moities(lignes)
    return {
        "q_au_debut": (R.place_du_signe(lignes, "q", "debut"), R.part), "o_apres_q": (R.signe_apres(lignes, "q", "o"), R.part),
        "n_a_la_fin": (R.place_du_signe(lignes, "n", "fin"), R.part), "m_a_la_fin": (R.place_du_signe(lignes, "m", "fin"), R.part),
        "ordre_des_signes": (o, R.part), "raccord_dans_la_ligne": (j, R.part),
        "raccord_au_retour": (t, R.part), "raccord_au_dessin": (z, R.part),
        "q_apres_y": (R.apres(R.jonctions(lignes), {"y"}, {"q"}), R.ecart),
        "debut_de_ligne_dys": (R.debut_de_ligne(lignes, DYS), R.ecart),
        "premier_mot_longueur": (R.longueur(lignes, "premier"), R.ecart), "dernier_mot_longueur": (R.longueur(lignes, "dernier"), R.ecart),
        "meme_debut_deux_lignes": (R.meme_debut(lignes), R.part),
        "fin_de_ligne_mg": (R.fin_de_ligne(lignes, MG, "milieu"), R.ecart), "suite_ou_cloture_mg": (R.fin_de_ligne(lignes, MG, "cloture"), R.ecart),
        "debut_de_paragraphe_ptkf": (R.debut_de_paragraphe(lignes, PTKF), R.ecart), "premiere_ligne_pf": (R.premiere_ligne(lignes, PF), R.ecart),
        "voisins_proches": (R.voisins(lignes, "proches"), R.part), "voisins_identiques": (R.voisins(lignes, "identiques"), R.part),
    }


def travail(tache):
    quoi, g, graine = tache
    lignes = {"procede": lambda: procede(g, graine), "timm": timm, "pline": pline,
              "ZL": lambda: [L for L in R.lire("ZL") if R.dans(L, g)], "IT": lambda: [L for L in R.lire("IT") if R.dans(L, g)]}[quoi]()
    c = comptes(lignes)
    if quoi == "procede":                      # valeurs seules : la dispersion vient des 20 tirages
        r = {}
        for m, (d, f) in c.items():
            tot = [sum(x[i] for x in d.values()) for i in range(len(next(iter(d.values()))))] if d else None
            v = f(tot) if tot else None
            r[m] = None if v is None else round(v, 4)
    else:
        r = {m: R.bilan(d, f, R.GRAINE, ["n%d" % i for i in range(4)]) for m, (d, f) in c.items()}
        r = {m: None if not v or v["effet"] is None else {"effet": v["effet"], "ic95": v["ic95"]} for m, v in r.items()}
        for m in {"timm": SANS_PARAGRAPHE, "pline": SANS_EVA | SANS_PARAGRAPHE}.get(quoi, ()):
            r[m] = None
    return tache, len(lignes), sum(len(L["mots"]) for L in lignes), r


# --------------------------------------------------------------- décisions

def cote(ic, sens, borne):
    """L'intervalle est-il entièrement du côté attendu ?"""
    if ic is None or borne is None:
        return None
    b = borne if isinstance(borne, (int, float)) else borne[1 if sens == ">" else 0]
    return ic[0] > b if sens == ">" else ic[1] < b


def suivie(texte, mesures, sens, sans, pline_ic):
    """True, False, ou None si l'on doit s'abstenir."""
    r = []
    for m in mesures:
        x = texte.get(m)
        ic = x["ic95"] if x else None
        borne = pline_ic if sans == "pline" else sans if not isinstance(sans, str) else (texte.get(sans) or {}).get("ic95")
        r.append(cote(ic, sens, borne))
    return None if None in r else all(r)


def tout():
    with open(os.path.join(ICI, "REGLES.json"), encoding="utf-8") as f:
        mains = json.load(f)["tableau"]
    taches = [("procede", g, s) for g in "AB" for s in GRAINES] + [("timm", "", 0), ("pline", "", 0)]
    taches += [(t, g, 0) for t in ("ZL", "IT") for g in "AB"]
    seuls, tirages, tailles = {}, {"A": {}, "B": {}}, {}
    with Pool(min(4, os.cpu_count() or 1)) as p:
        for (quoi, g, s), nl, nm, r in p.imap(travail, taches):
            if quoi == "procede":
                tirages[g][s] = r
            else:
                seuls[(quoi + " " + g).strip()] = r
            tailles.setdefault((quoi + " " + g).strip(), {"lignes": nl, "mots": nm})
    ic_pline = seuls["pline"]["ordre_des_signes"]["ic95"]
    par_main, compare = {}, {}
    for nom, mesures, sens, sans in REGLES:
        d = {}
        for h in "12345":
            a, b = (suivie(mains[t][h], mesures, sens, sans, ic_pline) for t in ("ZL", "IT"))
            d[h] = "pas assez de feuilles" if a is None or b is None else "suivie" if a and b else "non montrée"
        d["commune aux mains 1, 2 et 3"] = all(d[h] == "suivie" for h in "123")
        par_main[nom] = d
        c = {}
        for t in ("timm", "pline"):
            s = suivie(seuls[t], mesures, sens, sans, ic_pline) if not (t == "pline" and sans == "pline") else None
            c[t] = {"meme_sens": s, "valeurs": {m: seuls[t][m] for m in mesures}}
        for g in "AB":
            v = {m: [tirages[g][s][m] for s in GRAINES] for m in mesures}
            if any(x is None for y in v.values() for x in y):
                c["procédé " + g] = {"meme_sens": None, "valeurs": None}
                continue
            seuil = [tirages[g][s][sans] if isinstance(sans, str) and sans != "pline" else ic_pline[1] if sans == "pline" else sans for s in GRAINES]
            bon = [all((v[m][i] > seuil[i]) if sens == ">" else (v[m][i] < seuil[i]) for m in mesures) for i in range(len(seuil))]
            c["procédé " + g] = {
                "meme_sens": sum(bon), "tirages": len(bon),
                "meme_force": all(min(v[m]) <= seuls["ZL " + g][m]["effet"] <= max(v[m]) for m in mesures),
                "valeurs": {m: {"min": min(v[m]), "mediane": sorted(v[m])[len(bon) // 2], "max": max(v[m]), "manuscrit_ZL": seuls["ZL " + g][m]["effet"],
                                "manuscrit_IT": seuls["IT " + g][m]["effet"]} for m in mesures}}
        compare[nom] = c
    return {"graines": [GRAINES[0], GRAINES[-1]], "tailles": tailles, "decisions_par_main": par_main, "comparaison": compare,
            "manuscrit_par_moities": {k: v for k, v in seuls.items() if k[:2] in ("ZL", "IT")}}


if __name__ == "__main__":
    chemin = os.path.join(ICI, "COMPARAISON.json")
    r = json.loads(json.dumps(tout()))
    if "--verifier" in sys.argv:
        with open(chemin, encoding="utf-8") as f:
            ok = json.load(f) == r
        print("COMPARAISON.json identique" if ok else "COMPARAISON.json DIFFÉRENT")
        sys.exit(not ok)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1); f.write("\n")
    print("COMPARAISON.json écrit")

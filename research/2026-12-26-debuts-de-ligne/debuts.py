#!/usr/bin/env python3
"""Mots de début de ligne : signe ajouté ou mot choisi ? usage : debuts.py sortie.json"""
import collections, json, math, os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.join(ICI, "../..")
SIGNES = re.compile(r"cth|ckh|cph|cfh|ch|sh|iii|ii|eee|ee|[a-z]")


def lire(chemin):
    """pages : dict(langue, lignes=[(debut_de_paragraphe, [mots])])."""
    pages = []; page = None
    for l in open(chemin, encoding="latin-1"):
        m = re.match(r"<(f\w+)>\s+<!(.*)>", l)
        if m:
            lang = re.search(r"\$L=(\w)", m.group(2)); page = dict(langue=lang.group(1) if lang else "?", lignes=[]); pages.append(page); continue
        m = re.match(r"<(f\w+)\.(\d+\w*),([^>]*)>\s*(.*)", l)
        if not m or page is None or m.group(3)[1:2] != "P": continue
        t = m.group(4); para = "<%>" in t
        t = re.sub(r"<![^>]*>", "", t); t = re.sub(r"<[^>]*>", " ", t); t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = t.replace("{", "").replace("}", ""); t = re.sub(r"@\d+;?", "?", t).replace(",", " "); t = re.sub(r"[.\s]+", " ", t).strip()
        mots = [w.replace("!", "").replace("%", "") for w in t.split(" ")]; mots = [w if re.fullmatch(r"[a-z]+", w) else None for w in mots if w]
        if mots: page["lignes"].append((para, mots))
    return pages


def roles(pages):
    out = collections.defaultdict(list)
    for p in pages:
        for para, l in p["lignes"]:
            for j, w in enumerate(l):
                if not w: continue
                if j == 0 and len(l) > 1: out["paragraphe" if para else "debut"].append(w)
                elif 0 < j < len(l) - 1: out["ordinaire"].append(w)
    return out


def chaine2(formes):
    c = collections.defaultdict(collections.Counter); A = set()
    for w in formes:
        s = ["^", "^"] + SIGNES.findall(w) + ["$"]; A.update(s)
        for i in range(2, len(s)): c[(s[i - 2], s[i - 1])][s[i]] += 1
    def p(w):
        s = ["^", "^"] + SIGNES.findall(w) + ["$"]; lp = 0
        for i in range(2, len(s)):
            k = c.get((s[i - 2], s[i - 1]), {}); lp += math.log2((k.get(s[i], 0) + 0.05) / (sum(k.values()) + 0.05 * len(A)))
        return 2 ** lp
    return p


def etudier(pages):
    moities = [roles(pages[0::2]), roles(pages[1::2])]; out = {}
    tous = roles(pages)
    prem = lambda w: SIGNES.findall(w)[0]
    fo = collections.Counter(map(prem, tous["ordinaire"])); no = sum(fo.values())
    for role in ("debut", "paragraphe"):
        f = collections.Counter(map(prem, tous[role])); n = sum(f.values())
        out[f"premiers_signes_{role}"] = [dict(signe=s, part=round(c / n, 3), part_ordinaire=round(fo[s] / no, 3)) for s, c in f.most_common(8)]
    out["effectifs"] = {r: len(tous[r]) for r in ("debut", "paragraphe", "ordinaire")}
    ex = collections.defaultdict(lambda: [0, 0, 0]); bits = collections.defaultdict(lambda: collections.defaultdict(float)); nb = collections.Counter()
    for a, b in ((0, 1), (1, 0)):
        tr, te = moities[a], moities[b]; Vo = collections.Counter(tr["ordinaire"]); No = sum(Vo.values()); secours = chaine2(set(tr["ordinaire"]) | set(tr["debut"]) | set(tr["paragraphe"]))
        par_signe = collections.Counter(prem(w) for w in tr["ordinaire"])
        for role in ("debut", "paragraphe", "ordinaire"):
            for w in te[role]:
                s = SIGNES.findall(w); e = ex[role]; e[0] += 1; e[1] += w in Vo; e[2] += len(s) > 1 and "".join(s[1:]) in Vo
        fo_tr = collections.Counter(prem(w) for w in tr["ordinaire"]); n_o = sum(fo_tr.values())
        for role in ("debut", "paragraphe"):
            fd = collections.Counter(prem(w) for w in tr[role]); nd = sum(fd.values())
            if not nd: continue
            exces = {s: max(0.0, fd[s] / nd - fo_tr[s] / n_o) for s in fd}; z = sum(exces.values()) or 1
            for w in te[role]:
                s = SIGNES.findall(w); s0 = s[0]; reste = "".join(s[1:]); sec = secours(w)
                p_ord = Vo[w] / No
                p_cho = (fd[s0] + 0.5) / (nd + 0.5 * 40) * (Vo[w] / par_signe[s0] if par_signe[s0] else 0.0)
                p_ajo = exces.get(s0, 0) / z * (Vo[reste] / No if reste else 0.0)
                for nom, p in (("ordinaire", p_ord), ("mot_choisi", p_cho), ("signe_ajoute", p_ajo), ("melange", 0.5 * p_cho + 0.5 * p_ajo)):
                    bits[role][nom] -= math.log2(0.99 * p + 0.01 * sec)
                nb[role] += 1
    out["existence"] = {r: dict(mots=e[0], forme_entiere=round(e[1] / e[0], 3), sans_premier_signe=round(e[2] / e[0], 3)) for r, e in ex.items()}
    out["prediction_bits_par_mot"] = {r: {k: round(v / nb[r], 2) for k, v in d.items()} for r, d in bits.items()}
    return out


if __name__ == "__main__":
    res = {}
    for tr, f in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
        pages = lire(os.path.join(RACINE, "voynich_20261028/data", f))
        for L in "BA":
            r = etudier([p for p in pages if p["langue"] == L]); res[f"{tr}_{L}"] = r
            print(tr, L, r["effectifs"]); print("  existence", r["existence"]); print("  prédiction", r["prediction_bits_par_mot"])
            print("  débuts:", [(x["signe"], x["part"], x["part_ordinaire"]) for x in r["premiers_signes_debut"]])
            print("  paragraphes:", [(x["signe"], x["part"], x["part_ordinaire"]) for x in r["premiers_signes_paragraphe"]])
    json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)

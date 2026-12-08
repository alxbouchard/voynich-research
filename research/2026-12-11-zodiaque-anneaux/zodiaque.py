"""Lecture des étiquettes du zodiaque avec leur anneau, d'après les commentaires du transcripteur (ZL)."""
import os, re
ICI = os.path.dirname(os.path.abspath(__file__))
ZL = os.path.join(ICI, "../../voynich_20261028/data/ZL3b-n.txt")


def anneau_de(commentaire):
    c = commentaire.lower()
    if "central" in c: return "centre"
    if "top row" in c: return "haut"
    if "middle" in c or "second ring" in c: return "milieu"
    if "outer" in c: return "exterieur"
    if "inner" in c: return "interieur"
    return None


def lire():
    """Liste de dict(page, locus, anneau, heure, mots)."""
    out = []; page = None; zod = False; anneau = None
    for l in open(ZL, encoding="latin-1"):
        m = re.match(r"<(f\w+)>\s+<!(.*)>", l)
        if m:
            page = m.group(1); zod = "$I=Z" in m.group(2); anneau = None; continue
        if not zod: continue
        if l.startswith("#"):
            if "label" in l.lower() or re.match(r"#\s*(inner|outer|middle|top row|central)", l.lower()):
                a = anneau_de(l)
                if a: anneau = a
            continue
        m = re.match(r"<(f\w+)\.(\d+\w*),.Lz>\s*(?:<!(\d\d:\d\d)>)?(.*)", l)
        if not m: continue
        t = re.sub(r"<[^>]*>", "", m.group(4)); t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = t.replace("{", "").replace("}", "").replace(",", ".").replace("!", "").replace("%", "")
        mots = [w for w in re.split(r"[.\s]+", t) if w]
        out.append(dict(page=page, locus=m.group(2), anneau=anneau, heure=m.group(3), mots=mots,
                        lisible=bool(mots) and all(re.fullmatch(r"[a-z]+", w) for w in mots)))
    return out


if __name__ == "__main__":
    import collections
    E = lire(); c = collections.Counter((e["page"], e["anneau"]) for e in E)
    pages = []
    for e in E:
        if e["page"] not in pages: pages.append(e["page"])
    for p in pages:
        print(p, {a: n for (q, a), n in c.items() if q == p}, "illisibles", sum(1 for e in E if e["page"] == p and not e["lisible"]))
    print(len(E))

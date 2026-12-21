"""Lecteur minimal des transcriptions IVTFF ZL3b et IT2a du dépôt. Bibliothèque standard seulement.

Écrit pour cette étude sans reprendre les lecteurs existants du dépôt.
"""
import collections
import hashlib
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "voynich_20261028" / "data"
SOURCES = {
    "ZL": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "IT": ("IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
}
PAGE = re.compile(r"<(f[^.>]+)>\s*<!\s*(.*?)>")
LOCUS = re.compile(r"<(f[^.>]+)\.(\d+),(.)(\w\w)(?:;\w)?>\s*(.*)$")
FOLIO = re.compile(r"f(\d+)([rv])\d*$")
lisible = re.compile(r"[a-z]+").fullmatch


def nettoyer(s):
    s = re.sub(r"<!.*?>", "", s)                               # commentaires
    s = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", s)              # première lecture proposée
    s = re.sub(r"\{([^}]*)\}", lambda m: m[1], s)              # ligatures
    s = re.sub(r"@\d+;", "?", s)                               # signes rares
    return s.replace("'", "")


def charger(edition, virgule="."):
    """Métadonnées par panneau, ordre des panneaux et lignes de paragraphe.

    Chaque ligne donne ses segments, séparés par les dessins, et ses marques de début et de fin
    de paragraphe. `virgule` décide si un espace douteux sépare ("."), ou réunit ("") deux groupes.
    """
    nom, attendu = SOURCES[edition]
    brut = (DATA / nom).read_bytes()
    if hashlib.sha256(brut).hexdigest() != attendu:
        raise ValueError(f"{nom} : empreinte inattendue")
    meta, ordre, lignes = {}, [], []
    for ligne in brut.decode("latin-1").splitlines():
        m = PAGE.match(ligne)
        if m:
            meta[m[1]] = dict(re.findall(r"\$(\w)=(\S)", m[2]))
            ordre.append(m[1])
            continue
        m = LOCUS.match(ligne)
        if not m or m[4] not in ("P0", "P1", "Pt"):
            continue
        texte = m[5]
        debut, fin = "<%>" in texte, "<$>" in texte
        texte = nettoyer(texte).replace("<%>", "").replace("<$>", "")
        texte = re.sub(r"<[-~]+>", "|", texte)
        texte = re.sub(r"<.*?>", "", texte).replace(",", virgule)
        segments = [[g for g in p.split(".") if g] for p in texte.split("|")]
        segments = [p for p in segments if p]
        if segments:
            lignes.append(dict(page=m[1], num=int(m[2]), segments=segments, debut=debut, fin=fin))
    for i, l in enumerate(lignes):
        s = lignes[i + 1] if i + 1 < len(lignes) else None
        l["suite"] = s if s and s["page"] == l["page"] and not l["fin"] and not s["debut"] else None
    return meta, ordre, lignes


def mots(ligne):
    return [g for s in ligne["segments"] for g in s]


def largeur(ligne):
    """Nombre de caractères EVA et d'espaces. Approximation, sans mesure sur la photo."""
    return sum(len(g) + 1 for g in mots(ligne))


def feuille(meta, page):
    """Feuille pliée, désignée par le cahier et le numéro de bifeuillet de l'en-tête IVTFF."""
    return meta[page]["Q"] + meta[page].get("B", "?")


def temoin(chemin):
    """Mots d'un texte témoin du dépôt, minuscules sans accents."""
    s = (ROOT / chemin).read_text(encoding="utf-8", errors="ignore").lower()
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode()
    return re.findall(r"[a-z]+", s)


def quantiles(valeurs, bas=.025, haut=.975):
    v = sorted(valeurs)
    return [v[int(bas * (len(v) - 1))], v[int(haut * (len(v) - 1) + .999999)]]


def grouper(paires):
    d = collections.defaultdict(list)
    for k, v in paires:
        d[k].append(v)
    return d

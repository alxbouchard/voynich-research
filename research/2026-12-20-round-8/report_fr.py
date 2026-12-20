"""Render two French pages and an English chart from the locked predictions.

Run with Python 3 and ReportLab from this directory. No network, images or
additional input data. Typography uses system fonts, which can vary by machine.
"""
from csv import DictReader
from json import loads
from pathlib import Path
from statistics import median
import subprocess
import tempfile
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont

BASE = Path(__file__).resolve().parent
P = "Voynich-Round-8-2026-12-20"
GIT = "https://github.com/alxbouchard/voynich-research/"
LINKS = [
    ("Protocole", "db23e5610c249c0c7de3846672a260a948261ea2", "PROTOCOL.md"),
    ("Seuil", "1407146353ecae3d3b730d7d24c7c4a070eb77c6", "development/threshold.json"),
    ("Prédictions", "af4282d1abda7305c59f9756653761f52eb33a0b", "blind/predictions.jsonl"),
    ("Résultats", "b51ed2f358b025d310f90f8f7948a85e6435c143", "results/controls.json"),
]
FAM = ("first", "independent", "formula", "last")
FR = ["Premier retouché", "Mot choisi à part", "Formule répétée", "Dernier retouché"]
EN = ["First word altered", "Separate first word", "Recurring formula", "Last word altered"]


def js(rel):
    return loads((BASE / rel).read_text("utf8"))


controls = js("results/controls.json")
desc = js("results/descriptive.json")
threshold = js("development/threshold.json")["threshold"]
assert not controls["passed"] and not js("results/verdict.json")["scored"]
with (BASE / "results/scores.csv").open(encoding="utf8", newline="") as f:
    rows = list(DictReader(f))
scores = [sorted(float(r["S"]) for r in rows if r["method"] == m) for m in FAM]
counts = [sum(s > threshold for s in family) for family in scores]
assert counts == [200, 15, 14, 0] and all(len(v) == 200 for v in scores)
assert all(controls["families"][m]["positive"] == n for m, n in zip(FAM, counts))
assert min(scores[0]) > max(max(v) for v in scores[1:])
assert desc["paired_independent_and_formula"]["both"] == 14


def fonts():
    for folder, files in [
        ("/System/Library/Fonts/Supplemental", ["Georgia", "Georgia Bold", "Arial", "Arial Bold"]),
        ("/usr/share/fonts/truetype/liberation2", ["LiberationSerif-Regular", "LiberationSerif-Bold",
                                                   "LiberationSans-Regular", "LiberationSans-Bold"]),
    ]:
        paths = [Path(folder) / (f + ".ttf") for f in files]
        if all(p.exists() for p in paths):
            for k, file in zip("SBAN", paths):
                fm.registerFont(TTFont(k, str(file)))
            return
    raise ValueError("Georgia + Arial, or Liberation 2 serif and sans regular and bold required.")


fonts()
W, H = 612, 816
X, R = 42, 570
paper, ink, green = "#FBF8EF", "#132F32", "#006858"
red, muted, gold = "#A03825", "#475F5D", "#E6BD78"
line, pale, cream = "#CCD7CD", "#E6EEE6", "#FFFDF7"
colors = [green, red, red, muted]
out = Canvas(str(BASE / (P + ".pdf")), pagesize=(W, H), pageCompression=1, invariant=1)
out.setTitle("Voynich | La trace du premier mot")
out.setAuthor("Astra • Voynich Research | Alex Bouchard")
out.setSubject("Round 8 • Une épreuve sur 800 livres simulés")


def rect(x, y, width, height, c):
    out.setFillColor(HexColor(c))
    out.rect(x, H-y-height, width, height, fill=1, stroke=0)


def rule(x, y, x2, y2, color=line, weight=.75):
    out.setStrokeColor(HexColor(color))
    out.setLineWidth(weight)
    out.line(x, H-y, x2, H-y2)


def dot(x, y, radius, c):
    out.setFillColor(HexColor(c))
    out.circle(x, H-y, radius, fill=1, stroke=0)


def put(x, y, s, face="A", size=11, c=ink, align="left", maxw=None):
    width = fm.stringWidth(s, face, size)
    x -= {"left": 0, "center": width / 2, "right": width}[align]
    if x < 24 or x + width > W-24 or (maxw and width > maxw):
        raise ValueError((s, width, x, maxw))
    out.setFont(face, size)
    out.setFillColor(HexColor(c))
    out.drawString(x, H-y, s)
    return width


def block(y, lines, size=11.4, lead=16.0, c=ink, x=X, maxw=R-X, face="A"):
    for i, s in enumerate(lines):
        put(x, y + i*lead, s, face, size, c, maxw=maxw)


def frame(page, tag):
    rect(0, 0, W, H, paper)
    rect(X, 33, 6, 12, green)
    put(X+14, 43, "VOYNICH    /    ROUND 8", "N", 9.1, green)
    put(R, 43, tag, "N", 8.9, muted, "right")
    rule(X, 57, R, 57)
    rule(X, 767, R, 767)
    put(X, 788, "ASTRA   /   VOYNICH RESEARCH      •      20 DÉCEMBRE 2026", "N", 8.1, muted)
    put(R, 788, f"0{page}   /   02", "N", 9, ink, "right")


def fmt(n, places):
    return f"{n:.{places}f}".replace(".", ",").replace("-", "−")


def scale(v, left=174, right=500):
    return left + (v + .43) / .79 * (right-left)


frame(1, "EXPÉRIENCE SUR TEXTES SIMULÉS")
put(X, 105, "La trace du premier mot", "B", 33, maxw=R-X)
block(137, ["Si un scribe recopie quatre mots et modifie seulement le premier,",
            "peut-on reconnaître son geste dans les mots qui entourent les répétitions ?"],
      size=13.7, lead=20, face="S")
rect(X, 180, R-X, 102, ink)
put(X+16, 205, "RÉSULTAT DE L’ÉPREUVE À L’AVEUGLE", "N", 9.1, gold)
put(X+16, 237, "200 détections sur 200", "B", 22, cream)
put(X+16, 261, "Deux autres procédés déclenchent 15 et 14 fausses alertes. La limite était de 10 par groupe.",
    "A", 11.0, cream, maxw=R-X-32)

put(X, 318, "Les 800 scores, du plus faible au plus élevé", "B", 16.3)
put(X, 338, "Chaque trait couvre l’étendue des 200 scores d’un procédé. Le point marque la médiane.",
    "A", 10.55, muted)
put(X, 371, "PROCÉDÉ", "N", 8.6, muted)
put(R, 371, "ALERTES", "N", 8.6, muted, "right")
cut = scale(threshold)
put(cut, 371, "Seuil  +0,0353", "N", 9.4, red, "center")
for tick in [-.4, -.2, 0, .2]:
    x = scale(tick)
    rule(x, 380, x, 537, line, 1.15 if tick == 0 else .55)
    put(x, 552, "0" if tick == 0 else fmt(tick, 1), "A", 9.2, muted, "center")
for i, sv in enumerate(scores):
    y = 400 + 39*i
    c = colors[i]
    put(X, y+3.6, FR[i], "N" if not i else "A", 10.5, ink, maxw=122)
    a, b = scale(sv[0]), scale(sv[-1])
    rule(a, y, b, y, c, 2.3)
    for end in [a, b]:
        rule(end, y-4.5, end, y+4.5, c, 1.35)
    dot(scale(median(sv)), y, 5, paper)
    dot(scale(median(sv)), y, 4.2, c)
    put(R, y+4.1, f"{counts[i]} / 200", "N", 11, c, "right")
out.setDash([3, 2])
rule(cut, 378, cut, 537, red, 1.2)
out.setDash([])
put(R, 552, "Score S", "A", 9.2, muted, "right")
rule(X, 570, R, 570)
put(X, 599, "Pourquoi s’arrêter si le classement est parfait ?", "B", 15.8)
block(625, ["Le plus petit score du premier groupe (0,0806) dépasse le plus grand des trois autres (0,0741).",
            "Nous avons constaté cet écart après avoir ouvert les réponses. Le seuil fixé à l’avance, lui,",
            "laissait passer trop de textes témoins. Le relever ici reviendrait à utiliser les réponses du test."],
      size=11.15, lead=16.3)
rect(X, 682, R-X, 64, pale)
put(X+14, 708, "Le protocole impose l’arrêt avant de calculer le score du Voynich.", "N", 11.7, green)
put(X+14, 728, "La méthode de copie des scribes reste inconnue. Aucun mot n’a reçu de sens vérifié.",
    "A", 11.0, ink, maxw=R-X-28)
out.showPage()

frame(2, "MÉTHODE ET VÉRIFICATION")
put(X, 101, "Ce que le test cherchait", "B", 28.2)
block(130, ["Les lettres représentent des mots fictifs. Si A devient A′, les trois mots B C D restent ensemble.",
            "On cherche si les mots qui les précèdent se ressemblent davantage que ceux qui les suivent."],
      size=11.2)
rect(X, 165, R-X, 122, pale)
put(X+14, 205, "Passage 1", "N", 10.8, ink)
put(X+14, 251, "Passage 2", "N", 10.8, ink)
for i, letters in enumerate([["A", "B", "C", "D", "X"], ["A′", "B", "C", "D", "Y"]]):
    for j, s in enumerate(letters):
        x, y = 158 + j*59, 183+i*46
        rect(x, y, 49, 34, green if j == 0 else cream if j < 4 else ink)
        put(x+24.5, y+23, s, "B", 16.6, cream if j in (0, 4) else ink, "center")
put(479, 207, "Comparer", "N", 10.2, muted)
put(479, 225, "A et A′,", "N", 10.2, green)
put(479, 243, "puis X et Y.", "N", 10.2, ink)
put(X, 316, "Un test en deux temps", "B", 16.6)
block(338, ["Sur 400 livres simulés, nous avons fixé le seuil. Un autre agent a ensuite masqué le procédé",
            "de 800 nouveaux livres, répartis en 200 séries de quatre. Chaque série partage un texte de fond.",
            "Les prédictions étaient publiques avant la révélation des procédés. L’aveugle était interne."],
      size=11.1)
for x, s, align in [(X, "PROCÉDÉ SIMULÉ", "left"), (324, "CIBLE", "right"),
                    (422, "OBSERVÉ", "right"), (R, "INTERVALLE À 95 %", "right")]:
    put(x, 408, s, "N", 8.7, muted, align)
rule(X, 417, R, 417)
for i, method in enumerate(FAM):
    y = 438 + 26*i
    f = controls["families"][method]
    lo, hi = f["wilson95"]
    put(X, y, ["Premier mot retouché", "Premier mot choisi séparément", "Formule de trois mots",
               "Dernier mot retouché"][i], "A", 10.7)
    put(324, y, "Au moins 80 %" if not i else "Au plus 5 %", "A", 10.4, ink, "right")
    rate = fmt(f["proportion"]*100, 1).replace(",0", "")
    put(422, y, rate + " %", "N", 11.3, colors[i], "right")
    put(R, y, fmt(lo*100, 2)+" à "+fmt(hi*100, 2)+" %", "A", 10.5, ink, "right")
    rule(X, y+8, R, y+8, line, .5)
block(545, ["Les intervalles de Wilson des deux groupes hors limite incluent 5 %. Leurs taux réels restent",
            "incertains. Les 14 alertes du groupe « formule » touchent les mêmes séries que 14 des 15 alertes",
            "du groupe « premier mot choisi séparément ». Ces erreurs se concentrent sur 15 textes de fond."],
      size=10.65, lead=15.6, c=muted)
put(X, 615, "Ce qui vient du manuscrit", "B", 16.6)
block(638, ["Dans le groupe B, deux transcriptions du même manuscrit permettent de retenir 43 paires de",
            "passages sur 17 bifeuillets. Elles ont guidé le choix des témoins. Les simulations mobilisent",
            "davantage de lignes par livre, en médiane 77 à 78 contre 61. Une validation externe reste à faire."],
      size=11.0, lead=16)
put(X, 708, "CONSULTER LES ÉTAPES SUR GITHUB", "N", 8.9, muted)
for (title, sha, rel), x in zip(LINKS, [X, 177, 295, 441]):
    w = put(x, 735, title+"  ·  "+sha[:7], "N", 9.8, green)
    rule(x, 739, x+w, 739, green, .55)
    out.linkURL(GIT+"blob/"+sha+"/research/2026-12-20-round-8/"+rel,
                (x, H-741, x+w, H-723), relative=0, thickness=0)
out.showPage()
out.save()


# Small English graphic for the summary. Vertical offsets only avoid collisions.
# Poppler renders this vector chart to PNG. It is optional for the numerical replay.
W, H = 1200, 826
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "chart.pdf"
    out = Canvas(str(path), pagesize=(W, H), pageCompression=1, invariant=1)
    rect(0, 0, W, H, paper)
    rect(50, 41, 9, 18, green)
    put(71, 57, "VOYNICH    /    ROUND 8     •     800 SIMULATED BOOKS", "N", 18, green)
    put(1150, 57, "20 DEC 2026", "N", 17, muted, "right")
    rule(50, 76, 1150, 76, line, 1.3)
    put(50, 134, "Can we spot a change to the first word?", "B", 42, maxw=1100)
    put(50, 177, "Each dot is one book. Every score to the right of the dashed line triggered an alert.",
        "A", 23, ink, maxw=1100)
    left, right = 289, 944
    bound = scale(threshold, left, right)
    put(50, 235, "HOW THE TEXT WAS MADE", "N", 15.3, muted)
    put(1150, 235, "ALERTS", "N", 15.3, muted, "right")
    put(bound, 235, "Fixed cutoff  +0.0353", "N", 17, red, "center")
    for value in [-.4, -.3, -.2, -.1, 0, .1, .2, .3]:
        x = scale(value, left, right)
        rule(x, 250, x, 647, line, 1.7 if value == 0 else .65)
        put(x, 670, "0" if not value else f"{value:.1f}".replace("-", "−"), "A", 17, muted, "center")
    out.setDash([5, 4])
    rule(bound, 249, bound, 647, red, 1.45)
    out.setDash([])
    put(1150, 670, "Book score", "A", 17, muted, "right")
    for i, values in enumerate(scores):
        y = 297 + 100*i
        put(50, y+7, EN[i], "N" if not i else "A", 21.8, ink, maxw=235)
        put(1150, y+7, f"{counts[i]} / 200", "N", 24, colors[i], "right")
        dots = []
        for value in values:
            x = scale(value, left, right)
            candidates = [0] + [d for j in range(1, 13) for d in [-4.15*j, 4.15*j]]
            shift = next(k for k in candidates if
                         all((x-x0)**2 + (k-y0)**2 >= 4.05**2 for x0, y0 in dots))
            assert abs(shift) < 46
            dots.append((x, shift))
            dot(x, y + shift, 1.9, green if i == 0 else red if value > threshold else muted)
    rect(50, 700, 1100, 97, ink)
    put(72, 739, "All 200 positives outranked every control. Two groups exceeded the 10-alert limit.",
        "N", 22.1, cream, maxw=1054)
    put(72, 773, "We stopped before scoring the Voynich manuscript.", "N", 21.7, gold)
    put(1128, 772, "github.com/alxbouchard/voynich-research", "A", 16.8, cream, "right")
    out.showPage()
    out.save()
    subprocess.run(["pdftoppm", "-scale-to", "1800", "-singlefile", "-png", str(path),
                    str(BASE / "scores")], check=True)

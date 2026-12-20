"""Render two French pages and an English chart from the locked predictions.

Run with Python 3 and ReportLab from this directory. No network, images or
additional input data. Typography uses system fonts, which can vary by machine.
"""
from csv import DictReader
from json import loads
from pathlib import Path
import subprocess
import tempfile
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont

BASE = Path(__file__).resolve().parent
P = "Voynich-Round-8b-2026-12-20"
GIT = "https://github.com/alxbouchard/voynich-research/"
LINKS = [
    ("Protocole", "9c8573d03b8689249c4ee11620b3a20a9fe0bc55", "PROTOCOL.md"),
    ("Prédictions", "d879a409bd1ec76276c023345a40bc7237f02b79", "blind/predictions.jsonl"),
    ("Ouverture", "affa2545182cbfbf25c294ca94cb0791d97525c2", "blind/gate.json"),
    ("Résultats", "837b2b341460dfc824f2e6e3065dd21cf31400d1", "results/verdict.json"),
]
FAM = ("first", "independent", "formula", "last")
FR = ["Premier retouché", "Mot choisi à part", "Formule répétée", "Dernier retouché"]
EN = ["First word altered", "Separate first word", "Recurring formula", "Last word altered"]


def js(rel):
    return loads((BASE / rel).read_text("utf8"))


controls = js("results/controls.json")
comp = js("results/comparison.json")
verdict = js("results/verdict.json")
actual = verdict["full"]
threshold = js("threshold.json")["threshold"]
assert controls["passed"] and verdict["decision"] == "reject_this_setting"
with (BASE / "results/scores.csv").open(encoding="utf8", newline="") as f:
    rows = list(DictReader(f))
scores = [sorted(float(r["S"]) for r in rows if r["method"] == m) for m in FAM]
counts = [sum(s > threshold for s in family) for family in scores]
assert counts == [198, 0, 0, 0] and all(len(v) == 200 for v in scores)
assert all(controls["families"][m]["positive"] == n for m, n in zip(FAM, counts))
assert [comp["previous"]["alerts"][m] for m in FAM] == [200, 13, 12, 0]
assert actual["pairs"] == 43 and actual["types"] == 33 and actual["sheets"] == 17
assert actual["zl"] == round(-5/594, 12) and actual["it"] == round(1/270, 12)
assert sum(a[10] != b[10] for a, b in zip(verdict["details"][::2], verdict["details"][1::2])) == 1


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
colors = [green, muted, muted, muted]
out = Canvas(str(BASE / (P + ".pdf")), pagesize=(W, H), pageCompression=1, invariant=1)
out.setTitle("Voynich | Le premier mot à l’épreuve du manuscrit")
out.setAuthor("Astra • Voynich Research | Alex Bouchard")
out.setSubject("Round 8 bis • 800 nouveaux livres, puis 43 paires de passages du Voynich")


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
    put(X+14, 43, "VOYNICH    /    ROUND 8 BIS", "N", 9.1, green)
    put(R, 43, tag, "N", 8.9, muted, "right")
    rule(X, 57, R, 57)
    rule(X, 767, R, 767)
    put(X, 788, "ASTRA   /   VOYNICH RESEARCH      •      20 DÉCEMBRE 2026", "N", 8.1, muted)
    put(R, 788, f"0{page}   /   02", "N", 9, ink, "right")


def fmt(n, places):
    return f"{n:.{places}f}".replace(".", ",").replace("-", "−")



def axis(v, left, right):
    return left + (v + .36)/.72*(right-left)


def ranges(left, right, y, step, size=1, english=False):
    # The segments show central 95% empirical book-score intervals, not uncertainty on a mean.
    top, bottom = y-.58*step, y+3.58*step
    for v in [-.3, -.2, -.1, 0, .1, .2, .3]:
        x = axis(v, left, right)
        rule(x, top, x, bottom, line, .95*size if not v else .55*size)
        tick = "0" if v == 0 else fmt(v, 1)
        put(x, bottom+16*size, tick.replace(",", ".") if english else tick,
            "A", 9*size, muted, "center")
    for i, arm in enumerate(FAM):
        row = controls["families"][arm]["score"]["S"]
        a, b, mid = (axis(row[key], left, right) for key in ("low", "high", "median"))
        pos = y+step*i
        rule(a, pos, b, pos, colors[i], 4.2*size)
        dot(mid, pos, 5.1*size, paper)
        dot(mid, pos, 3.8*size, colors[i])
    x = axis(actual["S"], left, right)
    v = axis(threshold, left, right)
    out.setDash([3.4*size, 2.2*size])
    rule(v, top, v, bottom, muted, 1.05*size)
    out.setDash([])
    rule(x, top, x, bottom, red, 1.65*size)
    put(x-4*size, top-6*size, "Voynich", "N", 9.25*size, red, "right")
    put(v+4*size, top-6*size, "Cutoff" if english else "Seuil", "N", 9.25*size, muted)


frame(1, "TEST À L’AVEUGLE  /  COMPARAISON HISTORIQUE")
put(X, 104, "Le scribe retouchait-il le premier mot ?", "B", 25.3, maxw=R-X)
block(137, ["Le procédé testé consiste à recopier quatre mots et à modifier le premier",
            "en gardant parfois son début. Le manuscrit porte-t-il la trace de ce geste ?"],
      size=13.25, lead=19, face="S")
rect(X, 178, R-X, 105, ink)
put(X+16, 203, "800 NOUVEAUX LIVRES SIMULÉS", "N", 9.2, gold)
put(X+16, 237, "198 sur 200", "B", 23.3, cream)
put(X+276, 237, "0 sur 600", "B", 23.3, cream)
rule(X+256, 211, X+256, 266, muted, .8)
put(X+16, 261, "Livres avec retouche repérés", "A", 11.25, cream)
put(X+276, 261, "Fausses alertes observées", "A", 11.25, cream)
put(X, 320, "Où se situe le Voynich ?", "B", 17.3)
block(342, ["Chaque trait couvre les 95 % centraux des scores d’un procédé. Le point indique sa médiane.",
            "La verticale rouge situe le score du manuscrit. Les nombres d’alertes sont donnés sur 200 livres."],
      size=10.6, lead=15.8, c=muted)
put(X, 394, "PROCÉDÉ", "N", 8.6, muted)
put(R, 394, "ALERTES", "N", 8.6, muted, "right")
ranges(172, 504, 421, 35)
for i, label in enumerate(FR):
    put(X, 425+35*i, label, "N" if i == 0 else "A", 10.8, ink)
    put(R, 425+35*i, str(counts[i]), "N", 11, colors[i], "right")
put(R, 563, "Score S", "A", 9, muted, "right")
rule(X, 582, R, 582)
put(X, 610, "Deux lectures proches de zéro", "B", 15.9)
block(635, ["Le score vaut −0,0084 dans ZL et +0,0037 dans IT. Nous avons retenu le plus faible des deux,",
            "comme prévu. Il se situe loin du seuil de 0,0773 et de la médiane de 0,2094 obtenue quand",
            "le simulateur retouche le premier mot. Les deux autres procédés proches de zéro restent possibles."],
      size=10.95, lead=16.2)
rect(X, 688, R-X, 59, pale)
put(X+13, 712, "Cette version précise de la retouche cadre mal avec les passages étudiés.", "N", 11.3, green)
put(X+13, 732, "D’autres formes de copie restent possibles. Cette épreuve ne détermine le sens d’aucun mot.",
    "A", 10.55, ink, maxw=R-X-26)
out.showPage()

frame(2, "LECTURE DES DONNÉES  /  LIMITES")
put(X, 100, "Ce que le nouveau seuil a changé", "B", 25.2)
block(127, ["Sur le premier lot, nous avons pris le milieu entre le plus faible score positif et le plus haut score",
            "des témoins. Un agent a gardé les réponses du lot suivant jusqu’à la publication des",
            "prédictions. Nous avons ensuite comparé les deux seuils sur ces mêmes 800 nouveaux livres."],
      size=10.95, lead=15.9)
for x, s in [(X, "SUR 200 PAR PROCÉDÉ"), (412, "ANCIEN SEUIL  0,0353"), (R, "NOUVEAU SEUIL  0,0773")]:
    put(x, 192, s, "N", 8.6, muted, "left" if x == X else "right")
rule(X, 201, R, 201)
for i, arm in enumerate(FAM):
    y = 222+24*i
    put(X, y, ["Premier mot retouché", "Premier mot choisi séparément", "Formule répétée",
               "Dernier mot retouché"][i], "A", 10.8)
    put(412, y, str(comp["previous"]["alerts"][arm]), "N", 11, red if i in (1, 2) else muted, "right")
    put(R, y, str(counts[i]), "N", 11.3, green, "right")
    rule(X, y+8, R, y+8, line, .55)
block(324, ["Le nouveau seuil évite 25 fausses alertes et laisse passer deux livres avec retouche. La limite était de",
            "10 fausses alertes par groupe. Un même texte de fond sert aux quatre livres de chaque série.",
            "Zéro erreur observée dans un groupe de 200 reste compatible avec un taux allant jusqu’à 1,88 %",
            "selon l’intervalle de Wilson à 95 %. Cette épreuve reste interne."], size=10.7, lead=15.3, c=muted)
put(X, 412, "Une seule paire explique le changement de signe", "B", 15.8)
block(435, ["Sur 43 paires, 6 changent de graphie autour du passage répété. Une seule change de score.",
            "À la ligne f80v.20, le découpage du mot précédent varie selon la transcription."],
      size=11, lead=16)
rect(X, 468, R-X, 100, pale)
for y, label, a, b in [(492, "f80v.20    ZL", "ysheeyqorar", "ol cheey daiin"),
                       (520, "f80v.20    IT", "ysheey   qorar", "ol cheey daiin"),
                       (548, "f84v.11    ZL et IT", "qoeedy", "ol cheey daiin")]:
    put(X+14, y, label, "N", 9.9, muted)
    put(X+279, y, a, "S", 12.5, ink, "right")
    put(X+300, y, b, "B", 12.35, green)
block(591, ["Dans IT, « qorar » partage son début avec « qoeedy ». Dans ZL, « ysheeyqorar » ne le partage",
            "pas. Les 33 suites distinctes ont chacune le même poids. Cette différence déplace la moyenne",
            "de 0,0121 sans changer la conclusion."], size=10.8, lead=15.6)
block(653, ["Les simulations s’appuient sur 79 lignes en médiane, contre 61 dans le manuscrit. Sans le cahier M,",
            "il ne reste que 14 paires sur les 20 requises. Une validation indépendante reste à faire."],
      size=10.7, lead=15.5, c=muted)
put(X, 706, "VÉRIFIER LES ÉTAPES SUR GITHUB", "N", 8.9, muted)
for (title, sha, rel), x in zip(LINKS, [X, 169, 308, 440]):
    w = put(x, 734, title+"  ·  "+sha[:7], "N", 9.8, green)
    rule(x, 738, x+w, 738, green, .55)
    out.linkURL(GIT+"blob/"+sha+"/research/2026-12-20-round-8b/"+rel,
                (x, H-741, x+w, H-723), relative=0, thickness=0)
out.showPage()
out.save()

W, H = 1200, 817
with tempfile.TemporaryDirectory() as tmp:
    file = Path(tmp) / "score.pdf"
    out = Canvas(str(file), pagesize=(W, H), pageCompression=1, invariant=1)
    rect(0, 0, W, H, paper)
    rect(54, 41, 9, 18, green)
    put(76, 57, "VOYNICH    /    ROUND 8B    •    800 NEW SIMULATED BOOKS", "N", 18, green)
    put(1146, 57, "20 DEC 2026", "N", 17, muted, "right")
    rule(54, 76, 1146, 76, line, 1.25)
    put(54, 137, "Did the scribe change just the first word?", "B", 41.2, maxw=1092)
    put(54, 185, "We detected 198 of 200 simulated cases, with no false alarms in 600 controls.",
        "A", 23.9, ink, maxw=1092)
    put(54, 218, "Then we tested 43 pairs of passages in the Voynich manuscript.", "A", 23.9, ink)
    put(54, 285, "WRITING PROCEDURE", "N", 16, muted)
    put(1146, 285, "ALERTS", "N", 16, muted, "right")
    ranges(314, 984, 349, 76, 2, True)
    for i, label in enumerate(EN):
        put(54, 356+76*i, label, "N" if not i else "A", 21.5, ink, maxw=250)
        put(1146, 356+76*i, f"{counts[i]} / 200", "N", 22.2, colors[i], "right")
    put(1146, 654, "Book score", "A", 17, muted, "right")
    put(54, 694, "Bars show the middle 95% of simulated scores. Dots mark medians. The red line marks the manuscript.",
        "A", 19.2, muted, maxw=1092)
    rect(54, 720, 1092, 71, ink)
    put(74, 763, "The manuscript lacks the expected pattern for this specific first-word edit.",
        "N", 23.8, cream, maxw=1052)
    out.showPage()
    out.save()
    subprocess.run(["pdftoppm", "-scale-to", "1600", "-singlefile", "-png", str(file),
                    str(BASE / "scores")], check=True)

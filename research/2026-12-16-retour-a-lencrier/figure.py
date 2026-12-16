"""Original figure from numerical tables, with no third-party images. Requires Matplotlib."""
from pathlib import Path
import argparse

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle

from common import OUT, rows, groups, require

INK, PAPER, TEAL, RUST, GREY = "#172e3c", "#fbf8f0", "#04655e", "#aa3624", "#52636d"
mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK})


def draw(path):
    results = rows(OUT/"controles.tsv", ("count", "hit"), ("rate",))
    events = rows(OUT/"reperes.tsv", ("column", "index"))
    ranked = rows(OUT/"classements.tsv", ("column", "index", "uncertain"), ("score",))
    primary = groups([r for r in ranked if r["method"] == "forward"], "source", "column")
    matches = {(r["source"], r["column"], r["index"]) for r in events if r["role"] == "target"}
    require(len(primary) == 8 and len(matches) == 9, "unexpected geometry")
    fig = plt.figure(figsize=(12, 8.6), facecolor=PAPER)
    def text(x, y, s, size=10, colour=INK, weight="normal", family="DejaVu Sans", **kwargs):
        fig.text(x, y, s, fontsize=size, color=colour, fontweight=weight, fontfamily=family,
                 va="center", **kwargs)

    def line(x, y, w, h, col):
        fig.add_artist(Rectangle((x, y), w, h, color=col, transform=fig.transFigure, lw=0))
    text(.046, .953, "VOYNICH RESEARCH     /     STUDY 161                                   MATERIAL CONTROLS    •    MODERN EXAMPLES", 10, TEAL, "bold")
    text(.044, .885, "Can a darker stroke reveal a refill?", 28, family="DejaVu Serif")
    text(.047, .828, "Two tests ask different questions. Neither establishes where a Voynich scribe dipped a pen.", 12, GREY)
    line(.046, .791, .91, .0017, INK)
    line(.453, .18, .001, .575, "#c9c6b9")
    text(.046, .748, "01    DIP PEN", 11, RUST, "bold")
    text(.046, .705, "Can we find an injected jump?", 13, INK, "bold")
    text(.046, .663, "Share located within two bins of the known position", 9.6, GREY)
    text(.046, .602, "Fading", 9, GREY)
    text(.119+.235*.8, .602, "80% required", 9.3, RUST, "bold", ha="center")
    for i, row in enumerate(results[:4]):
        y = .552 - i*.069
        col = RUST if i == 3 else "#557487"
        text(.047, y, f"{float(row['amplitude'])*100:.0f}%", 11)
        line(.119, y-.013, .235, .026, "#e0e2dc")
        line(.119, y-.013, row["rate"]*.235, .026, col)
        text(.421, y, f"{row['rate']*100:0.1f}%", 11, col, "bold", ha="right")
    line(.119+.235*.8, .323, .0015, .259, RUST)
    text(.046, .277, "Stopped before scoring real refills", 12.3, RUST, "bold")
    text(.046, .218, "5,835 of 7,701 placements at the strongest fade.\n"
         "One photograph, many overlapping windows.\n"
         "The paper grid itself passed the ink filter.", 10.1, GREY, linespacing=1.5)
    text(.485, .748, "02    BRUSH", 11, TEAL, "bold")
    text(.485, .705, "Where did the artist mark a refill?", 13, INK, "bold")
    text(.485, .663, "Each row is one column, ranked by change in darkness.", 9.6, GREY)
    text(.616, .603, "Largest rise", 9, TEAL, "bold")
    text(.945, .603, "Smallest rise / fall", 9, GREY, ha="right")
    dots = fig.add_axes([.608, .305, .35, .282], frame_on=False)
    dots.axis("off")
    dots.set_xlim(-.55, 12.55)
    dots.set_ylim(-.5, 8.3)
    for j, ((source, col), rr) in enumerate(primary.items()):
        name = {"11407000869": 2012, "11476928604": 2013, "11802647390": 2014}[source]
        rr = sorted(rr, key=lambda r: -r["score"])
        yy = 7.8-j-(j//3)*.35
        text(.485, .305+(yy+.5)*.282/8.8, f"{name}   ·   {col}", 9.4, GREY)
        for z, item in enumerate(rr):
            hit = (source, col, item["index"]) in matches
            dots.scatter([z], [yy], c=TEAL if hit else "#bcc6c7", s=66 if hit else 31,
                         edgecolors="none", marker="D" if hit else "o")
    text(.485, .277, "73 of 74 within-column pairs", 12.3, TEAL, "bold")
    text(.485, .218, "Diamonds mark the nine restarts named by one artist.\n"
         "They outranked unmarked positions in all but one pair.\n"
         "Stroke width alone gave 72 of 74. Pairs overlap.", 10.1, GREY, linespacing=1.5)
    line(.046, .144, .91, .0016, INK)
    text(.046, .102, "A brush artist can plan contrast. A pen can change its flow without going back to the inkwell.", 12, INK, family="DejaVu Serif")
    text(.046, .048, "SOURCES     The Pen Addict  (2022)    /    Suzuki Gyousyou  (2012–14)                    github.com/alxbouchard/voynich-research", 8.8, GREY)
    fig.savefig(path, dpi=160, facecolor=PAPER, metadata={"Software": "Study 161"})
    plt.close(fig)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("path", nargs="?", type=Path, default=OUT/"control.png")
    draw(cli.parse_args().path)

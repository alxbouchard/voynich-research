"""Render an original scientific diagram and optional silent 30 s animation.
No scan, photograph, video frame or historical font is used.
Usage: python3 figure.py --poster deposit.png [--film /new/path.mp4]
"""
from pathlib import Path
import argparse
import json
import math
import subprocess

import matplotlib as mpl
mpl.use("Agg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.patches import Polygon, PathPatch, Rectangle, FancyBboxPatch
from matplotlib.path import Path as Curve
import numpy as np

BASE = Path(__file__).resolve().parent
CASES = json.loads(subprocess.check_output(["node", str(BASE / "frames.js")]))
PAPER, TEXT, LIGHT, GUIDE = "#fbf8f0", "#192d38", "#455a60", "#e7e2d5"
TEAL, RUST, FLUID = "#00675e", "#9e371f", "#28495b"
FPS, SIZE, DPI = 24, 1200, 120
FONT, DISPLAY = "DejaVu Sans", "DejaVu Serif"
mpl.rcParams.update({"font.family": FONT, "path.simplify": False, "text.color": TEXT})


def make_panel():
    fig = Figure(figsize=(10, 10), dpi=DPI, facecolor=PAPER)
    FigureCanvasAgg(fig)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, SIZE), ylim=(SIZE, 0))
    ax.set_axis_off()
    return fig, ax


def label(ax, x, y, msg, px, col=TEXT, bold=False, right=False, serif=False):
    return ax.text(x, y, msg, fontsize=px*72/DPI, color=col, va="center",
                   fontweight="bold" if bold else "normal", ha="right" if right else "left",
                   fontfamily=DISPLAY if serif else FONT, zorder=8)


def box(ax, x, y, w, h, color, r=0):
    if w <= 0:
        return
    if r:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                    facecolor=color, linewidth=0, zorder=1))
    else:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=color, linewidth=0, zorder=1))


def quill(ax, x, y, angle=-0.95, scale=1):
    # Tip stays on the prescribed path. Feather and well are schematic.
    c, s = math.cos(angle)*scale, math.sin(angle)*scale

    def xy(u, v):
        return x+u*c-v*s, y+u*s+v*c

    def shape(pts, fill, edge=TEXT, lw=1.4, z=4):
        ax.add_patch(Polygon([xy(*p) for p in pts], closed=True, linewidth=lw,
                             joinstyle="round", edgecolor=edge, facecolor=fill, zorder=z))

    def stroke(pts, color=TEXT, lw=1.2):
        a, b = zip(*[xy(*p) for p in pts])
        ax.plot(a, b, color=color, linewidth=lw, solid_capstyle="round", zorder=5)

    shape([(0, 0), (13, -5), (44, -4), (46, 3), (12, 4)], "#cfa969")
    shape([(0, 0), (11, -4), (11, 3)], TEXT)
    shape([(28, -3), (40, -12), (66, -23), (82, -25), (75, -18), (88, -25),
           (107, -25), (126, -22), (115, -14), (132, -21), (155, -15),
           (173, -9), (149, 3), (129, 11), (112, 15), (98, 8), (105, 17),
           (76, 17), (61, 14), (54, 8), (55, 14), (40, 8), (29, 4)], "#f0e6cf")
    for i in range(6):
        u = 45+i*14
        h = 15*math.sin((u-21)/135*math.pi)+3
        stroke([(u+2, -1), (u+19, -h-3)], "#ac8d59", .8)
        stroke([(u+3, -1), (u+17, h*.6)], "#ac8d59", .8)
    stroke([(0, 0), (46, 0), (97, -3), (163, -9)], TEXT, 1.4)


def well(ax, x, y):
    codes = [Curve.MOVETO, Curve.LINETO, Curve.CURVE3, Curve.CURVE3, Curve.LINETO,
             Curve.CURVE3, Curve.CURVE3, Curve.LINETO, Curve.CURVE3, Curve.CURVE3,
             Curve.LINETO, Curve.CURVE3, Curve.CURVE3, Curve.LINETO, Curve.CLOSEPOLY]
    pts = [(-19, -27), (-19, -17), (-40, -13), (-40, -2), (-40, 19), (-40, 29),
           (-30, 29), (30, 29), (40, 29), (40, 19), (40, -2), (40, -13),
           (19, -17), (19, -27), (-19, -27)]
    ax.add_patch(PathPatch(Curve([(x+u, y+v) for u, v in pts], codes),
                           facecolor=PAPER, edgecolor=TEXT, linewidth=1.8, zorder=1))
    box(ax, x-24, y-32, 48, 7, TEXT, 2)
    ax.add_patch(FancyBboxPatch((x-35, y-3), 70, 27, boxstyle="round,pad=0,rounding_size=5",
                                facecolor=FLUID, linewidth=0, zorder=2))
    ax.plot([x-26, x-26, x-23, x-16], [y+3, y+14, y+17, y+17],
            lw=1.6, color=PAPER, zorder=3)


def band(ax, start, end, y, weights, frac, h=38):
    # Rectangular distance bins, height scaled to mean deposited volume / mm.
    box(ax, start, y-h/2, end-start, h, GUIDE)
    if frac <= 0:
        return
    dx = (end-start)/len(weights)
    n = min(len(weights), math.ceil(frac*len(weights)))
    u = np.repeat(start+dx*np.arange(n+1), 2)[1:-1]
    u[-1] = min(end, start+(end-start)*frac)
    dy = (h/2)*np.repeat(np.clip(np.round(weights[:n], 10), 0, None), 2)
    ax.fill_between(u, y-dy, y+dy, color=FLUID, linewidth=0, zorder=2)


def smooth(z):
    z = min(1, max(0, z))
    return z*z*(3-2*z)


def lane(ax, m, dipped, y, t):
    mark = TEAL if dipped else RUST
    first, second = m["qA"], m["qA" if dipped else "qB"]
    seconds = [r["t" if dipped else "tB"] for r in m["rows"]]
    p1 = min(1, max(t/4, 0))
    p2 = float(np.interp(t-9, seconds, np.arange(len(seconds))/200))
    lev = [r["a" if dipped else "b"] for r in m["rows"]]
    C = m["C"]
    remaining = float(np.interp(p1*200, np.arange(201), [r["a"] for r in m["rows"]]))
    if t > 4 and dipped:
        remaining += m["added"]*smooth((t-5.8)/1.4)
    if t >= 9:
        remaining = float(np.interp(p2*200, np.arange(201), lev))
    band(ax, 72, 520, y, first, p1)
    band(ax, 680, 1128, y, second, p2)
    well(ax, 600, y)
    label(ax, 72, y-166, "DIP IN INK" if dipped else "PAUSE ABOVE INK", 25, mark, True)
    label(ax, 1128, y-166, f"Reserve   {100*remaining/C:.0f}%", 25, LIGHT, right=True)
    box(ax, 890, y-140, 238, 8, GUIDE)
    box(ax, 890, y-140, 238*min(1, max(0, remaining/C)), 8, mark)
    label(ax, 72, y+57, "20 mm   ·   5 mm/s", 24, LIGHT)
    rate = "5 mm/s" if dipped or m["id"]!=3 else f'{m["vB0"]:.2f} → {m["vB1"]:.2f} mm/s'
    label(ax, 1128, y+57, f"{rate}   ·   {seconds[-1]:.2f} s", 24, TEXT, right=True)
    if t<4:
        x, dy = 72+448*p1, 0
    elif t<9:
        incoming = t<=6.5
        u = (t-4)/2.0 if incoming else (9-t)/2.0
        x = 600+(-1 if incoming else 1)*80*(1-smooth((u-.2)/.56))
        dy = -50*smooth(u/.25)+(56 if dipped else 0)*smooth((u-.76)/.24)
    elif t<9+seconds[-1]:
        x, dy = 680+448*p2, 0
    else:
        return
    quill(ax, x, y+dy, -.92-.92*smooth((x-990)/138), .74)


def plate(ax, m, t, title, sub, result, foot):
    i = m["id"]
    label(ax, 72, 60, "VOYNICH RESEARCH    /    INK PHYSICS", 23, TEAL, True)
    label(ax, 1128, 60, f"SIMULATION     0{i} / 03", 22, RUST, True, True)
    box(ax, 72, 93, 1056, 2, TEXT)
    label(ax, 69, 158, title, 56, serif=True)
    label(ax, 72, 228, sub, 27, LIGHT)
    label(ax, 72, 283, "Band height shows volume per mm. Pause 5 s. Playback 2.25×.", 25, LIGHT)
    lane(ax, m, True, 510, t)
    box(ax, 72, 606, 1056, 2, GUIDE)
    lane(ax, m, False, 820, t)
    box(ax, 72, 925, 1056, 2, TEXT)
    label(ax, 71, 990, result, 38, TEXT, True)
    label(ax, 72, 1051, foot, 28, LIGHT)
    label(ax, 72, 1144, "Model only    /    No ink measurements from the Voynich manuscript", 22, RUST, True)


def draw(ax, sec):
    ax.clear()
    ax.set(xlim=(0,SIZE),ylim=(SIZE,0))
    ax.set_axis_off()
    i = min(2, int(sec//10))
    t = max(0, (sec-i*10-.3)*2.25)
    messages = [
        ("Can we spot a refill?", "One full load covers 30 mm at a steady flow.",
         "One pen runs dry after 10 more mm.", "Here the second stroke reveals a difference."),
        ("What if both pens have enough?", "A larger load covers 60 mm at the same steady flow.",
         "Both leave the same deposit.", "The extra ink stays in the refilled pen."),
        ("Now let the flow weaken.", "Flow falls with the ink level. The second writer slows down.",
         "Equal deposits, different movements.", "This is a calculated example. A dry scan could still differ.")
    ]
    plate(ax, CASES[i], t, *messages[i])
    box(ax, 72, 1099, 1056, 4, GUIDE)
    box(ax, 72, 1099, 1056*min(1,sec/30), 4, TEAL)


def poster(ax):
    label(ax, 70, 61, "VOYNICH RESEARCH    /    INK PHYSICS", 23, TEAL, True)
    label(ax, 1128, 61, "MODEL ONLY", 23, RUST, True, True)
    box(ax, 70, 97, 1058, 2, TEXT)
    label(ax, 67, 160, "Can we spot a refill?", 64, serif=True)
    label(ax, 70, 230, "Two 20 mm strokes. Only the upper pen in each pair is refilled.", 28, LIGHT)
    label(ax, 70, 275, "Band height gives liquid volume per mm, before the ink dries.", 28, LIGHT)
    for i, m in enumerate(CASES):
        y = 365+i*231
        title, sub = [
            ("Limited ink", "At steady flow, one charge lasts for 30 mm."),
            ("Ample ink", "At steady flow, one charge lasts for 60 mm."),
            ("Slower movement", "Flow falls as the pen empties. A slower stroke can compensate.")
        ][i]
        label(ax, 70, y, title, 31, TEXT, True)
        label(ax, 70, y+50, sub, 26, LIGHT)
        for k, name in enumerate(["Refill","Pause"]):
            v = y+106+46*k
            label(ax, 70, v, name, 24, RUST if k else TEAL, True)
            band(ax, 207, 508, v, m["qA"], 1, 31)
            band(ax, 565, 866, v, m["qA" if k==0 else "qB"], 1, 31)
            rate = "5 mm/s" if k==0 or i<2 else "3.12 → 2.50 mm/s"
            label(ax, 1128, v, rate, 24, TEXT, right=True)
        if i<2:
            box(ax, 70, y+197, 1058, 2, GUIDE)
    box(ax, 70, 1036, 1058, 2, TEXT)
    label(ax, 70, 1090, "The same deposit can follow different gestures.", 33, TEXT, True)
    label(ax, 70, 1147, "The model cannot identify a refill or a writer’s intention in the Voynich.", 25, LIGHT)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--poster", type=Path)
    cli.add_argument("--film", type=Path)
    cli.add_argument("--still", nargs=2, metavar=("SECONDS","PATH"))
    opts = cli.parse_args()
    fig, ax = make_panel()
    if opts.poster:
        poster(ax)
        fig.savefig(opts.poster, dpi=DPI)
    if opts.still:
        draw(ax, float(opts.still[0]))
        fig.savefig(opts.still[1], dpi=DPI)
    if opts.film:
        cmd=["ffmpeg","-loglevel","error","-n","-f","rawvideo","-pix_fmt","rgba","-s",f"{SIZE}x{SIZE}",
             "-r",str(FPS),"-i","-","-c:v","libx264","-threads","3","-preset","fast","-crf","17",
             "-pix_fmt","yuv420p","-movflags","+faststart",str(opts.film)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
            for frame in range(FPS*30):
                draw(ax, frame/FPS)
                fig.canvas.draw()
                enc.stdin.write(fig.canvas.buffer_rgba())
            enc.stdin.close()
            if enc.wait()!=0:
                raise RuntimeError("ffmpeg failed")


if __name__=="__main__":
    main()

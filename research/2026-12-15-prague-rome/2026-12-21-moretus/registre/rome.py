"""Compare opposite faces of three leaves in the digital APUG correspondence.

See rome-plan.md. No internet access. The optional fresh image run requires
the literal embedded JPEG streams from the three GATE PDFs (see METHODS.md).
"""
import argparse
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Keys are identification aids. Order = visible then faint, crop in visible.
SETS = {
    "142": ("rome-568-141-002", "rome-568-141-003", (224, 766, 1164, 1350)),
    "127": ("rome-557-127-000", "rome-557-127-001", (385, 115, 1385, 900)),
    "354": ("rome-baresch-003", "rome-baresch-002", (360, 1110, 1060, 1440)),
}
GEOM = {"mirror_x": (1, -1), "identity": (1, 1),
        "mirror_y": (-1, 1), "rotate_180": (-1, -1)}
GRID = 64
HEADER = ("faint", "source", "orientation", "half", "dx", "dy", "peak", "other_offset")


def check(value, message):
    if not value:
        raise ValueError(message)


def compute(folder):
    import cv2
    import numpy as np

    cv2.setNumThreads(1)
    cv2.ocl.setUseOpenCL(False)

    def read(name):
        image = cv2.imread(str(folder / (name + ".jpg")),
                           cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
        check(image is not None, name)
        a = image[:, :, 1].astype("float32")
        d = cv2.GaussianBlur(a, (0, 0), 20) - cv2.GaussianBlur(a, (0, 0), 3)
        k = 4 * float(d.std())
        return np.clip(d, -k, k).astype("float32")

    data = {i: (read(a), read(b)) for i, (a, b, _) in SETS.items()}
    for faint, (_, reverse) in data.items():
        h2, w2 = reverse.shape
        for source, (front, _) in data.items():
            h, w = front.shape
            x1, y1, x2, y2 = SETS[source][2]
            mid = (x1 + x2) // 2
            for orientation, (sy, sx) in GEOM.items():
                maps = []
                offsets = []
                for xa, xb in ((x1, mid), (mid, x2)):
                    patch = np.ascontiguousarray(front[y1:y2, xa:xb][::sy, ::sx])
                    u = (xa if sx == 1 else w - xb) + (w2 - w) // 2
                    v = (y1 if sy == 1 else h - y2) + (h2 - h) // 2
                    ph, pw = patch.shape
                    if source != faint:
                        u = min(max(GRID, u), w2 - pw - GRID)
                        v = min(max(GRID, v), h2 - ph - GRID)
                    check(min(u, v, w2-u-pw, h2-v-ph) >= GRID, "rectangle off sheet")
                    field = reverse[v-GRID:v+ph+GRID, u-GRID:u+pw+GRID]
                    scores = cv2.matchTemplate(field, patch, cv2.TM_CCOEFF_NORMED)
                    check(scores.shape == (129, 129) and np.isfinite(scores).all(), "scores")
                    offsets.append(cv2.minMaxLoc(scores)[3])
                    maps.append(scores)
                for i, (x, y) in enumerate(offsets):
                    u, v = offsets[1-i]
                    yield (faint, source, orientation, "LR"[i],
                           x-GRID, y-GRID, f"{maps[i][y, x]:.7f}", f"{maps[i][v, u]:.7f}")


def audit(rows):
    keys = {(f, s, o, side) for f in SETS for s in SETS for o in GEOM for side in "LR"}
    tab = {tuple(r[:4]): (int(r[4]), int(r[5]), float(r[6]), float(r[7])) for r in rows}
    check(len(rows) == len(tab) and keys == tab.keys(), "partial or duplicated grid")
    check(all(abs(dx) <= GRID and abs(dy) <= GRID and -1 <= cross <= score <= 1
              for dx, dy, score, cross in tab.values()), "out of range")
    passed = {}
    for f in SETS:
        pos = []
        passed[f] = True
        for side in "LR":
            dx, dy, peak, cross = tab[f, f, "mirror_x", side]
            wrong = max(tab[f, f, o, side][2] for o in GEOM if o != "mirror_x")
            different = max(tab[f, s, o, side][2] for s in SETS if s != f for o in GEOM)
            passed[f] &= peak > max(wrong, different) and peak >= .20 and cross > .10
            pos.append((dx, dy))
            print(f"{f} {side} offset ({dx:+d},{dy:+d}) mirror {peak:.4f} "
                  f"other half shift {cross:.4f} wrong {wrong:.4f} unrelated {different:.4f}")
        passed[f] &= max(abs(x-y) for x, y in zip(*pos)) <= 24
        print(f, "meets criteria" if passed[f] else "criteria missed")
    if not passed["142"]:
        print("Positive control failed. Abstain on all leaves.")
    return passed


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--images", type=Path, help="directory with extracted JPEGs")
    ap.add_argument("--out", type=Path, help="new CSV for a fresh measurement")
    args = ap.parse_args()
    if args.images:
        rows = list(compute(args.images))
        if args.out:
            with args.out.open("x", encoding="utf8", newline="") as fp:
                csv.writer(fp, lineterminator="\n").writerows([HEADER, *rows])
    else:
        if args.out:
            ap.error("--out requires --images")
        with (HERE / "rome.csv").open(encoding="utf8", newline="") as fp:
            reader = csv.reader(fp)
            check(tuple(next(reader)) == HEADER, "column names")
            rows = list(reader)
    audit(rows)

"""Extract only predetermined numerical measurements. No keys read."""
import argparse
import math
from functools import lru_cache
from pathlib import Path
from statistics import median

import numpy as np
from PIL import Image

from common import CAL, IN, OUT, groups, hashfile, require, rows, table

MANIFEST = {r["source"]: r for r in rows(IN / "sources.tsv", ("width", "height"))}


@lru_cache(maxsize=2)
def photo(folder, source):
    r = MANIFEST[source]
    path = folder / (source + ".jpg")  # historical filename; format varies
    require(hashfile(path) == r["sha256"], f"source bytes changed for {source}")
    with Image.open(path) as im:
        require(im.size == (r["width"], r["height"]) and im.format == r["format"], source)
        return np.asarray(im.convert("RGB"))


def bands():
    parts = []
    for name in ("bandes.tsv", "rows_gs.tsv"):
        for r in rows(IN / name, ("row", "left", "right"), ("yleft", "yright", "pitch")):
            r.setdefault("series", r["source"])
            r["part"] = int(r.get("part", 1))
            parts.append(r)
    for name, rr in groups(parts, "series").items():
        require([r["row"] for r in rr] == list(range(1, len(rr)+1)), name)
    return parts


def band(im, r, audit=False):
    x0, x1, pitch = r["left"], r["right"], r["pitch"]
    xx = np.arange(x0, x1)
    yy = r["yleft"] + (xx-x0) * (r["yright"]-r["yleft"])/(x1-x0)
    radius = round(0.40 * pitch)
    iy = np.rint(yy).astype(int)[None, :] + np.arange(-radius, radius+1)[:, None]
    require(0 <= x0 < x1 <= im.shape[1], f"horizontal bounds {r}")
    require(0 <= iy.min() <= iy.max() < im.shape[0], f"vertical bounds {r}")
    red = im[iy, xx, 0].astype(int)
    if audit:
        red[red - np.maximum(im[iy, xx, 1], im[iy, xx, 2]) >= 25] = 255
    dx = max(4, round(pitch/4))
    ext = round(pitch/2)
    low = np.min(red, axis=0)
    for i in range(0, len(xx), dx):
        j = min(len(xx), i+dx)
        bg = float(np.quantile(red[:, max(0, i-ext):j+ext], .85))
        require(bg > 0, "zero background")
        depth = 1 - low[i:j]/bg
        marked = depth[depth >= .12].tolist()
        ok = int(len(marked) >= max(2, (j-i)/4))
        yield dict(series=r["series"], source=r["source"], part=r["part"], row=r["row"],
                   left=x0+i, right=x0+j, yc=round(float(yy[i:j].mean()), 3),
                   pitch=pitch, used=len(marked), pixels=j-i, background=round(bg, 3),
                   depth=round(median(marked), 6) if marked else 0, keep=ok)


def pen(folder, mode):
    rr = []
    seq = {}
    for r in bands():
        if mode == "control" and r["series"] != CAL:
            continue
        if mode == "red" and r["series"] != "gs":
            continue
        for p in band(photo(folder, r["source"]), r, mode == "red"):
            name = p["series"], p["part"]
            seq[name] = seq.get(name, 0) + p["keep"]
            rr.append(dict(**p, n=(seq[name] if p["keep"] else 0)))
    return rr


def brush(folder):
    result = []
    for box in rows(IN / "jcells.tsv", ("column", "index", "left", "top", "right", "bottom", "unsure")):
        im = photo(folder, box["source"])
        x, y, x1, y1 = [box[k] for k in ("left", "top", "right", "bottom")]
        require(0 <= x < x1 <= im.shape[1] and 0 <= y < y1 <= im.shape[0], str(box))
        patch = im[y:y1, x:x1, :]
        grey = .299*patch[:, :, 0]+.587*patch[:, :, 1]+.114*patch[:, :, 2]
        bg = float(np.quantile(grey, .90))
        darkest = np.sort(grey, axis=None)[:math.ceil(grey.size*.05)]
        mask = (grey < .65*bg)
        padded = np.pad(mask, 1)
        perimeter = sum(int(np.count_nonzero(np.diff(padded, axis=d))) for d in (0, 1))
        area = int(mask.sum())
        require(perimeter > 0 and bg > 0, f"blank character {box}")
        result.append(dict(**box, bg=round(bg, 4), area=area, perimeter=perimeter,
                           depth=round(1-float(darkest.mean())/bg, 6),
                           thickness=round(2*area/perimeter, 6)))
    return result


def extract(folder, mode, root=OUT, check=False):
    if mode in ("control", "full", "red", "pen"):
        name = {"control": "calibrage.tsv", "red": "rouge.tsv"}.get(mode, "profils.tsv")
        table(root/name, pen(folder, mode), check)
    if mode in ("brush", "full"):
        table(root/"pinceau.tsv", brush(folder), check)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("mode", choices=("control", "full", "red", "pen", "brush"))
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--output", type=Path, default=OUT)
    a = cli.parse_args()
    extract(a.folder, a.mode, a.output, a.check)

"""Optical rule for the prospective modern quill pilot. No answer keys or video."""
from pathlib import Path
import csv
import hashlib
import re

import numpy as np
from PIL import Image


def check(ok, message):
    if not ok:
        raise ValueError(message)


def pixels(filename):
    """Hash decoded RGB as well as the original file held by the coordinator."""
    with Image.open(filename) as im:
        check(im.format in ("PNG", "TIFF") and im.mode == "RGB"
              and getattr(im, "n_frames", 1) == 1, "one RGB PNG/TIFF required")
        check(im.getexif().get(274, 1) == 1, "normalize scan orientation before sealing")
        if im.format == "TIFF":
            check(im.tag_v2.get(259, 1) in (1, 5, 8, 32946, 32773), "need lossless TIFF")
            check(tuple(im.tag_v2.get(258, (8, 8, 8))) == (8, 8, 8), "need 8-bit RGB")
        else:
            with Path(filename).open("rb") as f:
                check(f.read(26)[24:26] == bytes([8, 2]), "need 8-bit RGB PNG")
        h = hashlib.sha256(f"RGB {im.width} {im.height}\n".encode("ascii"))
        for y in range(0, im.height, 512):
            h.update(im.crop((0, y, im.width, min(im.height, y+512))).tobytes())
        return h.hexdigest()


def read_rows(path, header):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        check(next(reader, None) == header.split(","), "wrong header")
        rows = list(reader)
        check(all(len(row) == len(header.split(",")) for row in rows), "wrong fields")
        return rows


def nat(s):
    check(re.fullmatch(r"[0-9]{1,8}", s), "unsigned integer required")
    return int(s)


def overlaps(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def rectangles(path, size, dpi, dev):
    """Input order is irrelevant. Four groups are determined by physical line number."""
    out = {}
    side = round(48*dpi/600)
    expected = {(tag, i) for tag in ("luna", "nova") for i in range(1, 17)}
    if dev:
        expected.update((tag, i) for tag in ("ink", "blank") for i in range(1, 21))
    for tag, idx, *coords in read_rows(path, "kind,index,x0,y0,x1,y1"):
        key = tag, nat(idx)
        check(key in expected and key not in out, "unexpected or duplicate box")
        box = x0, y0, x1, y1 = tuple(map(nat, coords))
        check(0 <= x0 < x1 <= size[0] and 0 <= y0 < y1 <= size[1], "invalid image box")
        if tag in ("ink", "blank"):
            check(x1-x0 == y1-y0 == side, "wrong control size")
        else:
            check(min(x1-x0, y1-y0) >= side//2, "word box too small")
        for (other, _), prior in out.items():
            if (tag in ("ink", "blank")) == (other in ("ink", "blank")):
                check(not overlaps(box, prior), "overlapping control or word boxes")
        out[key] = box
    check(set(out) == expected, "incomplete boxes")
    for i in range(1, 17):
        a, b = out["luna", i], out["nova", i]
        check(a[2] <= b[0] and max(a[1], b[1]) < min(a[3], b[3]), "word pair geometry")
        if i > 1:
            for name in ("luna", "nova"):
                last, now = out[name, i-1], out[name, i]
                check(last[1]+last[3] < now[1]+now[3], "physical lines out of order")
    return out


def features(patch, dpi):
    """Return integer core darkening in ppm and apparent width in milli-pixels at 600 ppi."""
    # Estimate paper from the lower sample at the 90th luminance percentile.
    w, h = patch.size
    scale = 600/dpi
    if dpi != 600:
        patch = patch.resize((max(1, round(w*scale)), max(1, round(h*scale))),
                             resample=Image.Resampling.BOX)
    y = np.asarray(patch.convert("L"), dtype=np.int32)
    paper = int(np.quantile(y, 0.9, method="lower"))
    if paper < 80:
        return None
    delta = paper - y
    mask = 5*delta >= paper
    # Five-pixel cross, one pixel from edges, deliberately discards isolated specks.
    core = (mask[1:-1, 1:-1] & mask[1:-1, 2:] & mask[1:-1, :-2]
            & mask[2:, 1:-1] & mask[:-2, 1:-1])
    if int(core.sum()) < 8:
        return None
    darkness = int(round(float(np.median(delta[1:-1, 1:-1][core]))*1_000_000/paper))
    padded = np.pad(mask, 1, mode="constant")
    perimeter = sum(int(np.count_nonzero(np.diff(padded, axis=ax))) for ax in (0, 1))
    width = int(round(2000*int(mask.sum())/perimeter))
    return darkness, width


def measure(filename, positions, dpi, dev):
    with Image.open(filename) as im:
        rect = rectangles(positions, im.size, dpi, dev)
        result = {}
        if dev:
            for kind in ("blank", "ink"):
                passed = []
                for j in range(1, 21):
                    present = features(im.crop(rect[kind, j]), dpi) is not None
                    passed.append(present == (kind == "ink"))
                result[kind] = passed
        scores = []
        for i in range(1, 17):
            pre = im.crop(rect["luna", i])
            a = features(pre, dpi)
            b = features(im.crop(rect["nova", i]), dpi)
            left = features(pre.crop((0, 0, pre.width//2, pre.height)), dpi)
            scores.append({"line": i, "luna": a, "nova": b,
                           "dark": b[0]-a[0] if a and b else None,
                           "width": b[1]-a[1] if a and b else None,
                           "pre": -left[0] if left else None})
        result["scores"] = scores
        return result

"""Optional OpenCV check against the nine recorded translations and scores."""
import argparse
import csv
from pathlib import Path
import tempfile
import subprocess

import cv2
import numpy as np

from compare_faces import HERE, check, require


def read(path):
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    return img.astype(np.float64).sum(2)


def pixel_blocks(arr):
    h, w = arr.shape
    lum = arr[:h-h%4, :w-w%4].reshape(h//4, 4, w//4, 4).sum((1, 3))
    return (lum - cv2.blur(lum, (15, 15), borderType=cv2.BORDER_REPLICATE)).astype("float32")


def match(mat, ref):
    return cv2.matchTemplate(mat, ref, cv2.TM_CCOEFF_NORMED)


def run(paths, pale, real, rows, saved):
    a = read(paths[pale])
    fixed = pixel_blocks(a)
    for i, ref in enumerate((real, real, "353r")):
        b = read(paths[ref])
        if i != 1:
            b = np.fliplr(b)
        dx = (b.shape[1] - a.shape[1]) // 2
        # The search, including the box-filter radius, stays inside the common area.
        b = np.roll(b, -dx, axis=1)
        if b.shape[1] < a.shape[1]:
            b = np.pad(b, ((0, 0), (0, a.shape[1] - b.shape[1])))
        b = pixel_blocks(b)
        x, y, w, h = rows[0]
        scores = match(b[y-20:y+h+20, x-20:x+w+20], fixed[y:y+h, x:x+w])
        _, r, _, point = cv2.minMaxLoc(scores)
        cx, cy = point[0]-20, point[1]-20
        x, y, w, h = rows[1]
        s = match(b[y+cy:y+h+cy, x+cx:x+w+cx], fixed[y:y+h, x:x+w])[0, 0]
        row = next(saved)
        require((row["pale"], row["compared"], int(row["mirror_x"])) ==
                (pale, ref, int(i != 1)), "comparison order")
        require((int(row["dx_px"]), int(row["dy_px"])) == (4*cx, 4*cy), "shift")
        error = max(abs(float(row["r_top"])-r), abs(float(row["r_bottom"])-float(s)))
        require(error < 1.5e-6, "score mismatch")
        print(pale, ref, "mirror" if i != 1 else "direct", 4*cx, 4*cy, f"{error:.3g}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    args = p.parse_args()
    with (HERE / "sources.csv").open(newline="", encoding="utf-8") as f:
        manifest = list(csv.DictReader(f))
    with tempfile.TemporaryDirectory() as temp, (HERE / "scores.csv").open(newline="") as f:
        paths, saved = {}, csv.DictReader(f)
        for key in ("b39", "m40", "s52"):
            records = [r for r in manifest if r["id"].startswith(key + "-")]
            src = args.folder.resolve() / (key + ".pdf")
            check(src, records[0]["pdf_sha256"])
            subprocess.run(["pdfimages", "-j", str(src), str(Path(temp) / key)], check=True)
            for r in records:
                path = Path(temp) / f"{key}-{int(r['page'])-1:03d}.jpg"
                check(path, r["jpeg_sha256"])
                paths[r["folio"]] = path
        # Re-enter the plan as x,y,width,height, in blocks of 4 pixels.
        run(paths, "142v", "142r", [(85, 236, 235, 41), (85, 290, 235, 45)], saved)
        run(paths, "354r", "354v", [(88, 279, 172, 33), (88, 320, 172, 33)], saved)
        run(paths, "127v", "127r", [(52, 34, 218, 72), (52, 129, 218, 86)], saved)
        require(next(saved, None) is None, "extra row")


if __name__ == "__main__":
    main()

"""Offline companion for the dated GATE source note. Read original PDFs only.

Requires Python 3.9+, NumPy, Pillow and Poppler (pdfimages).
No acquisition, OCR, background removal or writing to the input folder.
"""
import argparse
import csv
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PLAN = "eeef7b7c4908c1e61bfafd0d16ee625d25f8255e1770d44ca234214441a6f26c"
# target, paired face, horizontal range, top band, bottom band (native pixels)
REGIONS = (
    ("142v", "142r", (340, 1280), (944, 1108), (1160, 1340)),
    ("354r", "354v", (352, 1040), (1116, 1248), (1280, 1412)),
    ("127v", "127r", (208, 1080), (136, 424), (516, 860)),
)


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def check(path, expected):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == expected,
            f"SHA-256 mismatch for {path.name}. Check versions before proceeding.")


def load_images(folder):
    """Verify the original byte streams before doing arithmetic on the pixels."""
    check(HERE / "PLAN.md", PLAN)
    with (HERE / "sources.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    out = {}
    for code, count in (("b39", 4), ("m40", 2), ("s52", 4)):
        records = [r for r in rows if r["id"].startswith(code + "-")]
        require(len(records) == count, code)
        source = folder / (code + ".pdf")
        for r in records:
            check(source, r["pdf_sha256"])
            require(source.stat().st_size == int(r["pdf_bytes"]), code)
        with tempfile.TemporaryDirectory() as tmp:
            prefix = Path(tmp) / "p"
            subprocess.run(["pdfimages", "-j", str(source), str(prefix)], check=True)
            require(len(list(Path(tmp).glob("p-*"))) == count, code)
            for i, r in enumerate(records):
                require(int(r["page"]) == i + 1 and r["id"] == f"{code}-{i+1}", code)
                jpg = Path(tmp) / f"p-{i:03}.jpg"
                check(jpg, r["jpeg_sha256"])
                with Image.open(jpg) as img:
                    require(img.size == (int(r["jpeg_width"]), int(r["jpeg_height"])), r["id"])
                    require(img.mode == "RGB" and r["folio"] not in out, r["id"])
                    out[r["folio"]] = np.asarray(img).mean(axis=2)
    require(len(out) == len(rows) == 10, "face inventory")
    return out


def blocks(raw):
    # 4x4 blocks. Unused partial blocks are at the far right and bottom.
    h, w = (n // 4 for n in raw.shape)
    v = raw[:h * 4, :w * 4].reshape(h, 4, w, 4).mean(axis=(1, 3))
    a = np.pad(v, 7, mode="edge")
    s = np.pad(a, ((1, 0), (1, 0))).cumsum(axis=0).cumsum(axis=1)
    local = (s[15:, 15:] - s[15:, :-15] - s[:-15, 15:] + s[:-15, :-15]) / 225
    return v - local


def extract(a, xs, ys, dx=0, dy=0):
    x1, x2 = (x // 4 + dx for x in xs)
    y1, y2 = (y // 4 + dy for y in ys)
    require(0 <= x1 < x2 <= a.shape[1] and 0 <= y1 < y2 <= a.shape[0], "outside image")
    return a[y1:y2, x1:x2]


def unit(a):
    b = a - a.mean()
    norm = np.sqrt(np.sum(b * b))
    require(norm > 0, "constant patch")
    return b / norm


def compare(pale, opposite, flip, xs, top, bottom):
    # Centre using full pixel widths before averaging into blocks.
    if flip:
        opposite = opposite[:, ::-1]
    delta = (opposite.shape[1] - pale.shape[1]) // 2
    require((opposite.shape[1] - pale.shape[1]) % 2 == 0, "unequal half-widths")
    # Some unrelated controls are narrower. Only the common interior is sampled.
    aligned = (opposite[:, delta:delta + pale.shape[1]] if delta >= 0
               else np.pad(opposite, ((0, 0), (-delta, -delta)), mode="edge"))
    require(xs[0] >= max(-delta, 0) + 108 and
            xs[1] <= pale.shape[1] - max(-delta, 0) - 108, "padding could reach ROI")
    a, b = blocks(pale), blocks(aligned)
    fixed = unit(extract(a, xs, top))
    candidates = []
    for dy in range(-20, 21):
        for dx in range(-20, 21):
            trial = unit(extract(b, xs, top, dx, dy))
            candidates.append((float(np.sum(fixed * trial)), dx, dy))
    fit, dx, dy = max(candidates, key=lambda q: q[0])
    result = np.sum(unit(extract(a, xs, bottom)) * unit(extract(b, xs, bottom, dx, dy)))
    return 4 * dx, 4 * dy, fit, float(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Directory with b39.pdf, m40.pdf and s52.pdf")
    args = parser.parse_args()
    images = load_images(args.folder.resolve())
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("pale", "compared", "mirror_x", "dx_px", "dy_px", "r_top", "r_bottom"))
    for pale, pair, xs, top, bottom in REGIONS:
        results = []
        for other, flip in ((pair, True), (pair, False), ("353r", True)):
            x, y, fit, score = compare(images[pale], images[other], flip, xs, top, bottom)
            results.append(score)
            writer.writerow((pale, other, int(flip), x, y, f"{fit:.6f}", f"{score:.6f}"))
        passed = results[0] > max(0, *results[1:])
        print(pale, "spatial match" if passed else "abstain", file=sys.stderr)
        if pale == "142v" and not passed:
            raise SystemExit("Positive control failed. Stop before APUG 557.")


if __name__ == "__main__":
    main()

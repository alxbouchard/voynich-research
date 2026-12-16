#!/usr/bin/env python3
"""Reproduce P17's archived MS 408 f116v figures, using only frozen parameters.

The Lazarus Project and The Chester F. Carlson Center for Imaging Science at
Rochester Institute of Technology. Beinecke Rare Book & Manuscript Library
MS 408, f116v. No new registration, fitting, selection or reading.
"""
import argparse
import io
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

if __package__:
    from .rebuild_regions import ROOT, MATRIX, archival_zlib, sha, require
else:
    from rebuild_regions import ROOT, MATRIX, archival_zlib, sha, require

PHASE = ROOT / "voynich_phase17"
CHECKS = json.loads((PHASE / "SHA256SUMS.json").read_bytes())
BOX = (62, 662, 582, 942)


def x86log32(np, ratio):
    """NumPy v2.3.5 AVX log approximation for these positive, normal ratios only.

    Formula and coefficients adapted from numpy/_core/src/umath/
    loops_exponent_log.dispatch.c.src and npy_simd_data.h.
    Copyright (c) 2005–2025 NumPy Developers. See reproduction/NUMPY_LICENSE.txt.
    """
    require(ratio.dtype == np.float32 and np.isfinite(ratio).all()
            and ratio.min() >= np.finfo("f").tiny, "Expected positive normal float32")
    p = [0, 1, 2.112677543073053, 1.4800006335765066, .3808837741388408, .025899791179079227]
    q = [1, 2.612677543073109, 2.4530060717847364, .9864942958519419,
         .15464763749839067, .005875095403124574]
    mant, exp = np.frexp(ratio)
    small = mant <= np.float32(2**-0.5)
    mant[small] *= 2
    exp -= small
    dx = (mant - np.float32(1)).astype("d")

    def poly(coefficients):
        c = np.asarray(coefficients, dtype="f")
        y = c[-1]
        for a in c[-2::-1]:
            y = (dx*y + a).astype("f")
        return y

    frac = poly(p) / poly(q)
    return (exp.astype("d") * np.float32(.6931471805599453) + frac).astype("f")


def save(im, dest):
    buf = io.BytesIO()
    im.save(buf, "PNG")
    content = buf.getvalue()
    target = CHECKS["figures/" + dest.name]
    if sha(content) != target:
        content = archival_zlib(content)
    require(sha(content) == target, "Encoding mismatch for " + dest.name)
    with dest.open("xb") as out:
        out.write(content)


def projections(path, destination):
    import numpy as np
    from scipy import ndimage
    settings = (PHASE / "results/spectral.json").read_bytes()
    require(sha(settings) == CHECKS["results/spectral.json"], "Changed parameters")
    cfg = json.loads(settings)
    payload = path.read_bytes()
    require(sha(payload) == CHECKS[Path(MATRIX).relative_to("voynich_phase17").as_posix()],
            "Different input matrix")
    with np.load(io.BytesIO(payload), allow_pickle=False) as f:
        stack = f["pixels"]
    del payload
    require(stack.shape == (22, 1020, 3650) and stack.dtype == np.dtype("<u2"), "Invalid stack")
    destination.mkdir()

    def render(image, limits, name):
        lo, hi = np.asarray(limits, dtype=np.float64)
        pixels = np.uint8(np.clip((image-lo)/(hi-lo), 0, 1)*255)
        save(Image.fromarray(pixels), destination / name)

    aligned = np.empty((22, 1004, 3634), dtype=np.float32)
    for j, a in enumerate(stack):
        med = ndimage.median_filter(a.astype(np.float32), size=3)
        mean = ndimage.uniform_filter(med, size=101, mode="reflect")
        contrast = -x86log32(np, (med+1)/(mean+1))
        shift = cfg["registration"][j]["translation_dy_dx"]
        aligned[j] = np.roll(contrast, shift, axis=(0, 1))[8:-8, 8:-8]
        render(-aligned[j], cfg["native_relative_contrast_display"][j], f"band_{j+1:02d}_contrast.png")
    del a, stack
    for family, r in cfg["pca"].items():
        coeff = np.asarray(r["coefficients"], dtype=np.float32)
        offset = np.asarray(r["offset"], dtype=np.float64)
        indices = [i-1 for i in r["bands"]]
        require(len(indices) == len(coeff), family)
        for k in range(3):
            # Separate product and sum roundings, in the recorded band order.
            accum = np.zeros(aligned.shape[1:], dtype=np.float32)
            for c, i in zip(coeff[:, k], indices):
                accum += c * aligned[i]
            render(accum - offset[k], r["display_percentiles"][k], f"pca_{family}_{k+1}.png")
    print("Verified 22 bands and 9 projections")


def panels(folder, font_path):
    """Historical label and layout specifications in voynich_phase17/src/make_figures.py."""
    def excerpt(name):
        content = (folder / name).read_bytes()
        require(sha(content) == CHECKS["figures/" + name], name)
        with Image.open(io.BytesIO(content)) as im:
            return im.crop(BOX)

    def panel(name, size, pattern, items):
        font = ImageFont.truetype(str(font_path), size)
        out = Image.new("RGB", (1060, 320 * (len(items)//2)), "white")
        draw = ImageDraw.Draw(out)
        for i, (source, title) in enumerate(items):
            x, y = (i % 2)*530, (i//2)*320
            draw.text((x+4, y+5), title, fill="black", font=font)
            out.paste(excerpt(pattern.format(source)), (x+4, y+35))
        save(out, folder / name)

    panel("report_comparison.png", 19, "{}.png", [
        ("band_06_contrast", "006 : lumière rouge"), ("band_13_contrast", "013 : fluorescence UV"),
        ("pca_all_2", "ACP 22 bandes : composante 2"), ("pca_fluorescence_2", "ACP fluorescence : composante 2")])
    font = ImageFont.truetype(str(font_path), 19)
    out = Image.new("RGB", (1080, 1032), "white")
    draw = ImageDraw.Draw(out)
    for i in range(22):
        x, y = (i % 4)*270, (i//4)*172
        draw.text((x+3, y+3), f"Capture {i+1:03d}", fill="black", font=font)
        im = excerpt(f"band_{i+1:02d}_contrast.png")
        im.thumbnail((260, 140))
        out.paste(im, (x+3, y+29))
    save(out, folder / "all_bands_pair.png")
    panel("f116v_pair_comparison.png", 18, "{}.png", [
        ("band_06_contrast", "006 : rouge, contraste local"), ("band_07_contrast", "007 : UV, contraste local"),
        ("band_13_contrast", "013 : fluorescence"), ("band_17_contrast", "017 : fluorescence"),
        ("pca_all_1", "ACP 22 bandes : composante 1"), ("pca_all_2", "ACP 22 bandes : composante 2"),
        ("pca_fluorescence_1", "ACP fluorescence : composante 1"),
        ("pca_fluorescence_2", "ACP fluorescence : composante 2")])
    print("Verified 3 panels")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("projections", "panels"))
    cli.add_argument("input", type=Path, help="published P17 NPZ for projections, DejaVuSans.ttf for panels")
    cli.add_argument("directory", type=Path, help="new directory for projections, same directory for panels")
    args = cli.parse_args()
    if args.mode == "projections":
        projections(args.input, args.directory)
    else:
        panels(args.directory, args.input)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ImportError, KeyError) as exc:
        sys.exit(f"Reconstruction error: {exc}")

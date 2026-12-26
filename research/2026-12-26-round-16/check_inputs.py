"""Optional check of the full repository, then external files if requested.
No network, no downloads. See SOURCES.md. Run with python3 -B.
"""
import argparse
import csv
import hashlib
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = HERE / "results"

def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))

def check(root, name, expected):
    root = root.resolve()
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise FileNotFoundError(name)
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for part in iter(lambda: fh.read(1024*1024), b""):
            digest.update(part)
    if digest.hexdigest() != expected:
        raise ValueError("Input mismatch: " + name)
    return path

def main():
    settings = argparse.ArgumentParser()
    settings.add_argument("--all", action="store_true", help="include scans and data downloads")
    args = settings.parse_args()
    idx = rows(HERE/"repo_inputs.csv")
    if len(idx) != 12:
        raise ValueError("unexpected source index")
    for r in idx:
        if check(ROOT,r["path"],r["sha256"]).stat().st_size != int(r["size"]):
            raise ValueError(r["path"])
    aligned = {r["locus"]:r for r in rows(ROOT/"research/2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv")}
    data = rows(DATA/"space_readings.csv")
    if [r["locus"] for r in data] != [r["locus"] for r in rows(DATA/"space_measures.csv")]:
        raise ValueError("wrong source ordering")
    for r in data:
        original = aligned[r["locus"]]
        if any(value != original[k] for k,value in r.items()):
            raise ValueError(r["locus"])
    print("12 repository inputs and 157 field extracts verified")
    if not args.all:
        return
    from PIL import Image
    pictures = Path(os.environ["R16_IMAGES"])
    cards = Path(os.environ["R16_CARDS"])
    books = Path(os.environ["R16_LIBRARIES"])
    n = 0
    for group in ("images","additional","zodiac","astronomy","libraries"):
        for r in rows(DATA/(group+".csv")):
            if not re.fullmatch(r"[a-z0-9+-]+",r["item"]):
                raise ValueError("bad item name")
            im_path = check(books if group=="libraries" else pictures,r["item"]+".jpg",r["sha256"])
            with Image.open(im_path) as image:
                if image.format != "JPEG" or image.size != (int(r["width"]),int(r["height"])):
                    raise ValueError(r["item"])
            n += 1
    if n != 287:
        raise ValueError("unexpected image count")
    check(pictures,"allen-glyph-map.zip","d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e")
    check(pictures,"favre.gt.zipfrag","cab5a2abd06e666ccd79029da014785630e2b9547e8d1f7409f299a9448c8933")
    check(cards,"blind-kit.zip","15f77a08517681534d43fc9f27c4815a780a45cbc282ec7b33d3dcf47610b881")
    check(cards,"points.txt","520b9856ce764c2bf4a1690ebd6a07a79e1cddbd187ff96dbbe62f15a395f0e5")
    print("287 JPEGs (dimensions and digests) and four data downloads verified")

if __name__ == "__main__":
    main()

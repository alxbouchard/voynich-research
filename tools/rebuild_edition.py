#!/usr/bin/env python3
"""Recreate P30 image witnesses. No network requests or historical research runs."""
import argparse
import io
from pathlib import Path
import sys
import zipfile

if __package__:
    from .catalogue import data, located, read, require, rows
    from .rebuild_regions import archival_zlib, sha, sources
else:
    from catalogue import data, located, read, require, rows
    from rebuild_regions import archival_zlib, sha, sources

BASE = "voynich_phase30/critical_edition/"
ANCHORS = {"images/f1r.jpg": "54c58f5b40d8b8", "images/f116v.jpg": "5e50939f8052f1",
           "images/f70v2.png": "844d75ce224462"}


def notes():
    edition = read(BASE + "EDITION_CRITIQUE.md")
    for dest, anchor in ANCHORS.items():
        old = "(../../docs/PIECES_REFERENCES.md#piece-" + anchor + ")"
        require(edition.count(old) == 1, anchor)
        edition = edition.replace(old, "(" + dest + ")")
    paths = ["sources/EDITION.md", "voynich_phase30/NOTICE.md", BASE + "IMAGE_PROVENANCE.json",
             BASE + "RELECTURE_VIERGE.json", BASE + "F1R_PRIOR_READINGS.json"]
    result = {p: located(p).read_bytes() for p in paths}
    result[BASE + "EDITION_CRITIQUE.md"] = edition.encode("utf-8")
    return result


def recover_images(directory):
    from PIL import Image
    records = {r["original_source_sha256"]: r for r in data(BASE + "IMAGE_PROVENANCE.json")}
    require({r["image"] for r in records.values()} == set(ANCHORS), "unexpected image list")
    for r, stream in sources(directory, records):
        name = r["image"]
        jpeg = name.endswith(".jpg")
        with Image.open(stream) as image:
            image.thumbnail((1600, 1600) if jpeg else (1255, 1200), Image.Resampling.BICUBIC)
            out = io.BytesIO()
            if jpeg:
                image.save(out, format="JPEG", quality=94, optimize=False)
            else:
                image.save(out, format="PNG")
            content = out.getvalue()
            if not jpeg and sha(content) != r["sha256"]:
                content = archival_zlib(content)
        require(len(content) == r["bytes"] and sha(content) == r["sha256"], name)
        print(name, image.size, len(content), sha(content))
        yield BASE + name, content


def bundle(directory):
    payload = notes()
    payload.update(dict(recover_images(directory)))
    out = io.BytesIO()
    with zipfile.ZipFile(out, mode="w", compression=zipfile.ZIP_STORED) as archive:
        for path, content in sorted(payload.items()):
            item = zipfile.ZipInfo(path, (2026, 12, 16, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            archive.writestr(item, content)
    return out.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, help="directory holding the two archival Yale ZIPs")
    parser.add_argument("--out", type=Path, help="new ZIP destination, optional")
    args = parser.parse_args()
    content = bundle(args.inputs)
    (record,) = [r for r in rows("supplements") if r["method"] == "edition"]
    require(int(record["bytes"]) == len(content) and sha(content) == record["sha256"], "ZIP mismatch")
    print("OK", len(content), sha(content))
    if args.out:
        with args.out.open("xb") as target:
            target.write(content)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        sys.exit(f"Stopped: {exc}")

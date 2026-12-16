#!/usr/bin/env python3
"""Offline source integrity checks. No downloads, scientific inference or automatic extraction."""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
import zlib
from collections import defaultdict
from pathlib import Path

if __package__:
    from .recovery import replay_sources
else:
    from recovery import replay_sources

ROOT = Path(__file__).resolve().parents[1]
INVENTORY, SUMS = "Inventaire.csv", "SHA256SUMS.txt"
# Fail closed if a reference CSV from this release is accidentally truncated.
ADDITIONAL = (15, 5, 168, 8)
RELEASE = (10, 7, 294, 479, 429)  # Drive, ZIPs, members, Lazarus IDs, TIFF inventory


def require(ok, message):
    if not ok:
        raise ValueError(message)


def csv_rows(stream, label, fields):
    reader = csv.DictReader(stream, strict=True)
    require(reader.fieldnames == fields.split(","), f"{label}: unexpected header")
    for row in reader:
        require(None not in row and None not in row.values(), f"{label}:{reader.line_num}: invalid row")
        yield row


def safe_name(name):
    # These strings identify records only. They never supply an output path.
    require(name and not any(s in ("", ".", "..") for s in name.split("/"))
            and not re.search(r"[:\\\x00-\x1f]", name), f"unsafe name: {name!r}")
    return name


def signature(row):
    require(re.fullmatch("[a-f0-9]{64}", row["sha256"]) and row["bytes"].isdigit(),
            "invalid digest or length in reference CSV")
    return int(row["bytes"]), row["sha256"]


def digest(stream, dest=None):
    size, h = 0, hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        size += len(block)
        h.update(block)
        if dest is not None:
            dest.write(block)
    return size, h.hexdigest()


class Catalog:
    """The checked-out CSV files are the trust anchor. Never trust a manifest in a ZIP."""

    def __init__(self, root):
        def rows(name, fields):
            with (root / "sources" / name).open(encoding="utf-8-sig", newline="") as f:
                yield from csv_rows(f, name, fields)

        self.drive, self.members, self.inventory = {}, {}, {}
        self.by_hash, self.drive_by_hash = defaultdict(list), {}
        for r in rows("drive.csv", "name,bytes,sha256,url,path,entries"):
            name, sig = safe_name(r["name"]), signature(r)
            require("/" not in name and name not in self.drive and sig not in self.drive_by_hash,
                    f"invalid or duplicate Drive record: {name}")
            self.drive[name] = r
            self.drive_by_hash[sig] = name
            self.by_hash[sig].append(name)
            if name.endswith(".zip"):
                self.members[name] = {}

        for r in rows("zip.csv", "archive,member,bytes,sha256"):
            z, member, sig = r["archive"], safe_name(r["member"]), signature(r)
            require(z in self.members and member not in self.members[z],
                    f"unknown archive or duplicate member: {z}/{member}")
            self.members[z][member] = sig
            self.by_hash[sig].append(f"{z}/{member}")
        for z, index in self.members.items():
            require(index and len(index) == int(self.drive[z]["entries"]), f"{z}: wrong entry count")

        ids = set()
        for r in rows("lazarus.csv", "folio,group,capture,code,file,bytes,sha256,original,mirror,"
                      "archive,member,inventory_path,width,height,bits,folder"):
            sig, path, z, member = signature(r), r["inventory_path"], r["archive"], r["member"]
            require(r["original"] and r["original"] not in ids, f"duplicate Lazarus ID: {r['file']}")
            ids.add(r["original"])
            # Two different IDs may legitimately have identical bytes.
            self.by_hash[sig].append(f"Lazarus/{r['group']}/{r['folder']}/{r['file']}")
            if z or member:
                require(self.members.get(z, {}).get(member) == sig,
                        f"{z}/{member}: inconsistent Lazarus entry")
            if path:
                require(safe_name(path) not in self.inventory and path.split("/")[-1] == r["file"],
                        f"invalid or duplicate inventory path: {path}")
                self.inventory[path] = r
        counts = (len(self.drive), len(self.members), sum(map(len, self.members.values())),
                  len(ids), len(self.inventory))
        require(counts == RELEASE and {INVENTORY, SUMS} <= self.drive.keys(),
                f"incomplete release catalogs: {counts}, expected {RELEASE}")

        # Supplements are separate files, not required in an original Drive download.
        if ADDITIONAL:
            external_count = 0
            for r in rows("external.csv", "name,bytes,sha256,url,attribution,checked_utc"):
                self.by_hash[signature(r)].append("external/" + safe_name(r["name"]))
                external_count += 1
            for r in replay_sources():
                self.by_hash[signature(r)].append("reproduction/" + safe_name(r["name"]))
            ivtff = set()
            for r in rows("ivtff.csv", "name,bytes,sha256,url,header,local,checked_utc"):
                ivtff.add(safe_name(r["name"]))
                self.by_hash[signature(r)].append("ivtff/" + r["name"])
            supplemental = {}
            for r in rows("supplements.csv", "name,bytes,sha256,url,entries,method,checked_utc"):
                name, sig = safe_name(r["name"]), signature(r)
                require(name not in self.drive and name not in supplemental, name)
                self.drive_by_hash[sig] = name
                self.by_hash[sig].append(name)
                supplemental[name] = r
                if name.endswith(".zip"):
                    self.members[name] = {}
            for r in rows("supplement_zip.csv", "archive,member,bytes,sha256"):
                name, member, sig = r["archive"], safe_name(r["member"]), signature(r)
                require(name in supplemental and member not in self.members[name], member)
                self.members[name][member] = sig
                self.by_hash[sig].append(name + "/" + member)
            for name, r in supplemental.items():
                require(len(self.members.get(name, {})) == int(r["entries"] or 0), name)
            require((external_count, len(supplemental), sum(len(self.members.get(name, {}))
                     for name in supplemental), len(ivtff)) == ADDITIONAL, "Incomplete supplementary catalogs")


def verify_list(stream, name, records):
    """Match every record and require exact coverage. The outer hash also covers row order."""
    seen = set()
    with io.TextIOWrapper(stream, encoding="utf-8-sig", newline="") as text:
        if name == SUMS:
            for i, line in enumerate(text, 1):
                sha, sep, path = line.rstrip("\r\n").partition("  ")
                require(sep and path in records and path not in seen and records[path]["sha256"] == sha,
                        f"{name}:{i}: invalid, duplicate or mismatched path {path!r}")
                seen.add(path)
        else:
            fields = ("Feuillet,Type,Capture,Code,Chemin,Largeur (px),Hauteur (px),Bits par canal,"
                      "Octets,SHA-256,Original Lazarus,Source locale")
            for i, item in enumerate(csv_rows(text, name, fields), 2):
                path = item["Chemin"]
                require(path in records and path not in seen, f"{name}:{i}: duplicate or unknown {path!r}")
                r = records[path]
                local = (r["archive"][:-4] + "/" + r["member"] if r["archive"] else
                         f"Lazarus_TIFF_bruts_403/{r['folder']}/{r['file']}")
                expected = [r["folio"], {"raw": "brut", "processed": "traité"}[r["group"]],
                            r["capture"], r["code"], path, r["width"], r["height"], r["bits"],
                            r["bytes"], r["sha256"], r["original"] + "?usp=drivesdk", local]
                for (key, actual), wanted in zip(item.items(), expected):
                    require(actual == wanted, f"{name}:{i}: {key} mismatch for {path}")
                seen.add(path)

    require(len(seen) == len(records), f"{name}: incomplete list ({len(seen)}/{len(records)})")
    return len(seen)


class Pixels:
    """Recreate decoded pixel bytes, not encoded files. Keep only one source image at a time."""

    def __init__(self, root):
        from PIL import Image
        import numpy as np
        self.Image, self.np = Image, np
        crops = json.loads((root / "voynich_phase31/evidence/CROPS.json").read_text(encoding="utf-8"))
        roi = json.loads((root / "voynich_phase17/data/raw_roi_sources.json").read_text(encoding="utf-8"))
        bands = roi["bands"]
        require(len(crops) == len({r["locus"] for r in crops}) == 14, "invalid P31 crop roster")
        require(roi["orientation"] == "np.rot90(array,1)" and
                sorted(r["band"] for r in bands) == list(range(1, 23)), "invalid P17 band roster")
        self.jobs = defaultdict(list)
        self.box = roi["box_xyxy"]
        for r in crops + bands:
            self.jobs[r["source_sha256"]].append(r)
        self.counts = {"P31": 0, "P17": 0}

    def check(self, archive, info, sha):
        jobs = self.jobs.pop(sha, None)
        if not jobs:
            return
        with archive.open(info) as stream, self.Image.open(stream) as im:
            for r in jobs:
                if "locus" in r:
                    box = r["native_box_xyxy"]
                    x0, y0, x1, y1 = box
                    require(im.format == "JPEG" and 0 <= x0 < x1 <= im.width and
                            0 <= y0 < y1 <= im.height and [x1-x0, y1-y0] == r["size"],
                            f"invalid P31 box: {r['locus']}")
                    pixels = im.crop(box).tobytes()
                    phase, key, expected = "P31", r["locus"], r["pixel_sha256"]
                else:
                    require(im.format == "TIFF" and im.mode == "I;16" and
                            info.filename.split("/")[-1] == r["filename"], f"invalid P17 input: {info.filename}")
                    x0, y0, x1, y1 = self.box
                    array = self.np.rot90(self.np.asarray(im), 1)
                    require(0 <= x0 < x1 <= array.shape[1] and 0 <= y0 < y1 <= array.shape[0] and
                            [y1-y0, x1-x0] == r["shape"], "invalid P17 box")
                    pixels = array[y0:y1, x0:x1].astype("<u2", copy=False).tobytes(order="C")
                    phase, key, expected = "P17", r["band"], r["crop_sha256"]
                require(hashlib.sha256(pixels).hexdigest() == expected, f"{phase}: pixel mismatch {key}")
                self.counts[phase] += 1

    def result(self):
        require(not self.jobs and self.counts == {"P31": 14, "P17": 22},
                f"incomplete pixel checks: {self.counts}")
        return self.counts


def verify_zip(f, name, expected, pixels=None, member=None, out=None):
    with zipfile.ZipFile(f) as archive:
        seen = set()
        for info in archive.infolist():
            key = safe_name(info.orig_filename)
            require(key == info.filename and key not in seen, f"{name}: duplicate or invalid {key}")
            seen.add(key)
            require(key in expected and info.file_size == expected[key][0],
                    f"{name}: unexpected member or size: {key}")
            with archive.open(info) as src:
                sig = digest(src)
            require(sig == expected[key], f"{name}: member SHA-256 mismatch: {key}")
            if pixels:
                pixels.check(archive, info, sig[1])
        require(seen == expected.keys(), f"{name}: missing members: {sorted(expected.keys() - seen)}")
        if member is not None:
            require(safe_name(member) in seen, f"{name}: member not found: {member}")
            # Only the user supplies the destination. Never extract paths from a ZIP.
            with archive.open(member) as src, out.open("xb") as dest:
                require(digest(src, dest) == expected[member], f"{name}: member changed while copying")
        return len(seen)


def verify_file(path, catalog, expected_name=None, pixels=None, member=None, out=None):
    require(path.is_file(), f"not a regular file: {path}")
    with path.open("rb") as f:
        sig = digest(f)
        name = catalog.drive_by_hash.get(sig)
        if expected_name is not None:
            require(name == expected_name, f"{path}: wrong size or SHA-256 for {expected_name}")
        require(sig in catalog.by_hash, f"{path}: unknown size or SHA-256 ({sig[1]})")
        result = {"path": str(path), "sha256": sig[1], "matches": catalog.by_hash[sig]}
        f.seek(0)
        if name in catalog.members:
            result["zip_members"] = verify_zip(f, name, catalog.members[name], pixels, member, out)
            if out is not None:
                result["written"] = str(out)
        elif member is not None:
            raise ValueError("--member requires a verified Drive ZIP")
        elif name in (INVENTORY, SUMS):
            result["rows"] = verify_list(f, name, catalog.inventory)
        return result


def verify_directory(path, catalog, pixels=None):
    # List actual spellings even on a case-insensitive filesystem. Ignore unrelated files.
    top = {p.name: p for p in path.iterdir()}
    nested = top.get("Voynich_TIFF")
    sub = {p.name: p for p in nested.iterdir()} if nested and nested.is_dir() else {}
    files = {}
    for name in catalog.drive:
        choices = [top[name]] if name in top else []
        if name in (INVENTORY, SUMS) and name in sub:
            choices.append(sub[name])
        require(len(choices) == 1, f"{path}: missing or ambiguous file: {name}")
        files[name] = choices[0]
    checked = {n: verify_file(p, catalog, n, pixels) for n, p in files.items()}
    result = {"path": str(path), "drive_files": len(checked),
              "zip_members": sum(r.get("zip_members", 0) for r in checked.values()),
              "inventory_rows": checked[INVENTORY]["rows"], "checksum_rows": checked[SUMS]["rows"]}
    if pixels:
        result["pixel_sha256"] = pixels.result()
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs="+", metavar="PATH",
                        help="file to identify by SHA-256 or directory of all ten Drive files")
    parser.add_argument("--pixels", action="store_true", help="also check P31 and P17 (requires Pillow and NumPy)")
    parser.add_argument("--member", help="exact member name in one verified ZIP")
    parser.add_argument("--out", type=Path, help="new destination file, never overwritten")
    args = parser.parse_args(argv)
    if (args.member is None) != (args.out is None):
        parser.error("use --member and --out together")
    if args.member is not None and (len(args.paths) != 1 or args.paths[0].is_dir() or args.pixels):
        parser.error("--member and --out require one ZIP, without --pixels")
    if args.pixels and any(not path.is_dir() for path in args.paths):
        parser.error("--pixels requires a complete directory")
    try:
        catalog = Catalog(ROOT)
        for path in args.paths:
            if path.is_dir():
                result = verify_directory(path, catalog, Pixels(ROOT) if args.pixels else None)
            else:
                result = verify_file(path, catalog, member=args.member, out=args.out)
            print(json.dumps({"status": "passed", **result}, ensure_ascii=False))
    except (OSError, ValueError, csv.Error, zipfile.BadZipFile, zlib.error, EOFError,
            KeyError, TypeError, RuntimeError, ImportError, SyntaxError) as exc:
        print(f"verify_sources: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

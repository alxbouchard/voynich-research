#!/usr/bin/env python3
"""Build, check, search or match the offline recovery ledger. No extraction or downloads.

Each row is a reference, including duplicates. Status describes the requested
path. Only location identifies verified local bytes. ZIP, Lazarus and external
reproduction routes are declarations, not evidence of current availability.
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import zlib
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = "sources/recovery.csv"
NOTICES = "docs/PIECES_REFERENCES.md"
OMITTED = "artifacts/omitted_binary_assets.json"
COLUMNS = ("reference", "path", "sha256", "status", "location", "storage",
           "observed_sha256", "source_archive_phase", "source_member",
           "reproduction", "zip_declared", "lazarus_declared", "external_url",
           "supplement_url", "supplement_member")
FREEZES = (
    (24, "FREEZE.json", 55),
    (25, "ANNOTATION_FREEZE.json", 53),
    (25, "FREEZE.json", 33),
    (27, "FREEZE.json", 27),
    (28, "FREEZE.json", 19),
    (29, "FREEZE.json", 43),
)
PIECE = re.compile(r'^<a id="(piece-[0-9a-f]+)"></a>\s+\*\*([^*\n]+)\*\*\s+'
                   r'(?:SHA-256 \x60([a-f0-9]{64})\x60|Référence de répertoire)', re.M)
TREE = re.compile(r"(?:artifacts|research|reproduction|voynich_[a-zA-Z0-9_]+)")
SKIP = {"__pycache__", "tmp", "temp", "cache", "node_modules", "private"}
# In an exported ZIP only use an unmodified extraction. No Git index is available.
ZIP_ROOT = re.compile(r"(?:research|artifacts|reproduction|voynich_(?:20261028|"
                      r"phase[0-9]+(?:_longbudget)?|resources|visual_atlas))")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe(path):
    """Never copy absolute paths, parent components or hidden names into the ledger."""
    require(bool(re.fullmatch(r"[\w][\w +./$()-]*", path))
            and not any(not s or s.startswith(".") for s in path.split("/")),
            "Invalid relative path in source index")
    return path


def local(name):
    p = ROOT
    for part in safe(name).split("/"):
        p = p / part
        require(not p.is_symlink(), "Symlink instead of project metadata")
    return p


def read_json(name):
    return json.loads(local(name).read_text(encoding="utf-8"))


def read_csv(name):
    with local(name).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def replay_sources():
    """Three exact public assets reused by the handoff references."""
    allow = {
        ("38", "sources/caspari-faccini.pdf"): "caspari-faccini.pdf",
        ("43", "sources/upstream/LICENSE"): "VoynichPapers-LICENSE",
        ("51", "sources/iecor/etc/Transcription-and-Transliteration-Policy.md"): "iecor-Transcription-and-Transliteration-Policy.md",
    }
    result = []
    for r in read_csv("reproduction/files.csv"):
        key = r["phase"], r["path"]
        if key in allow:
            require(r["storage"] == "remote" and 0 < int(r["bytes"]) <= 2_000_000, r["path"])
            result.append(dict(name=allow.pop(key), bytes=r["bytes"], url=r["source"], sha256=r["sha256"]))
    require(not allow, "Missing reproduction source records")
    return result


def references():
    text = local(NOTICES).read_text(encoding="utf-8")
    pieces = PIECE.findall(text)
    require(len(pieces) == text.count('<a id="piece-') == 210
            and len({p[0] for p in pieces}) == 210, "Unexpected notice list")
    for anchor, path, sha in pieces:
        yield dict(reference=f"{NOTICES}#{anchor}", path=safe(path), sha256=sha)
    assets = read_json(OMITTED)
    require(len(assets) == 148, "Unexpected omitted asset list")
    for i, item in enumerate(assets):
        yield dict(reference=f"{OMITTED}#/{i}", path=safe(item["path"]),
                   sha256=item["sha256"], source_archive_phase=int(item["source_archive_phase"]),
                   source_member=safe(item["source_member"]))
    for phase, filename, count in FREEZES:
        base = f"voynich_phase{phase}/"
        manifest = base + filename
        entries = read_json(manifest)["files"]
        require(len(entries) == count, f"Unexpected file count in {manifest}")
        for key, sha in sorted(entries.items()):
            path = key if phase == 24 else base + key
            # RFC 6901 fragment keeps the original manifest path unambiguous.
            pointer = key.replace("~", "~0").replace("/", "~1")
            yield dict(reference=f"{manifest}#/files/{pointer}", path=safe(path), sha256=sha)


def zipped_names():
    """Fall back to public research trees in a clean, unpacked source ZIP."""
    # An export has no list of tracked media. Restrict image lookups to public
    # reference names and the published Yale inventory of comparison copies.
    hydrated = {r["path"] for r in read_json("artifacts/file_index.json") if r["storage"] == "gzip"}
    media = {r["path"] for r in references()}
    yale = "research/2026-11-18-consignes-de-couleur/yale/"
    inventory = read_json(yale + "sites-et-temoins.json")
    media.update(yale + safe(r["image"]) for r in inventory["sources"].values())
    for directory in ROOT.iterdir():
        if not ZIP_ROOT.fullmatch(directory.name) or directory.is_symlink():
            continue
        for folder, dirs, files in os.walk(directory):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d.lower() not in SKIP
                       and not (Path(folder) / d).is_symlink()]
            for f in files:
                name = (Path(folder) / f).relative_to(ROOT).as_posix()
                if name in hydrated:
                    continue
                if name.lower().endswith((".png", ".jpg", ".jpeg", ".pdf", ".svg",
                                          ".webp", ".gif", ".zip")) and name not in media:
                    continue
                yield name


def project_names():
    if (ROOT / ".git").exists():
        names = subprocess.check_output(
            ["git", "ls-files", "-z", "--", "voynich_*", "artifacts", "research", "reproduction"],
            cwd=ROOT, stderr=subprocess.DEVNULL).decode("utf-8").split("\0")
    else:
        names = zipped_names()
    for name in names:
        bits = name.split("/")
        if not TREE.fullmatch(bits[0]) or len(bits) < 2:
            continue
        if any(b.startswith(".") or b.lower() in SKIP for b in bits):
            continue
        if name.lower().endswith(("~", ".pyc", ".tmp", ".part", ".writing", ".bak", ".o",
                                  ".so", ".tif", ".tiff", ".npz", ".bin", ".mp4", ".mov",
                                  ".heic", ".webm", ".avi", ".mp3", ".wav")):
            continue
        if not re.fullmatch(r"[\w +./$()-]+", name):
            continue
        p = ROOT
        for part in bits:
            p = p / part
            if p.is_symlink():
                break
        else:
            if p.is_file():
                yield name


def digest(stream):
    sha = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        sha.update(chunk)
    return sha.hexdigest()


def scan(names, rows):
    """Hash the working bytes under tracked names, not the last commit's blobs."""
    wanted = {row["sha256"] for row in rows if row["sha256"]}
    targets = {row["path"] for row in rows if row["sha256"]}
    dirs = {row["path"] for row in rows if not row["sha256"]}
    observed, copies, present_dirs = {}, {}, set()
    for name in sorted(names):
        for folder in dirs:
            if name.startswith(folder + "/"):
                present_dirs.add(folder)
        with (ROOT / name).open("rb") as f:
            sha = digest(f)
        if name in targets or sha in wanted:
            observed[name] = sha
        if sha in wanted:
            copies.setdefault(sha, name)
    return observed, copies, present_dirs


def embedded(names, wanted, observed):
    """Validate member bytes before calling a reproduction route verified."""
    routes = defaultdict(list)
    compressed, packed = {}, {}
    checked = {}

    def gunzip(src):
        if src not in checked:
            if src not in names:
                return None
            try:
                with gzip.open(ROOT / src, "rb") as f:
                    checked[src] = digest(f)
            except (gzip.BadGzipFile, EOFError, zlib.error):
                checked[src] = ""
        return checked[src]

    for row in read_json("artifacts/file_index.json"):
        sha, src = row["sha256"], row["stored_path"]
        if sha in wanted and row["storage"] == "gzip" and gunzip(src) == sha:
            compressed[sha] = src

    previous, data = None, b""
    for row in sorted(read_csv("reproduction/files.csv"), key=lambda r: r["source"]):
        sha, src, kind = row["sha256"], row["source"], row["storage"]
        if sha not in wanted:
            continue
        label = f'{int(row["phase"])}:{safe(row["path"])}'
        state = "declared"
        if kind in ("file", "gzip", "packed"):
            state = "unavailable"
            if src in names:
                if kind == "file":
                    actual = observed.get(src)
                elif kind == "gzip":
                    actual = gunzip(src)
                    if actual == sha:
                        compressed[sha] = src
                else:
                    if src != previous:
                        previous = src
                        try:
                            with gzip.open(ROOT / src, "rb") as f:
                                data = f.read()
                        except (gzip.BadGzipFile, EOFError, zlib.error):
                            data = b""
                    start, length = int(row["offset"]), int(row["bytes"])
                    require(start >= 0 and length >= 0, "Invalid payload bounds")
                    actual = (hashlib.sha256(data[start:start + length]).hexdigest()
                              if start + length <= len(data) else None)
                    if actual == sha:
                        packed.setdefault(sha, f"{src}#{start}+{length}")
                state = "verified" if actual == sha else "different"
        routes[sha].append(f"{label} [{kind},{state}]")
    return compressed, packed, routes


def register(names=None):
    rows = list(references())
    wanted = {r["sha256"] for r in rows if r["sha256"]}
    require(all(re.fullmatch("[0-9a-f]{64}", h) for h in wanted)
            and sum(not r["sha256"] for r in rows) == 5, "Invalid SHA-256 or directory count")
    names = set(project_names() if names is None else names)
    observed, copies, directories = scan(names, rows)
    compressed, packed, routes = embedded(names, wanted, observed)
    archives, originals = defaultdict(list), defaultdict(list)
    external = {r["sha256"]: r["url"] for r in read_csv("sources/external.csv") + replay_sources()}
    supplements = {r["name"]: r for r in read_csv("sources/supplements.csv")}
    extra = {r["sha256"]: (r["url"], "") for r in supplements.values() if not r["entries"]}
    for r in read_csv("sources/supplement_zip.csv"):
        extra.setdefault(r["sha256"], (supplements[r["archive"]]["url"], safe(r["member"])))
    by_path = {(r["member"], r["sha256"]): (supplements[r["archive"]]["url"], r["member"])
               for r in read_csv("sources/supplement_zip.csv")}
    for row in read_csv("sources/zip.csv"):
        if row["sha256"] in wanted:
            archives[row["sha256"]].append(safe(row["archive"]) + "!" + safe(row["member"]))
    for row in read_csv("sources/lazarus.csv"):
        if row["sha256"] in wanted:
            require(re.fullmatch(r"https://drive\.google\.com/file/d/[\w-]+/view",
                                 row["original"]), "Invalid Lazarus original URL")
            originals[row["sha256"]].append(row["original"])

    for row in rows:
        path, expected = row["path"], row["sha256"]
        actual = observed.get(path, "")
        storage = location = ""
        if not expected:
            status = "directory" if path in directories else "missing_directory"
        else:
            if actual == expected:
                status, storage, location = "present", "file", path
            else:
                status = "different" if actual else "missing"
                for method, matches in (("copy", copies), ("gzip", compressed), ("packed", packed)):
                    if expected in matches:
                        storage, location = method, matches[expected]
                        break
        url, member = by_path.get((path, expected), extra.get(expected, ("", "")))
        row.update(status=status, location=location, storage=storage, observed_sha256=actual,
                   reproduction=" | ".join(sorted(routes[expected])),
                   zip_declared=" | ".join(sorted(archives[expected])),
                   lazarus_declared=" | ".join(sorted(originals[expected])),
                   external_url=external.get(expected, ""),
                   supplement_url=url, supplement_member=member)
    return rows


def encode(rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def routed(r):
    return bool(r["sha256"] and any(r[k] for k in ("location", "supplement_url", "zip_declared", "external_url")))


def source_requests(records, index):
    """Group duplicate ledger references without treating revisions as interchangeable."""
    grouped = defaultdict(list)
    for item in records:
        if item["sha256"] and not routed(item):
            grouped[(item["path"], item["sha256"])].append(item["reference"])
    for (path, sha), refs in sorted(grouped.items()):
        safe(path)
        require(re.fullmatch("[a-f0-9]{64}", sha), "Expected a full SHA-256")
        entries = [e for e in index if path.startswith(e["folder"] + "/")]
        require(entries, "Assign a research entry to the missing source " + path)
        yield {
            "ids": " ".join(e["id"] for e in entries),
            "path": path,
            "sha256": sha,
            "review": "private_log" if path.endswith(".log") else "check_rights",
            "reports": " | ".join(dict.fromkeys(e["report"] for e in entries)),
            "references": " | ".join(sorted(refs)),
        }


def missing_csv(records):
    out = io.StringIO(newline="")
    fields = ("ids", "path", "sha256", "review", "reports", "references")
    writer = csv.DictWriter(out, fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(source_requests(records, read_json("sources/research.json")))
    return out.getvalue().encode("utf-8")


def identify(candidate):
    """Read a single regular file. Return public matches only, even on failure."""
    require(not candidate.is_symlink() and candidate.is_file(),
            "Supply one regular file without symlinks or special files")
    with candidate.open("rb") as stream:
        sha = digest(stream)
    hits = [{"path": safe(r["path"]), "reference": r["reference"],
             "sha256": sha, "has_route": routed(r),
             "private_log": r["path"].endswith(".log")}
            for r in read_csv(OUTPUT) if r["sha256"] == sha]
    return {"matched": bool(hits), "references": hits}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("build", help="write the recovery ledger")
    commands.add_parser("check", help="compare the ledger with a fresh scan without writing")
    commands.add_parser("find", help="search the saved CSV, without rescanning").add_argument("text")
    commands.add_parser("identify", help="match one regular file by content, without copying or uploading").add_argument("file", type=Path)
    args = parser.parse_args()
    if args.action == "identify":
        result = identify(args.file)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["matched"] else 1
    if args.action == "find":
        key = args.text.strip().casefold()
        require(key, "Supply a nonempty search string")
        hits = [r for r in read_csv(OUTPUT) if any(key in v.casefold() for v in r.values())]
        sys.stdout.write(encode(hits))
        return 0 if hits else 1

    rows = register()
    encoded = encode(rows).encode("utf-8")
    output = local(OUTPUT)
    if args.action == "build":
        output.write_bytes(encoded)
    elif not output.is_file() or output.read_bytes() != encoded:
        print("Recovery ledger differs or is missing. Review the inputs before rebuilding.",
              file=sys.stderr)
        return 1
    if __package__:
        from .recover import manifest, selected
    else:
        from recover import manifest, selected
    plan = manifest(selected([], False, ivtff=True, available=True))
    expected = (json.dumps(plan, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    missing = local("sources/missing.csv")
    requests = missing_csv(rows)
    if args.action == "build":
        missing.write_bytes(requests)
    elif not missing.is_file() or missing.read_bytes() != requests:
        print("Missing source list changed. Check the underlying inventory first.", file=sys.stderr)
        return 1
    destination = local("sources/acquisition.json")
    if args.action == "build":
        destination.write_bytes(expected)
    elif not destination.is_file() or destination.read_bytes() != expected:
        print("Acquisition plan differs or is missing. Check the source lists first.", file=sys.stderr)
        return 1
    print(f"OK {OUTPUT}, {len(rows)} references · {len(plan['outputs'])} export paths with IVTFF")
    for key in ("status", "storage"):
        print(key, dict(sorted(Counter(r[key] or "-" for r in rows).items())))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyError, ValueError, OSError, csv.Error, subprocess.CalledProcessError) as exc:
        # Suppress local filesystem paths on I/O errors.
        print("Error:", type(exc).__name__ if isinstance(exc, OSError) else str(exc),
              file=sys.stderr)
        sys.exit(2)

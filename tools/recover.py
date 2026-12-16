#!/usr/bin/env python3
"""Locate, verify or export historical files to a NEW directory. Offline by default.

--omitted selects the non-log paths of the phase 1–17 binary inventory.
Only --fetch-public contacts the named public source sites, never Google Drive.
"""
import argparse
import collections
import csv
import gzip
import hashlib
from pathlib import Path
import sys
import urllib.parse
import urllib.request
import zipfile

if __package__:
    from .catalogue import ROOT, rows, require
    from .recovery import local, safe
    from .verify_sources import digest
else:
    from catalogue import ROOT, rows, require
    from recovery import local, safe
    from verify_sources import digest


def selected(names, omitted, ivtff=False):
    refs = rows("recovery")
    names = set(names)
    if omitted:
        names.update(r["path"] for r in refs if r["reference"].startswith("artifacts/omitted_binary")
                     and not r["path"].endswith(".log"))
    result = {}
    for r in refs:
        if r["path"] in names:
            path = safe(r["path"])
            require(r["sha256"], "Directory has no file digest " + path)
            require(path not in result or r["sha256"] == result[path]["sha256"], path)
            result[path] = r
    if set(result) != names:
        raise ValueError("Unknown path(s) " + ", ".join(sorted(names - set(result))))
    if ivtff:
        for r in rows("ivtff"):
            name = safe(r["name"])
            require("/" not in name and name not in result, name)
            result[name] = dict(sha256=r["sha256"], storage="file", location=r["local"],
                                supplement_url="", zip_declared="", external_url=r["url"])
    return result


def source_plan(refs):
    archives = {r["name"]: r for r in rows("drive") + rows("supplements")}
    remote = {r["url"]: r for r in list(archives.values()) + rows("external") + rows("ivtff")}
    for path, r in sorted(refs.items()):
        if r["location"]:
            yield path, r["storage"], r["location"], "", None
        elif r["supplement_url"]:
            item = remote[r["supplement_url"]]
            yield path, "supplement", item["name"], r["supplement_member"], item
        elif r["zip_declared"]:
            name, member = r["zip_declared"].split(" | ")[0].split("!", 1)
            yield path, "archive", name, member, archives[name]
        elif r["external_url"]:
            item = remote[r["external_url"]]
            yield path, "external", item["name"], "", item
        else:
            yield path, "unavailable", "", "", None


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Unexpected redirect. Check the upstream URL manually.")


def fetch(item):
    """Only public URLs explicitly recorded in the external source snapshot."""
    url = urllib.parse.urlsplit(item["url"])
    allowed = {"voynich.nu", "www.voynich.nu", "manuscriptroadtrip.wordpress.com"}
    require(url.scheme == "https" and url.netloc in allowed and not url.query and not url.fragment,
            "Unexpected public source")
    length = int(item["bytes"])
    require(0 < length <= 16 * 1024 * 1024, item["name"])
    client = urllib.request.build_opener(NoRedirect())
    req = urllib.request.Request(item["url"], headers={
        "User-Agent": "Voynich-Research/1.0 (+https://github.com/alxbouchard/voynich-research)",
        "Accept": "*/*"})
    with client.open(req, timeout=45) as stream:
        raw = stream.read(length + 1)
    require(len(raw) == length and hashlib.sha256(raw).hexdigest() == item["sha256"], item["name"])
    return raw


def local_content(kind, where):
    if kind in {"file", "copy"}:
        return local(where).read_bytes()
    if kind == "gzip":
        with gzip.open(local(where), "rb") as stream:
            return stream.read()
    if kind == "packed":
        src, extent = where.split("#")
        start, size = map(int, extent.split("+"))
        require(start >= 0 and size >= 0, extent)
        with gzip.open(local(src), "rb") as stream:
            stream.seek(start)
            content = stream.read(size)
        require(len(content) == size, where)
        return content
    raise ValueError("Unknown storage " + kind)


def recover(refs, inputs, fetch_public, out):
    plan = list(source_plan(refs))
    bundles = {(a["name"], a["url"]) for _, _, _, _, a in plan if a}
    missing = [path for path, kind, _, _, _ in plan if kind == "unavailable"]
    if missing:
        raise ValueError("No verified recovery route for " + ", ".join(missing)
                         + ". See tools/recovery.py find for leads.")
    print(f"{len(refs)} paths · {len(bundles)} source files")
    for name, url in sorted(bundles):
        print(name, url)
    if inputs is None and out is None and not fetch_public:
        print("Plan only. Use --inputs DIR to verify or --out NEW_DIR to export.")
        return

    # Read in groups. Check each archive on the same open handle before reading
    # its members. The destination comes from a validated historical path, never
    # from an archive header. No source is executed or deserialized as code.
    groups = collections.defaultdict(list)
    for path, kind, where, member, item in plan:
        if item:
            require("/" not in safe(where), where)
            present = inputs is not None and (inputs / where).is_file()
            require(present or (fetch_public and kind == "external"), "Missing local file " + where)
        else:
            present = True
        groups[kind, where, present].append((path, member, item))

    if out:
        require(not out.resolve().is_relative_to(ROOT), "Choose a new directory outside the repository")
        out.mkdir()

    def verify_and_save(path, payload):
        require(hashlib.sha256(payload).hexdigest() == refs[path]["sha256"], path)
        if out:
            target = out / safe(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            require(target.resolve().is_relative_to(out.resolve()), path)
            with target.open("xb") as stream:
                stream.write(payload)

    for (kind, where, present), jobs in groups.items():
        item = jobs[0][2]
        if not item or not present:
            payload = local_content(kind, where) if not item else fetch(item)
            for path, _, _ in jobs:
                verify_and_save(path, payload)
            continue
        with (inputs / where).open("rb") as stream:
            require(digest(stream) == (int(item["bytes"]), item["sha256"]), where)
            stream.seek(0)
            if jobs[0][1]:
                with zipfile.ZipFile(stream) as archive:
                    for path, member, _ in jobs:
                        verify_and_save(path, archive.read(member))
            else:
                payload = stream.read()
                for path, _, _ in jobs:
                    verify_and_save(path, payload)
    print(f"OK · {len(plan)} paths · {len({r['sha256'] for r in refs.values()})} distinct SHA-256"
          + (f" · {out}" if out else " · verification only"))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("paths", nargs="*", help="exact path(s) in sources/recovery.csv")
    cli.add_argument("--omitted", action="store_true", help="phase 1–17 binary inventory except logs")
    cli.add_argument("--ivtff", action="store_true", help="all eight IVTFF files at the export root")
    cli.add_argument("--inputs", type=Path, help="directory with the source files, keep the listed names")
    cli.add_argument("--fetch-public", action="store_true", help="fetch missing public files from external.csv or ivtff.csv")
    cli.add_argument("--out", type=Path, help="write matching files under a new directory outside the repository")
    args = cli.parse_args()
    if not (args.paths or args.omitted or args.ivtff):
        cli.error("Specify an exact path, --omitted or --ivtff")
    recover(selected(args.paths, args.omitted, args.ivtff), args.inputs, args.fetch_public, args.out)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, csv.Error, zipfile.BadZipFile, EOFError) as exc:
        sys.exit(f"Recovery stopped: {exc}")

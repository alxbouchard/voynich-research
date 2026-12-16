#!/usr/bin/env python3
"""Package a pinned, text-only reading kit. Never read untracked files or run study scripts."""
import argparse
from collections import defaultdict
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from urllib.parse import quote
import zipfile

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/alxbouchard/voynich-research"
GUIDES = (
    "docs/REPRISE.md", "AGENTS.md", "CONTRIBUTING.md", "NOTICE.md", "docs/ORDRE_DES_PAGES.md",
    "docs/PISTES.md", "docs/BILAN.md", "docs/PHASES.md", "DECOUVERTES.md", "docs/SOURCES.md",
    "docs/REPRODUCTION.md", "docs/REPRODUCTION_37_51.md", "sources/README.md", "sources/REGIONS.md",
    "sources/EDITION.md", "sources/PANELS.md", "sources/DERIVATIVES.md",
)
CATALOGUES = (
    "research.json", "acquisition.json", "commands.csv", "commits_23_36.csv", "documents.csv", "drive.csv",
    "external.csv", "ivtff.csv", "lazarus.csv", "links.csv", "recovery.csv", "references.csv", "regions.csv",
    "supplement_zip.csv", "supplements.csv", "yale.csv", "zip.csv",
)
TABLES = ("contacts.csv", "orders.csv", "margins.csv", "details.csv")
S150 = "research/2026-12-15-les-deux-moities/resultats/"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def sha(content):
    return hashlib.sha256(content).hexdigest()


def git(*args, raw=None):
    return subprocess.run(["git", *args], cwd=ROOT, input=raw, stdout=subprocess.PIPE, check=True).stdout


def read_records(rev):
    """Obtain the exact Git blobs even on platforms with automatic line-ending conversion."""
    require(re.fullmatch("[0-9a-f]{40}", rev), "use a full Git SHA-1 commit")
    index = git("cat-file", "blob", rev + ":sources/research.json")
    entries = json.loads(index)
    names = set(GUIDES) | {"sources/" + p for p in CATALOGUES} | {S150 + p for p in TABLES}
    for e in entries:
        path = e["report"]
        require(re.fullmatch(r"[\w./-]+\.(?:md|txt)", path) and not path.startswith("/")
                and not any(p.startswith(".") for p in path.split("/")), "unsafe report path")
        names.add(path)
    paths = sorted(names)
    query = "".join(rev + ":" + name + "\n" for name in paths).encode()
    stream = io.BytesIO(git("cat-file", "--batch", raw=query))
    blobs = {}
    for path in paths:
        header = stream.readline().split()
        require(len(header) == 3 and header[1] == b"blob", path)
        payload = stream.read(int(header[2]))
        require(stream.read(1) == b"\n" and b"\0" not in payload, path)
        payload.decode("utf-8")
        blobs[path] = payload
    require(not stream.read() and blobs["sources/research.json"] == index, "batch inventory")
    return entries, blobs


def assemble(rev):
    entries, documents = read_records(rev)
    ids = defaultdict(list)
    links = []
    for item in entries:
        p = item["report"]
        require(sha(documents[p]) == item["report_sha256"], p)
        ids[p].append(item["id"])
    records, payload = [], {}
    base = REPO + "/blob/" + rev + "/"
    for name, body in sorted(documents.items()):
        # Keep research Markdown as plain source text. Its original relative links
        # require the complete repository, and embedded URLs must not load on open.
        if name in ids:
            path = "reports/" + "_".join(ids[name]) + ".txt"
        elif name in GUIDES:
            path = "guides/" + name.replace("/", "_") + ".txt"
        else:
            path = name
        require(path not in payload and re.fullmatch(r"[\w./-]+", path)
                and ".." not in PurePosixPath(path).parts and not path.startswith("/"), path)
        payload[path] = body
        records.append(dict(path=path, original=name, ids=ids.get(name, []), sha256=sha(body),
                            bytes=len(body), url=base + quote(name)))
    lookup = {r["original"]: r for r in records}
    for e in entries:
        r = lookup[e["report"]]
        summary = e.get("question", e.get("title", "")).replace("|", " ")
        links.append(f'| {e["id"]} | [{summary}]({r["path"]}) | [GitHub]({r["url"]}) |')
    listed = "\n".join(f'- [{p}]({lookup[p]["path"]}) · [GitHub]({lookup[p]["url"]})' for p in GUIDES)
    intro = f"""# Voynich MS 408 · Reading kit / Dossier de lecture

[GitHub revision / Révision GitHub]({REPO}/tree/{rev}) · [Source plan](sources/acquisition.json) · [Index JSON](sources/research.json) · [File map](manifest.json)

**FR** — [Commencer ici](guides/docs_REPRISE.md.txt). Aucun déchiffrement validé. Lire les limites, les contrôles négatifs et les corrections avant de proposer une hypothèse. [Ordre des feuillets](guides/docs_ORDRE_DES_PAGES.md.txt) · [Comment contribuer](guides/CONTRIBUTING.md.txt).

**EN** — [Instructions for contributors and AI agents](guides/AGENTS.md.txt). No verified decipherment. Preserve failed controls and prior exposure of evaluation data. Look up the closest earlier tests before attempting a new one.

- {len(entries)} entries / entrées, {len(ids)} distinct reports / rapports distincts. S158–160 share one report.
- `manifest.json` maps each file to its original path, pinned link, byte count and SHA-256. Join `ids` in the catalogues to `id` in `sources/research.json`. Start with one ID. Some documents support multiple studies.
- `sources/acquisition.json` lists source downloads and expected hashes. It covers specific historical inventories. Check the unavailable count before claiming completeness. `sources/commands.csv` indexes cited commands. Inspect each dependency before execution.
- Offline texts retain their original Markdown and line numbering. Follow the GitHub link for working relative links and figures. Images, executables, full replay datasets and private workspaces are outside this kit. Use a full clone for the commands in the guides.
- Les fichiers texte conservent le balisage et les numéros de ligne. Utiliser les liens GitHub pour les illustrations et les liens relatifs, et le dépôt complet pour les commandes. Les chemins dans les CSV se rapportent au dépôt d’origine. Conserver les crédits et vérifier les conditions de réutilisation.
- [Crédits et licences / Credits and terms](guides/NOTICE.md.txt) · [Sources](guides/sources_README.md.txt) · [S150 margins](research/2026-12-15-les-deux-moities/resultats/margins.csv)
- Run `shasum -a 256 -c SHA256SUMS.txt` in the extracted directory to check local bytes. Compare the archive hash with the published one separately.

## Guides

{listed}

## Index

| ID | Local copy / Texte local | Pinned report / Rapport à la révision citée |
|---|---|---|
"""
    payload["START_HERE.md"] = (intro + "\n".join(links) + "\n").encode()
    manifest = dict(schema=1, revision=rev, repository=REPO, entries=len(entries),
                    reports=len(ids), records=records)
    payload["manifest.json"] = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode()
    payload["SHA256SUMS.txt"] = "".join(f"{sha(b)}  {p}\n" for p, b in sorted(payload.items())).encode()
    return payload


def pack(payload):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, content in sorted(payload.items()):
            item = zipfile.ZipInfo(name, (2026, 12, 16, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            z.writestr(item, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return buf.getvalue()


def compare(path, expected):
    """Compare decompressed data. Different DEFLATE builds can change ZIP bytes."""
    with zipfile.ZipFile(path) as z:
        require(sorted(z.namelist()) == sorted(expected), "kit inventory mismatch")
        for name, content in expected.items():
            row = z.getinfo(name)
            require(row.file_size == len(content) and z.read(name) == content, name)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("revision", help="full Git commit ID containing the indexed reports")
    task = cli.add_mutually_exclusive_group()
    task.add_argument("--out", type=Path, help="new ZIP file outside the checkout")
    task.add_argument("--verify", type=Path, help="compare existing archive with Git without extraction")
    args = cli.parse_args()
    content = assemble(args.revision)
    if args.verify:
        compare(args.verify, content)
        print("OK", len(content), "members identical to the expected snapshot and generated index")
        return
    archive = pack(content)
    print(len(content), "members", len(archive), "bytes", sha(archive))
    if args.out:
        require(not args.out.resolve().is_relative_to(ROOT), "choose a new file outside the checkout")
        with args.out.open("xb") as stream:
            stream.write(archive)
        compare(args.out, content)


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        sys.exit(f"Stopped: {exc}")

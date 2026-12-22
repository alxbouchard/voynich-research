"""Build the offline handoff from published tables and pinned source metadata.

Read-only by default. No network, decryption, downloads or source execution.
Acquisition tables in sources/ are curated snapshots, never overwritten here.
"""
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
from urllib.parse import parse_qsl, urlsplit
import posixpath
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "sources"
RES = "voynich_resources/"
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
SHA = re.compile("[0-9a-f]{64}")
DRIVE = re.compile(r"https://drive\.google\.com/file/d/([a-zA-Z0-9_-]+)/view")
SUPPLEMENTS = {
    "P51-extension": "voynich_phase51_longbudget/fin_deux_essais/RAPPORT.md",
    "Prague-Rome": "research/2026-12-15-prague-rome/RAPPORT.md",
    "S161-pilot": "research/2026-12-16-retour-a-lencrier/pilot/DECISIONS.md",
    "S161-model": "research/2026-12-16-physique-de-la-plume/README.md",
    "S161-model-followup": "research/2026-12-16-physique-de-la-plume/suite/README.md",
    "R7": "research/2026-12-20-round-7/README.md",
    "R8": "research/2026-12-20-round-8/README.md",
    "R8B": "research/2026-12-20-round-8b/README.md",
    "R13": "research/2026-12-22-round-13/README.md",
}
# Anchor the inferred numbering without depending on Git history at run time.
FIRST_161 = "c138f9f3a9e3e8af1a7b6524c9cc7c4aba19d25396f476d3ff0e32bd1bb2c3ae"


def require(ok, label):
    if not ok:
        raise ValueError(f"Invalid or missing record: {label}")


def located(name):
    path = ROOT / name
    require(path.resolve().is_relative_to(ROOT) and path.exists(), name)
    return path


def read(name):
    return located(name).read_text(encoding="utf-8")


def data(name):
    return json.loads(read(name))


def rows(name):
    with located("sources/" + name + ".csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def digest(name):
    return hashlib.sha256(located(name).read_bytes()).hexdigest()


def table(records):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return buf.getvalue()


def unique(records, key):
    result = {}
    for row in records:
        k = key(row)
        require(k not in result, k)
        result[k] = row
    return result


def reports():
    """One stable ID per entry. The source report is not always unique."""
    phases = {}
    for line in read("docs/BILAN.md").splitlines():
        if re.match(r"^\| \d+ \|", line):
            n, question, observation, limit = line.strip("| ").split(" | ")
            require(n not in phases, n)
            phases[n] = dict(id="P" + n, question=question, observation=observation, limit=limit)
    seen = set()
    for line in read("docs/PHASES.md").splitlines():
        if not re.match(r"^\| \d+ \|", line):
            continue
        n, _, _, _ = line.strip("| ").split(" | ")
        require(n in phases and n not in seen, n)
        seen.add(n)
        links = {k: located("docs/" + p).resolve().relative_to(ROOT).as_posix()
                 for k, p in LINK.findall(line)}
        report = links.pop("Lire" if "Lire" in links else "RAPPORT.md")
        group = ("snapshot_1_17" if int(n) <= 17 else "restored_18_22" if int(n) <= 22
                 else "partial_23_36" if int(n) <= 36 else "replay_37_51")
        phases[n].update(report=report, folder=links.pop("Dossier"), links=links, group=group)
    require(seen == set(phases) and set(range(1, 52)) <= set(map(int, seen)), "phase coverage")
    entries = [phases[n] for n in sorted(phases, key=int)]

    studies = {}
    body = read("DECOUVERTES.md").split("## Études thématiques\n")[1]
    for line in body.splitlines():
        if not line.startswith("| ["):
            continue
        m = re.fullmatch(r"\| \[(\d+) · (.*?)\]\((.*?)\) \| (.*?) \|", line)
        require(m, line)
        n, title, report, observation = m.groups()
        require(int(n) not in studies and str(int(n)) == n, n)
        origin = "inferred_from_index" if int(n) <= 83 else "journal" if int(n) <= 89 else "title"
        studies[int(n)] = dict(id="S" + n, title=title, report=report,
                               folder=PurePosixPath(report).parent.as_posix(),
                               observation=observation, numbering=origin)
    require(set(studies) == set(range(1, len(studies) + 1)), "study sequence")
    first = "".join(studies[i]["report"] + "\n" for i in range(1, 162))
    require(hashlib.sha256(first.encode()).hexdigest() == FIRST_161, "original ID mapping")
    entries.extend(studies[i] for i in sorted(studies))
    for label, report in SUPPLEMENTS.items():
        title = next(line[2:] for line in read(report).splitlines() if line.startswith("# "))
        entries.append(dict(id=label, title=title, report=report,
                            folder=PurePosixPath(report).parent.as_posix(), group="supplement"))
        if label == "R13":
            # This self-contained study is available before its index is merged.
            entries[-1]["report_revision"] = "e3147c7bee742977cb7e5addb14778491c3b58d8"
    for entry in entries:
        if entry["id"] == "P51-extension":
            entry["folder"] = "voynich_phase51_longbudget"
        entry["report_sha256"] = digest(entry["report"])
        require(located(entry["folder"]).is_dir(), entry["id"])
    return entries


def research_paths():
    """Limit source discovery to versioned research trees, with a clean ZIP fallback."""
    if (ROOT / ".git").exists():
        git = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        paths = git.decode("utf-8").split("\0")
    else:  # Clean GitHub source ZIP with no generated or personal files.
        hydrated = {r["path"] for r in data("artifacts/file_index.json") if r["storage"] == "gzip"}
        paths = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
                 if p.is_file() and p.relative_to(ROOT).as_posix() not in hydrated]
    return sorted(name for name in paths if name.startswith(
        ("voynich_", "research/", "reproduction/", "artifacts/"))
        and not any(c.startswith(".") or c in {"__pycache__", "tmp", "node_modules", "private"}
                    for c in PurePosixPath(name).parts))


def ids(entries, name):
    return " ".join(e["id"] for e in entries if name.startswith(e["folder"] + "/"))


def documents(entries, paths):
    """Index source notes, protocols and provenance files, not every output."""
    names = re.compile(r"sourc|provenance|upstream|attribution|bibliog|credits?|licen[cs]e|notice"
                       r"|read.?me|manifest|sha256|freeze|protocol|method|reproduc|prereg|calibr"
                       r"|source_inputs|download_log|inventaire|^plan[_.]|^decision|^environment"
                       r"|^predictions|^references|^image_audit|crops|^file_index", re.I)
    records = []
    for name in paths:
        p = PurePosixPath(name)
        if not names.search(p.name) or p.suffix.lower() not in {"", ".csv", ".tsv", ".txt", ".md", ".json"}:
            continue
        records.append(dict(ids=ids(entries, name), path=name, bytes=located(name).stat().st_size,
                            sha256=digest(name)))
    return records


def programs(entries, paths):
    """Inventory literal Python script calls in research notes. Never run them."""
    call = re.compile(r"(?<![\w.])python(?:3(?:\.\d+)?)?[ \t]+(?:-[BEIOsuX]+[ \t]+)*([\w./-]+\.py)\b")
    known = {p for p in paths if p.endswith(".py")}
    if (ROOT / ".git").exists():
        tools = subprocess.check_output(["git", "ls-files", "-z", "--", "tools/*.py"], cwd=ROOT)
        known.update(n for n in tools.decode("utf-8").split("\0") if n.endswith(".py"))
    else:
        known.update("tools/" + p.name for p in (ROOT / "tools").glob("*.py") if p.is_file())
    folders = {r["id"]: r["folder"] for r in entries}
    for name in paths:
        if not name.endswith(".md") or set(PurePosixPath(name).parts) & {"sources", "vendor", "upstream"}:
            continue
        tags = ids(entries, name)
        if not tags:
            continue
        roots = [folders[t] for t in tags.split()]
        cwd = posixpath.dirname(name)
        for line, text in enumerate(read(name).splitlines(), 1):
            if text.lstrip().startswith(("\x60\x60\x60", "~~~")):
                cwd = posixpath.dirname(name)
            cd = re.fullmatch(r"\s*cd +([\w./-]+)\s*", text)
            if cd and not cd[1].startswith("/"):
                cwd = posixpath.normpath(posixpath.join(cwd, cd[1]))
            for m in call.finditer(text):
                prog = m[1]
                placeholder = prog.startswith(("chemin-local/", "/chemin/vers/"))
                if prog.startswith("/") and not placeholder:
                    continue
                script = posixpath.basename(prog) if placeholder else prog
                dirs = [cwd, posixpath.dirname(name), *roots, ""]
                options = [posixpath.normpath(posixpath.join(d, script)) for d in dirs]
                matches = [p for p in options if p in known]
                if matches:
                    state, resolved = "in_tree", matches[0]
                elif tags == "S132" and prog.startswith("scripts/"):
                    state, resolved = "upstream", ""
                else:
                    nearby = sorted(p for p in known if posixpath.basename(p) == posixpath.basename(script)
                                    and any(p.startswith(d + "/") for d in roots))
                    state = "nearby_check_cwd" if nearby else "unresolved"
                    resolved = " | ".join(nearby)
                yield dict(ids=tags, cited_in=name, line=line, program=prog,
                           lookup=state, resolved_path=resolved)


def public_url(url):
    """Only cite public URL forms. Do not duplicate cloud or credential links."""
    if not url.startswith(("https://", "http://")) or re.search(r'[\s<>"{}\\]', url):
        return None
    u = urlsplit(url)
    if (not u.hostname or u.username or u.password or "." not in u.hostname
            or u.hostname in {"drive.google.com", "docs.google.com", "localhost"}
            or u.hostname.endswith((".local", ".internal")) or u.hostname.replace(".", "").isdigit()):
        return None
    if any(re.search(r"session|ssid|token|auth|signature|credential|password|key", k, re.I)
           for k, _ in parse_qsl(u.query, keep_blank_values=True)):
        return None
    return u.hostname


def structured_links(entries, paths):
    """Index references in static JSON values and table cells without opening URLs.

    A row records the first location of a given URL within one source file
    and its number of occurrences. JSON locations are RFC 6901 pointers.
    CSV/TSV record and field numbers start at one, including headers.
    """
    def leaves(value, pointer=""):
        if isinstance(value, dict):
            for key, child in value.items():
                yield from leaves(child, pointer + "/" + key.replace("~", "~0").replace("/", "~1"))
        elif isinstance(value, list):
            for i, child in enumerate(value):
                yield from leaves(child, pointer + "/" + str(i))
        elif isinstance(value, str):
            yield pointer, value

    def cells(raw, name):
        if name.endswith(".json"):
            yield from leaves(json.loads(raw))
        else:
            delimiter = "\t" if name.endswith(".tsv") else ","
            text = io.StringIO(raw.decode("utf-8-sig"), newline="")
            for i, row in enumerate(csv.reader(text, delimiter=delimiter), 1):
                for j, value in enumerate(row, 1):
                    yield f"R{i}C{j}", value

    for name in paths:
        if not name.endswith((".csv", ".json", ".tsv")):
            continue
        raw = located(name).read_bytes()
        if b"http" not in raw:
            continue
        tags, seen = ids(entries, name), {}
        table_phases = {}
        if name == "reproduction/files.csv":
            table_phases = {i: "P" + r["phase"] for i, r in enumerate(
                csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")), 2)}
        for pos, url in cells(raw, name):
            domain = public_url(url)
            if not domain or domain in {"iiif.io", "www.w3.org"}:
                continue
            if url not in seen:
                seen[url] = dict(ids=tags, domain=domain, url=url, cited_in=name, first=pos, occurrences=0)
            if table_phases:
                phase = table_phases[int(pos[1:].split("C")[0])]
                assigned = seen[url]["ids"].split()
                if phase not in assigned:
                    seen[url]["ids"] = " ".join(assigned + [phase])
            seen[url]["occurrences"] += 1
        yield from seen.values()


def links(entries, paths):
    """Locate explicit links as cited, without crawling or trusting the targets."""
    # Handle balanced parentheses one level deep in inline Markdown URLs.
    pattern = re.compile(r"\]\((https?://(?:[^\s()<>]|\([^()\s<>]*\))+)\)")
    records = []
    for name in paths:
        if not name.endswith(".md"):
            continue
        tags = ids(entries, name)
        for line, text in enumerate(read(name).splitlines(), 1):
            for url in dict.fromkeys(pattern.findall(text)):
                domain = public_url(url)
                if domain:
                    records.append(dict(ids=tags, domain=domain, url=url, cited_in=name, line=line))
    return records


def verify_restoration():
    """Check the five frozen inventories without running archived programs."""
    count = 0
    manifest = data("reproduction/phase18-22.json")
    require([p["phase"] for p in manifest["phases"]] == list(range(18, 23)), "18–22")
    for phase in manifest["phases"]:
        root = "voynich_phase%d/" % phase["phase"]
        name = root + "SHA256SUMS.json"
        require(digest(name) == phase["inventory_sha256"], name)
        items = data(name)
        if "files" in items:
            items = unique(items["files"], lambda row: row["path"])
        require(len(items) == phase["files"], name)
        for path, record in items.items():
            require(".." not in PurePosixPath(path).parts, path)
            source = root + path
            require(located(source).stat().st_size == record["bytes"]
                    and digest(source) == record["sha256"], source)
            count += 1
    return count


def holdings():
    """Join by archival identity. Equal bytes can have different provenances."""
    drive = unique(rows("drive"), lambda r: r["name"])
    members = unique(rows("zip"), lambda r: (r["archive"], r["member"]))
    images = unique(rows("lazarus"), lambda r: r["original"])
    inventories = [r for r in images.values() if r["inventory_path"]]
    for r in list(drive.values()) + list(members.values()) + list(images.values()):
        require(SHA.fullmatch(r["sha256"]) and int(r["bytes"]) > 0, r["sha256"])
    for name, r in drive.items():
        require(DRIVE.fullmatch(r["url"]) and PurePosixPath(r["path"]).name == name, name)
        require(int(r["entries"] or 0) == sum(k[0] == name for k in members), name)
    for archive, name in members:
        require(archive in drive and ".." not in PurePosixPath(name).parts
                and not name.startswith(("/", "\\")), name)
        if name.endswith((".txt", ".json", ".py")):
            require(digest(RES + name) == members[archive, name]["sha256"], name)
    for url, r in images.items():
        require(DRIVE.fullmatch(url) and (not r["mirror"] or DRIVE.fullmatch(r["mirror"])), url)
        if r["archive"] or r["member"]:
            item = members[r["archive"], r["member"]]
            require((item["sha256"], item["bytes"]) == (r["sha256"], r["bytes"]), url)
    require(len(unique(inventories, lambda r: r["inventory_path"])) == 429, "TIFF inventory")
    require(len(images) == 479 and len(members) == 294 and len(drive) == 10, "Drive snapshot")
    require(sum(bool(i["mirror"] or i["archive"]) for i in inventories) == 136, "TIFF mirrors")
    require(sum(int(i["bytes"]) for i in inventories) == 43177671106, "TIFF bytes")

    by_path = unique([r for r in members.values() if not r["member"].endswith((".json", ".txt", ".py"))],
                     lambda r: r["member"])
    manifest = data(RES + "DOWNLOAD_MANIFEST.json")
    require(manifest["materials"] == data(RES + "materials/source_index.json"), "materials")
    for item in manifest["materials"]:
        name = "materials/" + item["filename"]
        require(by_path[name]["sha256"] == item["sha256"]
                and int(by_path[name]["bytes"]) == item["bytes"], name)
    for item in manifest["msi"]:
        original = "https://drive.google.com/file/d/" + item["id"] + "/view"
        row = images[original]
        require(row["member"] == item["path"] and row["sha256"] == item["sha256"]
                and row["bytes"] == str(item["size"]), original)
    require(len(by_path) == sum(len(manifest[k]) for k in ("materials", "msi", "yale")), "assets")
    require(manifest["yale"] == data(RES + "yale/image_index.json"), "Yale index")
    iiif = data(RES + "yale/yale_manifest.json")
    canvases = unique(iiif["items"], lambda r: r["items"][0]["items"][0]["body"]["id"])
    require(len(canvases) == len(manifest["yale"]) == 213, "Yale views")
    yale = []
    for item in manifest["yale"]:
        archive = by_path[item["path"]]
        url = item["url"]
        canvas = canvases[url]
        oid = canvas["id"].split("/")[-1]
        require(oid.isdecimal() and url == f"https://collections.library.yale.edu/iiif/2/{oid}/full/full/0/default.jpg", url)
        require(item["sha256"] == archive["sha256"] and item["size_bytes"] == int(archive["bytes"]), url)
        require((item["width"], item["height"]) == (canvas["width"], canvas["height"]), url)
        candidates = ["f" + p for p in re.findall(r"\d+[rv]", item["label"])]
        if item["label"] == "85v and 86r (foldout)":
            candidates.append("fRos")
        yale.append(dict(order=item["order"], oid=oid, label=item["label"],
                         candidate_folios=" ".join(candidates), canvas=canvas["id"], jpeg=url,
                         width=item["width"], height=item["height"], bytes=item["size_bytes"],
                         sha256=item["sha256"], archive=archive["archive"], member=archive["member"],
                         archive_url=drive[archive["archive"]]["url"], tiff_url=item["original_tiff_url"]))
    return yale, list(images.values())


def regions(yale, images):
    """Exact integer boxes from audits. Derivatives are not claimed as archived files."""
    omissions = {r["path"]: r["sha256"] for r in data("artifacts/omitted_binary_assets.json")}
    views = unique(yale, lambda r: r["sha256"])
    sources = {r["sha256"]: r for r in images if r["archive"]}
    inputs = [
        (8, "results/image_audit.json", "bbox_xyxy"),
        (14, "results/image_audit.json", "bbox_xyxy"),
        (16, "results/image_audit.json", "crop_xyxy_after_exif"),
        (31, "evidence/CROPS.json", "native_box_xyxy"),
        (31, "evidence/DIAGNOSTIC_CROPS.json", "box_xyxy"),
    ]
    out = []
    for n, filename, field in inputs:
        source = f"voynich_phase{n}/" + filename
        audit = data(source)
        for i, record in enumerate(audit["items"] if n == 8 else audit, 1):
            h = record["source_sha256"]
            view = views.get(h)
            oid = view["oid"] if view else ""
            name = record.get("locus") or record.get("name") or record["crop"].split("/")[-1]
            page = name.split(",")[0].split(".")[0].split("_")[0]
            x, y, x2, y2 = record[field]
            require(0 <= x < x2 and 0 <= y < y2, name)
            orientation = record.get("original_exif_orientation", 1)
            if view:
                require(orientation == 1 and str(record.get("oid", oid)) == oid, name)
                require(x2 <= view["width"] and y2 <= view["height"], name)
                require(re.sub(r"([rv])\d+$", r"\1", page) in view["candidate_folios"].split(), name)
                url = view["jpeg"]
                region = url.replace("/full/full/", f"/{x},{y},{x2-x},{y2-y}/full/")
            else:
                require(n == 16 and sources[h]["folio"] == page, name)
                url, region = sources[h]["original"], ""
            path = f"voynich_phase{n}/" + (record.get("path") or record.get("crop_file") or record["crop"])
            png_hash = record.get("sha256") or omissions[path]
            require(SHA.fullmatch(png_hash) and omissions.get(path, png_hash) == png_hash, path)
            out.append(dict(phase=n, page=page, label=name, reference=source, row=i, oid=oid,
                            x0=x, y0=y, x1=x2, y1=y2, exif_orientation=orientation,
                            source_sha256=h, original=url, iiif_preview=region,
                            png_path=path, png_sha256=png_hash, pixel_sha256=record.get("pixel_sha256", "")))
    require(len(out) == 50 and sum(bool(r["oid"]) for r in out) == 46, "regions")
    return out


def check_ivtff():
    ref = data("research/2026-11-18-consignes-de-couleur/inventaire/REGISTRE.json")
    evidence = unique(ref["ivtff_f2r"], lambda r: r["file"])
    editions = unique(rows("ivtff"), lambda r: r["name"])
    require(len(editions) == 8 and set(editions) == set(evidence), "IVTFF releases")
    for name, item in editions.items():
        require(all(evidence[name][k] == item[k] for k in ("url", "sha256", "header"))
                and 0 < int(item["bytes"]) < 1000000, name)
        local = "voynich_20261028/data/" + name if name in {"IT2a-n.txt", "ZL3b-n.txt"} else ""
        require(item["local"] == local, name)
        if local:
            require(digest(local) == item["sha256"] and located(local).stat().st_size == int(item["bytes"])
                    and read(local).splitlines()[0] == item["header"], local)


def supplements(boxes):
    check_ivtff()
    external = unique(rows("external"), lambda r: r["sha256"])
    extra = unique(rows("supplements"), lambda r: r["method"])
    files = unique(rows("supplement_zip"), lambda r: r["member"])
    require(len(external) == 15 and set(extra) == {"regions", "matrix", "derivatives", "panels", "edition"}, "external sources and supplements")
    require(len(files) == 168 and int(extra["regions"]["entries"]) == 52
            and int(extra["derivatives"]["entries"]) == 45 and int(extra["panels"]["entries"]) == 62
            and int(extra["edition"]["entries"]) == 9, "supplemental ZIPs")
    required = {r["sha256"] for r in data("artifacts/omitted_binary_assets.json")}
    required.update(r["sha256"] for r in rows("recovery") if r["reference"].startswith("docs/"))
    for key, r in external.items():
        require(key in required and int(r["bytes"]) > 0 and urlsplit(r["url"]).hostname in
                {"voynich.nu", "www.voynich.nu", "manuscriptroadtrip.wordpress.com"}, r["name"])
    for key, r in extra.items():
        require(DRIVE.fullmatch(r["url"]) and SHA.fullmatch(r["sha256"]) and int(r["bytes"]) > 0, key)
    require(extra["matrix"]["sha256"] == data("voynich_phase17/SHA256SUMS.json")[
        "data/f116v_native_roi_22bands.npz"], "phase 17 matrix")
    expected = {r["png_path"]: r["png_sha256"] for r in boxes}
    for p in ("sources/REGIONS.md", "sources/regions.csv"):
        expected[p] = digest(p)
    require(len(expected) == 52, "distinct PNG paths")
    for name, h in expected.items():
        require(files[name]["sha256"] == h and files[name]["archive"] == extra["regions"]["name"], name)
    derivatives = {r["path"]: r["sha256"] for r in data("artifacts/omitted_binary_assets.json")
                   if r["path"].endswith(".bin") or r["path"].startswith("voynich_phase17/figures/")
                   or r["path"].endswith(("/lag_profile.png", "/reliability.png", "/space_crossing.png",
                                          "/boundary_information.png"))}
    for path in ("sources/DERIVATIVES.md", "voynich_phase10/data/LICENSE_GRESHKO"):
        derivatives[path] = digest(path)
    panels = {"sources/PANELS.md": digest("sources/PANELS.md")}
    attached = {"NOTICE.md", "SOURCES.json", "ANCHORS.json", "evidence/GEOMETRY.json", "evidence/CROP_GEOMETRY.json"}
    with located("reproduction/files.csv").open(encoding="utf-8", newline="") as f:
        for entry in csv.DictReader(f):
            if int(entry["phase"]) in (40, 41, 42, 44, 45, 46) and (entry["storage"] == "image" or entry["path"] in attached):
                p = f"voynich_phase{entry['phase']}/{entry['path']}"
                panels[p] = entry["sha256"]
                require(files[p]["bytes"] == entry["bytes"], p)
    require(len(panels) == 62 and sum(n.endswith(".png") for n in panels) == 46, "panel inventory")
    for path, h in panels.items():
        require(files[path]["sha256"] == h and files[path]["archive"] == extra["panels"]["name"], path)
    if __package__:
        from .rebuild_edition import BASE as ed_root, notes as ed_notes
    else:
        from rebuild_edition import BASE as ed_root, notes as ed_notes
    notes = ed_notes()
    edition = {path: hashlib.sha256(value).hexdigest() for path, value in notes.items()}
    work = data(ed_root + "IMAGE_PROVENANCE.json")
    for r in work:
        path = ed_root + r["image"]
        edition[path] = r["sha256"]
        require(int(files[path]["bytes"]) == r["bytes"], path)
    require(len(edition) == 9 and len(work) == 3, "edition files")
    for path, h in edition.items():
        require(files[path]["sha256"] == h and files[path]["archive"] == extra["edition"]["name"], path)
    require(len(derivatives) == 45 and set(files) == set(derivatives) | set(expected) | set(panels)
            | set(edition), "derivative paths")
    for name, h in derivatives.items():
        require(files[name]["sha256"] == h and files[name]["archive"] == extra["derivatives"]["name"], name)


def generate():
    entries = reports()
    paths = research_paths()
    docs = documents(entries, paths)
    citations = links(entries, paths)
    urls = list(structured_links(entries, paths))
    commands = list(programs(entries, paths))
    views, images = holdings()
    boxes = regions(views, images)
    supplements(boxes)
    count = verify_restoration()
    for item in rows("commits_23_36"):
        h = item["commit"]
        require(re.fullmatch("[0-9a-f]{40}", h) and h in read(item["source"]), h)
    print(f"{len(entries)} entries, {len(docs)} supporting documents, {len(citations)} citations, "
          f"{len(urls)} structured references, {len(commands)} Python calls, {len(views)} views, "
          f"{len(images)} Lazarus records, {len(boxes)} boxes, {count} archived file hashes")
    return {"research.json": json.dumps(entries, ensure_ascii=False, indent=2) + "\n",
            "documents.csv": table(docs), "links.csv": table(citations), "references.csv": table(urls),
            "commands.csv": table(commands),
            "yale.csv": table(views), "regions.csv": table(boxes)}


def main(action):
    results = generate()
    for name, expected in results.items():
        target = BASE / name
        if action == "build":
            target.write_bytes(expected.encode("utf-8"))
        else:
            require(target.read_bytes() == expected.encode("utf-8"), f"stale {name}, run build")
    print(f"OK · {action}")


if __name__ == "__main__":
    if sys.argv[1:] not in (["check"], ["build"], []):
        sys.exit("Usage: python3 tools/catalogue.py [check|build]")
    try:
        main(sys.argv[1] if sys.argv[1:] else "check")
    except (KeyError, OSError, ValueError, IndexError, subprocess.CalledProcessError) as err:
        sys.exit(f"Catalogue error: {err}")

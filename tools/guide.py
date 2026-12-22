#!/usr/bin/env python3
"""Read-only lookup for agents and people. Coordinates are source records, never glosses."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
from functools import lru_cache
from urllib.parse import quote

if __package__:
    from .catalogue import ROOT, data, rows
else:
    from catalogue import ROOT, data, rows

TRANSCRIPTS = {"ZL": "voynich_20261028/data/ZL3b-n.txt",
               "IT": "voynich_20261028/data/IT2a-n.txt"}
PAGE = r"f(?:[1-9]\d*[rv]\d?|Ros)"
REQUEST = re.compile(r"(" + PAGE + r")(?:\.(\d+|margin))?", re.I)
IVTFF = re.compile(r"^<(" + PAGE + r")(?:\.(\d+),[^>]*)?>")


def normalize(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text.casefold())
                   if not unicodedata.combining(c))


def entry_links(record):
    origin = "https://github.com/alxbouchard/voynich-research/"
    revision = record.get("report_revision", "main")
    if revision != "main" and not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("Invalid report revision")
    return dict(record, report_url=origin + "blob/" + revision + "/" + quote(record["report"]),
                folder_url=origin + "tree/" + revision + "/" + quote(record["folder"]))


def by_id(key):
    entries = data("sources/research.json")
    record = next((e for e in entries if e["id"].casefold() == key.casefold()), None)
    if record is None:
        raise ValueError(f"No entry {key}")
    result = entry_links(record)
    result["unresolved_programs"] = sorted({r["program"] for r in rows("commands")
                                            if record["id"] in r["ids"].split() and r["lookup"] == "unresolved"})
    result["documents"] = [r["path"] for r in rows("documents") if record["id"] in r["ids"].split()]
    result["supplements"] = [e["report"] for e in entries if e["id"].startswith(record["id"] + "-")]
    return result


ORDER_QUERIES = {"page order", "out of order", "reliure", "ordre des pages", "ordre des feuillets",
                 "quire 13", "cahier 13", "bifolia", "binding order", "bifeuillets", "singulion"}


def search(term):
    query = normalize(term.strip())
    if not query:
        raise ValueError("Empty query")
    related = {"S90", "S149", "S150", "S151"} if query in ORDER_QUERIES else set()
    return [e for e in data("sources/research.json")
            if e["id"] in related or query in normalize(" ".join(e.get(k, "") for k in
                                           ("id", "title", "question", "observation", "limit", "report")))]


def sources(term):
    """Search entry IDs exactly. Other queries select matching paths or URLs."""
    query = normalize(term.strip())
    if not query:
        raise ValueError("Empty query")
    record = next((e for e in data("sources/research.json") if normalize(e["id"]) == query), None)
    if not record and re.fullmatch(r"[sp]\d+(?:-[\w-]+)?", query):
        raise ValueError(f"No entry {term}")

    def include(r, fields):
        if record:
            return record["id"] in r["ids"].split()
        return any(query in normalize(r[key]) for key in fields)

    def related(r):
        if record:
            prefix = record["folder"] + "/"
            return r["path"].startswith(prefix) or r["reference"].startswith(prefix)
        return any(query in normalize(r[k]) for k in ("reference", "path", "location", "sha256",
                                                       "external_url", "supplement_url", "zip_declared"))

    return {"selector": term, "entry": entry_links(record) if record else None,
            "commands": [r for r in rows("commands") if include(r, ("program", "cited_in", "resolved_path"))],
            "recovery": [r for r in rows("recovery") if related(r)],
            "documents": [r for r in rows("documents") if include(r, ("path",))],
            "citations": [r for r in rows("links") if include(r, ("domain", "url", "cited_in"))],
            "references": [r for r in rows("references") if include(r, ("domain", "url", "cited_in"))]}


def base(page):
    return re.sub(r"([rv])\d+$", r"\1", page)


@lru_cache(maxsize=8)
def parse_lines(raw_bytes):
    output = []
    for n, raw in enumerate(raw_bytes.decode("utf-8-sig").splitlines(), 1):
        match = IVTFF.match(raw)
        if match:
            output.append((match[1], match[2], {"line": n, "raw": raw}))
    return output


def region_records(page, label, numbered):
    """Attach the audit notes, especially failed localizations in phase 31."""
    evidence = {}
    for r in rows("regions"):
        if r["page"] != page and (numbered or base(r["page"]) != page):
            continue
        name = r["label"]
        diagnostic = r["reference"].endswith("DIAGNOSTIC_CROPS.json")
        locus = name.removesuffix("_inner").replace("_", ".") if diagnostic else name.split(",")[0]
        if numbered and locus != label:
            continue
        if r["reference"] not in evidence:
            content = data(r["reference"])
            evidence[r["reference"]] = content["items"] if r["phase"] == "8" else content
        original = evidence[r["reference"]][int(r["row"])-1]
        r["audit"] = {k: original[k] for k in ("status", "localization_readback", "observation_fr",
                                               "note", "variants", "selection") if k in original}
        if diagnostic:
            if name in {"f70v1_16", "f71r_13", "f71r_17"}:
                r["use"] = "wrong_region_do_not_read"
                r["iiif_preview"] = ""
            else:
                r["use"] = "exploratory_after_comparison"
        else:
            r["use"] = "see_original_audit"
        yield r


def editions(directory):
    records = rows("ivtff")
    indexed = {r["local"]: r for r in records if r["local"]}
    order = [(edition, indexed[path], ROOT / path) for edition, path in TRANSCRIPTS.items()]
    if directory is not None:
        for row in records:
            if not row["local"]:
                name = row["name"]
                if not re.fullmatch(r"[A-Za-z0-9-]+\.txt", name):
                    raise ValueError("Invalid IVTFF filename")
                order.append((Path(name).stem, row, Path(directory) / name))
    for key, row, path in order:
        with path.open("rb") as f:
            content = f.read(int(row["bytes"]) + 1)
        if len(content) != int(row["bytes"]) or hashlib.sha256(content).hexdigest() != row["sha256"]:
            raise ValueError(f"Wrong IVTFF edition or file content {row['name']}")
        if content.splitlines()[0].decode("utf-8-sig") != row["header"]:
            raise ValueError(f"Wrong alphabet header {row['name']}")
        yield key, row, parse_lines(content)


def folio(query, directory=None):
    """Keep foldouts ambiguous unless an audit explicitly identifies a panel.

    A numeric locus is never broadened to several panels. A bare folio can
    include all of its numbered panels. Missing readings remain empty.
    """
    match = REQUEST.fullmatch(query)
    if not match:
        raise ValueError("Expected a folio or locus, for example f70v2, fRos or f82v.44")
    page = "fRos" if match[1].lower() == "fros" else match[1].lower()
    number = match[2].lower() if match[2] else None
    label = page + "." + number if number else page

    def matches(candidate):
        return candidate == page or (not number and base(candidate) == page)

    texts = {}
    for edition, info, records in editions(directory):
        headers, readings = [], []
        for candidate, line, value in records:
            if matches(candidate):
                if line is None:
                    headers.append(value)
                elif not number or number == line:
                    readings.append(value)
        texts[edition] = dict(path=info["local"] or info["name"], headers=headers, readings=readings,
                              alphabet=info["header"], url=info["url"], sha256=info["sha256"])

    boxes = list(region_records(page, label, bool(number)))
    if number and not boxes and not any(t["readings"] for t in texts.values()):
        raise ValueError(f"No exact locus {label}. For foldouts, include the panel number.")
    linked = {r["oid"] for r in rows("regions") if matches(r["page"]) and r["oid"]}
    views = []
    for view in rows("yale"):
        if base(page) in view["candidate_folios"].split():
            view["association"] = "page_in_audit" if view["oid"] in linked else "label_candidate"
            views.append(view)
    other = [r for r in rows("lazarus") if matches(r["folio"])]
    if not (views or other or boxes or any(t["headers"] for t in texts.values())):
        raise ValueError(f"Unknown folio {label}")
    if base(page) != page and not (linked or other or any(t["headers"] for t in texts.values())):
        raise ValueError(f"Unknown panel {page}")
    return dict(query=label, yale=views, transcriptions=texts, regions=boxes, lazarus=other)


def opening(term):
    """Look up an existing S150 row. No assembly search or automatic visual inference."""
    m = re.fullmatch(r"f?(\d+)v[-–]f?(\d+)r", term.strip().lower())
    if not m:
        raise ValueError("Use f78v-f81r, verso followed by recto, in quire 13 (75–84)")
    left, right = f"f{m[1]}v", f"f{m[2]}r"
    entry = by_id("S150")
    folder = entry["folder"]

    def records(path):
        with (ROOT / folder / path).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    table = "resultats/contacts.csv"
    pair = next(((n, r) for n, r in enumerate(records(table), 2)
                 if (r["verso"], r["recto"]) == (left, right)), None)
    if not pair:
        raise ValueError("Only the archived 10 × 10 combinations from f75 to f84 are covered")
    line, contact = pair
    notes = {r["page"]: r for r in records("notes.csv")}
    margins = {r["page"]: r for r in records("resultats/margins.csv")}
    details = records("resultats/details.csv")
    images = {r["oid"]: r for r in rows("yale")}
    pages = []
    for p in (left, right):
        margin = margins[p]
        src = images[margin["oid"]]
        parts = [r for r in details if r["page"] == p]
        for r in [margin, *parts]:
            if r["source"] != src["jpeg"] or r["sha256"] != src["sha256"]:
                raise ValueError("S150 full-image record differs for " + p)
        pages.append(dict(page=p, annotation=notes[p], margin=margin, details=parts, original=src))
    return {"opening": contact["edge"], "report": entry["report"], "report_url": entry["report_url"],
            "source": folder + "/" + table, "line": line, "row": contact, "pages": pages,
            "orders_per_model": len(records("resultats/orders.csv")),
            "limit": "S150 counts possible openings for five fixed-orientation bifolia. "
                     "Counts are not probabilities. The ten same-leaf pairs cannot face each other. "
                     "The drawings alone do not establish a reading sequence or when leaves touched."}


def show(result):
    if isinstance(result, list):
        for e in result:
            print(e["id"], e.get("title", e.get("question", "")), "·", e["report"])
        if not result:
            print("No match in the indexed summaries.")
    elif "opening" in result:
        r, total = result["row"], result["orders_per_model"]
        print("S150", result["opening"], "·", r["relation"], "· now", r["now"],
              "· Table 14", r["table14"], "· Table 15", r["table15"])
        print(f'Sequential {r["n_sequence"]}/{total} · nested {r["n_nested"]}/{total}')
        for p in result["pages"]:
            print(p["page"], p["annotation"]["observation"])
            print(p["margin"]["detail"])
        print(result["source"] + "#L" + str(result["line"]), result["report_url"])
        print(result["limit"])
    elif "selector" in result:
        docs, citations = result["documents"], result["citations"]
        if result["entry"]:
            print(result["entry"]["id"], "·", result["entry"]["report"])
        refs = result["references"]
        print(len(docs), "documents ·", len(citations), "Markdown citations ·", len(refs), "structured links")
        print(len(result["commands"]), "literal script calls ·", len(result["recovery"]), "recovery records")
        for r in result["commands"]:
            if r["lookup"] != "in_tree":
                print(r["lookup"], r["program"], f'{r["cited_in"]}#L{r["line"]}')
        for r in result["recovery"][:5]:
            source = r["location"] or r["supplement_url"] or r["zip_declared"] or r["external_url"]
            print(r["status"], r["path"], source or "no indexed export")
        for d in docs[:12]:
            print(d["path"])
        for c in citations[:12]:
            print(f'{c["cited_in"]}#L{c["line"]}', c["url"])
        for c in refs[:6]:
            print(f'{c["cited_in"]} ({c["first"]})', c["url"])
        print("Use --json for all matches. Check current access separately.")
    elif "query" in result:
        print(result["query"], "· Canvas labels may cover several panels.")
        for v in result["yale"]:
            print("Yale", v["oid"], v["label"], v["association"], v["jpeg"])
            print(" ", v["archive"], "→", v["member"], v["archive_url"])
        for key, text in result["transcriptions"].items():
            print(key, text["path"], text["alphabet"], "·", len(text["readings"]), "IVTFF records")
            for row in text["headers"] + text["readings"][:4]:
                print(f'  L{row["line"]}  {row["raw"]}')
        for box in result["regions"]:
            print(" ", box["label"], box["reference"], f'#{box["row"]}', box["use"])
            if box["use"] != "wrong_region_do_not_read":
                print(" ", box["iiif_preview"] or box["original"])
            for k in ("localization_readback", "note", "observation_fr"):
                if k in box["audit"]:
                    print(" ", box["audit"][k])
        print("Lazarus", len(result["lazarus"]), "page records")
        for r in result["lazarus"][:2]:
            print(" ", r["file"], r["original"])
        print("Use --json for all records and checksums. No translation or inferred alignment.")
    else:
        print(result["id"], result.get("title", result.get("question", "")))
        for key in ("observation", "limit", "report", "folder", "group", "numbering"):
            if key in result:
                print(key, "·", result[key])
        print(result["report_url"])
        if result["unresolved_programs"]:
            print("Unresolved Python calls ·", ", ".join(result["unresolved_programs"]))
        for name, link in result.get("links", {}).items():
            print(name, "·", link)
        for name in result["supplements"]:
            print("Supplement ·", name)
        print(len(result["documents"]), "supporting documents · use --json for their paths")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("phase", "study", "entry", "folio", "opening", "search", "sources"))
    parser.add_argument("term", help="number, ID, IVTFF folio/locus, S150 opening (f78v-f81r), or phrase from a summary")
    parser.add_argument("--json", action="store_true", help="emit the complete record")
    parser.add_argument("--editions", type=Path, help="folio only, add six hash-checked IVTFF files from DIR")
    args = parser.parse_args(argv)
    if args.editions is not None and args.command != "folio":
        parser.error("--editions requires folio")
    if args.command == "folio":
        result = folio(args.term, args.editions)
    elif args.command in ("phase", "study"):
        if not args.term.isdecimal():
            parser.error("Expected a positive number")
        result = by_id(("P" if args.command == "phase" else "S") + str(int(args.term)))
    else:
        result = {"sources": sources, "entry": by_id, "search": search, "opening": opening}[args.command](args.term)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        show(result)


if __name__ == "__main__":
    try:
        main()
    except (KeyError, OSError, ValueError) as exc:
        sys.exit(f"Lookup error: {exc}")

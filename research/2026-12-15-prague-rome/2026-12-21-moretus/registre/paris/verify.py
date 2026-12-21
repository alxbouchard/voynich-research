"""Offline checks for the Paris dossier. Python 3.9+, standard library, no requests."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import unicodedata
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
HOST = "https://bibnum.obspm.fr"
PREVIOUS = {"paris_manifest.json", *("par%d.jpg" % i for i in range(1, 5))}
COUNTS = [212, 157, 139, 141, 162, 176, 153, 112, 111, 99, 222, 156, 124, 186, 156, 203]
EXTRA = ("C1/6-144", "C1/8-16")
PATTERN = re.compile(r"\b(moret(us|o)?|go+t+ignies|kircher|prague|dobrzensky|marci|bares|"
                     r"baresch|prag[ae]|vratislavia)\b")
READ = {
    "parhelies": "4-124 4-125 5-20 5-74 5-76 5-79 5-119 6-144",
    "reponse": "6-143 6-145",
    "cometes": "7-87 7-88 7-139 7-140 7-141 8-14 8-15 8-16",
    "marci": "15-154 15-155 16-161",
}
ROUTE = {s: k for k, group in READ.items() for s in group.split()}
AUX = {"legatus11.pdf", "descriptio12.pdf", "desg12.pdf", "hletter12.pdf", "vkol12.html"}

AUX.update("""
ing17.json ing17-1.jpg sola17.json sola17-5.jpg sola17-7.jpg
ah862-114.html ah862-115.html ah863-203.html ah863-278.html
ah863-282.html ah863-295.html ah863-353.html ah863-411.html
ah864-258.html ah865-105.html ah865-37.html ah865-97.html
apug3289.pdf apugconf15.html aucten13.html aukdesc13.html
carr16.html catrm16.xml ccfr13.html dericci1-scan.xml
dericci1.pdf dericci2-scan.xml dericci2.pdf dfgm13.xml
folia13.pdf imar13.html iris14.html kane51-22r.jpg
kane51-22v.jpg kane51.html kane51.json kr1969-95-meta13.json
kr1969-numbers13.json kr1969-numbersB13.json kr1969-volume13.json krcat13.json
krvolumeA13.json krvolumeB13.json light-early.html margine15.jpg
mat1688-1.jpg mat1688-10.jpg mat1688-11.jpg mat1688-12.jpg
mat1688-13.jpg mat1688-14.jpg mat1688-15.jpg mat1688-16.jpg
mat1688-17.jpg mat1688-18.jpg mat1688-19.jpg mat1688-2.jpg
mat1688-20.jpg mat1688-21.jpg mat1688-22.jpg mat1688-23.jpg
mat1688-24.jpg mat1688-25.jpg mat1688-26.jpg mat1688-27.jpg
mat1688-28.jpg mat1688-29.jpg mat1688-3.jpg mat1688-30.jpg
mat1688-31.jpg mat1688-32.jpg mat1688-33.jpg mat1688-34.jpg
mat1688-35.jpg mat1688-36.jpg mat1688-37.jpg mat1688-38.jpg
mat1688-39.jpg mat1688-4.jpg mat1688-40.jpg mat1688-41.jpg
mat1688-42.jpg mat1688-43.jpg mat1688-44.jpg mat1688-45.jpg
mat1688-46.jpg mat1688-47.jpg mat1688-48.jpg mat1688-49.jpg
mat1688-5.jpg mat1688-50.jpg mat1688-51.jpg mat1688-52.jpg
mat1688-53.jpg mat1688-54.jpg mat1688-55.jpg mat1688-56.jpg
mat1688-57.jpg mat1688-58.jpg mat1688-6.jpg mat1688-7.jpg
mat1688-8.jpg mat1688-9.jpg mat1688-title.jpg mur15.pdf
regau13.json rm16.json rocbi13.html rok5513.html
ry862-116.jpg ry863-278.jpg ry863-282.jpg ry863-311.jpg
ry863-358.jpg ry863-521.jpg ry863-522.jpg ry864-286.jpg
ry865-97.jpg ryba13.html sj14.html stars13.pdf
strdesc13.html svob13.pdf tor14.html ubfaf13.html
uk1977.pdf ukrect13.html vam14.html vat11562-2.jpg
vat11562-3.jpg vat11562-5.jpg vat11562-7.jpg vat11562.json
vat11590-2.jpg vat11590-3.jpg vat11590-7.jpg vat11590.json
vat11591-3.jpg vat11591-5.jpg vat11591.json vat11593-3.jpg
vat11593-5.jpg vat11593.json wilau13.html
""".split())


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def table(f):
    with f.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def setting(v):
    return 30 if v == 1 else v + 35


def cote(x):
    return x["dcterms:source"][0]["@value"].split(", ")[-1]


def keep(x):
    s = " ".join([x["o:title"]] + [
        v.get("@value", "") for tag in ("dcterms:creator", "dcterms:contributor")
        for v in x.get(tag, [])
    ])
    folded = "".join(c for c in unicodedata.normalize("NFKD", s.lower())
                     if not unicodedata.combining(c))
    if PATTERN.search(folded):
        return "nom"
    return "contexte" if cote(x) in EXTRA else ""


def descriptor(label, num):
    if label == "7-139":
        return "par%d.jpg" % num if num else "paris_manifest.json"
    if num:
        return "c%s-%d.jpg" % (label, num)
    return "obs%sman.json" % label.removeprefix("7-")


def ids(item):
    matches = [v["@value"] for v in item["dcterms:identifier"]
               if v.get("@value", "").startswith("ark:/11287/")]
    check(len(matches) == 1, "identifier")
    return HOST + "/" + matches[0]


def index(items):
    check(len(items) == len(set(x["o:id"] for x in items)) == 2509, "volume counts")
    check({k: v for k, v in Counter(map(cote, items)).items() if v > 1} ==
          {"C1/4-3": 2}, "shelfmark collision")
    result = []
    for x in items:
        if not keep(x):
            continue
        n = cote(x)[3:]
        result.append(dict(cote=cote(x), item=str(x["o:id"]),
                           date_catalogue=x["dcterms:date"][0]["@value"],
                           notice=x["o:title"], ark=ids(x), vues=str(len(x["o:media"])),
                           manifeste=descriptor(n, 0), selection=keep(x),
                           usage=ROUTE.get(n, "reperage")))
    return sorted(result, key=lambda row: tuple(map(int, row["cote"][3:].split("-"))))


def validate(records, registry):
    check(len(records) == len({r["ark"] for r in records}) ==
          len({r["cote"] for r in records}) == len({r["item"] for r in records}) == 48,
          "selected set")
    check(sum(int(r["vues"]) for r in records) == 117, "selected media count")
    check({r["cote"] for r in records if r["selection"] == "contexte"} == set(EXTRA),
          "manual additions")
    check({r["cote"][3:] for r in records if r["usage"] != "reperage"} ==
          set(ROUTE), "evidence set")
    check(len(registry) == len({r["file"] for r in registry}) == 331, "registry")
    urls = {r["file"]: r["url"] for r in registry}
    expected = AUX | {"obslist12.json"} | {"obsv%d12.json" % i for i in range(1, 17)}
    for v in range(1, 17):
        check(urls["obsv%d12.json" % v] ==
              HOST + "/api/items?item_set_id=%d&per_page=250&page=1" % setting(v),
              "query %d" % v)
    for r in registry:
        check(int(r["bytes"]) > 0 and re.fullmatch("[a-f0-9]{64}", r["sha256"])
              and r["access_utc"] == "2026-12-21" and r["url"].startswith("https://"),
              r["file"])
    for r in records:
        check(re.fullmatch(r"C1/[1-9][0-9]?-[1-9][0-9]*", r["cote"]), "identifier")
        n = r["cote"][3:]
        check(re.fullmatch(HOST + r"/ark:/11287/[A-Za-z0-9]+", r["ark"]), "ark")
        check(r["manifeste"] == descriptor(n, 0)
              and urls[r["manifeste"]] == HOST + "/iiif/2/" + r["item"] + "/manifest",
              "manifest " + n)
        check(2 <= int(r["vues"]) <= 6 and r["usage"] == ROUTE.get(n, "reperage"),
              "coverage " + n)
        for i in range(int(r["vues"]) + 1):
            f = descriptor(n, i)
            expected.add(f)
            if i:
                check(re.fullmatch(HOST + r"/iiif/2/[a-f0-9]{40}/full/full/0/default.jpg",
                                   urls[f]), "iiif " + f)
    check(set(urls) == expected, "missing or unexpected names")
    return urls


def sha(f):
    h = hashlib.sha256()
    with f.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def replay(records, registry, directory, previous):
    urls = validate(records, registry)

    def path(f):
        return (previous if f in PREVIOUS else directory) / f

    for r in registry:
        p = path(r["file"])
        check(p.stat().st_size == int(r["bytes"]) and sha(p) == r["sha256"], p.name)

    def read(f):
        return json.loads(path(f).read_text(encoding="utf-8"))

    strahov(read, urls)
    inventory(path, urls)
    extra_images(read, urls)
    collections = {x["o:id"]: x["o:title"] for x in read("obslist12.json")}
    all_items = []
    for v, count in enumerate(COUNTS, 1):
        catalog = read("obsv%d12.json" % v)
        check(collections[setting(v)].startswith("C1/%d " % v), "collection")
        check(len(catalog) == count and all(
            any(g["o:id"] == setting(v) for g in x["o:item_set"]) for x in catalog),
            "item set %d" % v)
        all_items.extend(catalog)
    check(index(all_items) == records, "catalogue replay")
    for r in records:
        n = r["cote"][3:]
        m = read(r["manifeste"])
        check(m["@id"] == urls[r["manifeste"]] and m["related"]["@id"] == r["ark"],
              "IIIF identity " + n)
        views = m["sequences"][0]["canvases"]
        check(len(views) == int(r["vues"]), "manifest length " + n)
        for i, view in enumerate(views, 1):
            image = view["images"][0]["resource"]
            check(image["service"]["@id"] + "/full/full/0/default.jpg" ==
                  urls[descriptor(n, i)], "canvas " + n)


def references():
    # Only the 18 entries compared here. Columns are not independent evidence.
    rows = table(HERE / "renvois.csv")
    pairs = {
        2: (5, 1845), 3: (5, 1845, 1899), 14: (9, 564),
        17: (11, 961), 18: (11, 1894), 20: (11, 1461),
        21: (15, 1848), 23: (23, 1473), 24: (23, 82), 25: (23, 2047),
        26: (25, 1105), 27: (25, 585), 31: (31, 1846),
        32: (39, 49), 34: (45, 516), 36: (51, 1848),
        37: (51, 886, 1896), 38: (51, 2057),
    }
    expected = Counter(("J%02d" % key, spec[0], p)
                       for key, spec in pairs.items() for p in spec[1:])
    check(Counter((r["id_moderne"], int(r["vue_apug"]), int(r["page"]))
                  for r in rows) == expected, "Census choices")
    for row in rows:
        check(None not in row and all(row.values()), "empty or extra cells")
        p = int(row["page"])
        v = (1, p + 22) if p <= 1096 else (2, p - 1086)
        check((int(row["tome"]), int(row["vue_census"])) == v, "Census offset")
    return rows


def xml(f):
    # Only pinned UTF-8 metadata, no DTD, no XInclude, no remote access.
    payload = f.read_text(encoding="utf-8")
    check("<!DOCTYPE" not in payload.upper() and "<!ENTITY" not in payload.upper(),
          "unexpected XML declaration")
    return ET.fromstring(payload)


def inventory(path, urls):
    # Restrict to explicitly selected images, do not follow archive URLs.
    m, xl = "{http://www.loc.gov/METS/}", "{http://www.w3.org/1999/xlink}"
    mets = xml(path("dfgm13.xml"))
    base = "http://digipool.bib-bvb.de/extern/view/"
    files = {x.get("ID"): x.find(m+"FLocat").get(xl+"href")
             for group in mets.iter(m+"fileGrp") if group.get("USE") == "DEFAULT"
             for x in group.findall(m+"file")}
    pages = {x.get("ORDER"): x for x in mets.iter(m+"div") if x.get("TYPE") == "page"}
    links = {(x.get(xl+"from"), x.get(xl+"to")) for x in mets.iter(m+"smLink")}
    for n in range(59):
        p = pages[str(n+6 if n else 5)]
        key = "mat1688-%s.jpg" % (n or "title")
        check(p.get("ORDERLABEL") == ("Seite %d" % n if n else "[Titelblatt]"), key)
        key_id, = [a.get("FILEID") for a in p.findall(m+"fptr") if a.get("FILEID") in files]
        target = files[key_id]
        check(target.startswith(base) and urls[key] == "https:"+target[5:], key)
        if n == 30:
            check(p.get("CONTENTIDS") == "urn:nbn:de:bvb:29-bv017800463-0036-4",
                  "page 30 URN")
        if n in (30, 33, 41, 47, 50):
            section, title = ("DTL284", "In Quarto") if n in (30, 33) else ("DTL285", "In Octavo")
            check((section, p.get("ID")) in links and
                  any(t.get("ID") == section and t.get("LABEL") == title
                      for t in mets.iter(m+"div")), "METS section")
    rows = references()
    for vol, count in ((1, 1120), (2, 1257)):
        scan = xml(path("dericci%d-scan.xml" % vol))
        leaves = scan.findall("pageData/page")
        check(scan.findtext("bookData/bookId") == "dericci%d" % vol and
              len(leaves) == count and
              all(f.findtext("addToAccessFormats") == "true" for f in leaves),
              "Census scan list")
        for row in rows:
            if int(row["tome"]) == vol:
                label = leaves[int(row["vue_census"]) - 1].findtext("pageNumber")
                if vol == 2 and int(row["page"]) >= 1461:
                    check(label == row["page"], "Census II label")
                else:
                    check(label is None, "no label expected here")


def strahov(read, urls):
    k = "https://kramerius5.nkp.cz/search/api/v5.0/item/"
    cover = read("kr1969-95-meta13.json")
    root, a, part, leaf = [x["pid"] for x in cover["context"][0]]
    check(cover["pid"] == leaf and read("kr1969-volume13.json")["pid"] == a and
          urls["kr1969-volume13.json"] == k+a and urls["kr1969-95-meta13.json"] == k+leaf,
          "volume A context")
    check(urls["krcat13.json"] == k+root+"/children", "Kramerius root")
    volumes = [x["pid"] for x in read("krcat13.json")
               if x["details"].get("year") == "1969" and x["details"]["volumeNumber"] == "4"]
    check(len(volumes) == len(set(volumes)) == 2 and a in volumes, "two records")
    seen = set()
    for v in volumes:
        code = "A" if v == a else "B"
        vol = "krvolume%s13.json" % code
        issue, = read(vol)
        check(urls[vol] == k+v+"/children" and issue["details"]["partNumber"] == "1" and
              issue["root_pid"] == root, "issue")
        f = "kr1969-numbers%s13.json" % ("" if v == a else "B")
        items = read(f)
        check(urls[f] == k+issue["pid"]+"/children" and
              len(items) == (312 if v == a else 313), "issue children")
        pages = items[96:112]
        check([s["title"] for s in pages] == list(map(str, range(95, 111))) and
              all(p["model"] == "page" and p["root_pid"] == root and
                  p["policy"] == "private" for p in pages), "Ryba pp. 95–110 metadata")
        if v == a:
            check(part == issue["pid"] and pages[0]["pid"] == leaf, "first page")
        for t in items:
            check(t["pid"] not in seen, "duplicate child identifier")
            seen.add(t["pid"])


def extra_images(read, urls):
    for stem in ("vat11562", "vat11590", "vat11591", "vat11593", "kane51",
                 "ing17", "sola17"):
        manifest = read(stem+".json")
        check(manifest["@id"] == urls[stem+".json"], stem)
        for name, uri in urls.items():
            if not name.startswith(stem+"-"):
                continue
            views = manifest["sequences"][0]["canvases"]
            key = name[len(stem)+1:-4]
            if stem == "kane51":
                view, = [c for c in views if c["label"] == "f. %s." % key]
                width = 1100
            else:
                view = views[int(key)-1]
                width = 720 if stem in ("ing17", "sola17") else 800
            svc = view["images"][0]["resource"]["service"]["@id"]
            check(svc + "/full/%d,/0/default.jpg" % width == uri, name)


def main():
    references()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--snapshots", type=Path, help="326 local files listed in sources.csv")
    p.add_argument("--previous", type=Path, help="directory for C1/7-139 if separate")
    args = p.parse_args()
    if args.previous and not args.snapshots:
        p.error("--previous requires --snapshots")
    records = table(HERE / "selection.csv")
    registry = table(HERE / "sources.csv")
    before = table(HERE.parent.parent / "sources.csv")
    registry += [r for r in before if r["file"] in PREVIOUS]
    validate(records, registry)
    print("48 records, 117 views, 326 current and 5 earlier file references")
    if args.snapshots:
        replay(records, registry, args.snapshots, args.previous or args.snapshots)
        print("331 checksums, 2509 catalogue records and IIIF paths verified")
        print("59 Mattern images, 2 Kramerius sets and Census offsets checked")
    else:
        print("Tables only. No local images, remote files or readings verified.")


if __name__ == "__main__":
    main()

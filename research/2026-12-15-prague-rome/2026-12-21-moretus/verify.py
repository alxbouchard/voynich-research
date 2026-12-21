"""Offline consistency checks for the Prague correspondence and provenance audit (Python 3.9+)."""
import argparse
import csv
import datetime as dt
import hashlib
import html
import json
from collections import Counter
from pathlib import Path
import re
import unicodedata
from urllib.parse import parse_qs, urlsplit
from uuid import UUID
from xml.etree import ElementTree as ET

import transfer_checks

HERE = Path(__file__).resolve().parent
NK = "https://historicka-korespondence.cz/projekty/korespondencni-site-pobelohorskych-ucencu-zemi-koruny-ceske/soupis-korespondence/?letter="
WORK = "https://emlo.bodleian.ox.ac.uk/profile/work/"
Q = {"moretall.json": 15, "moretall2.json": 13, "moretout.json": 15,
     "moretout2.json": 8, "gtt_all.json": 4, "gtt_ret.json": 1}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check_ids(rows, field, prefix):
    values = [r[field] for r in rows]
    check(len(set(values)) == len(values), "duplicate record")
    for url in values:
        check(url == prefix + str(UUID(url.removeprefix(prefix))), "bad record URL")


def letter_dates():
    # Conditional intersection ONLY. No assumption about arrival in Rome.
    earlier = dt.date(1666, 1, 4)
    later = dt.date(1667, 1, 5)
    first = dt.date(later.year - 1, 1, 1)
    last = min(earlier, dt.date(later.year - 1, 12, 31))
    gap = (dt.date(1668, 12, 22) - dt.date(1667, 11, 6)).days
    check((last - first).days == 3 and gap == 412, "dates")
    print(f"Conditional calendar intersection {first} to {last} inclusive")
    print(f"Moretus death to Kinner comparison letter {gap} days")


def neal(raw):
    # This matches the named snapshot's editorial headings, not manuscript leaves.
    chunks = re.split(r"<h3>PUG ", raw.decode("utf-8"))[1:]
    hits = {}
    check(len(chunks) == 28, "changed editorial sections")
    for index, chunk in enumerate(chunks, 1):
        words = html.unescape(re.sub(r"<[^>]*>", " ", chunk))
        words = re.sub(r"(?<=\w)-[ \t]*\r?\n\s*(?=\w)", "", words)
        words = " ".join(words.split())
        count = len(re.findall(r"\banno superiore\b", words, re.I))
        if count:
            hits[index] = count
        if index in (25, 26, 27):
            header, dated = {
                25: ("562 138", "4 Januarij 1666"),
                26: ("562 151", "5 Januarij 1667"),
                27: ("564 138", "22 Decembr. 1668")
            }[index]
            check(words.startswith(header) and dated in words, f"section {index}")
    check(hits == {26: 1, 27: 2}, "changed phrase locations")
    print(f"Neal, 28 headings, 'anno superiore' by section {hits}")


def vienna(data, files):
    series = {
        "1324C09A": ("AC13947546", 119, "vk.xml"),
        "100320F2": ("AC13947546", 119, "vk.xml"),
        "1322B600": ("AC13947539", 526, "vb.xml"),
        "117C3708": ("AC13947539", 526, "vb.xml"),
    }
    expected = {"kh32.jpg": ("1324C09A", 32), "kh33.jpg": ("1324C09A", 33),
                "kdateline.jpg": ("1324C09A", 33), "k33.jpg": ("100320F2", 33),
                "bh162.jpg": ("1322B600", 162), "bx163.jpg": ("1322B600", 163),
                "b163.jpg": ("117C3708", 163), "b164.jpg": ("117C3708", 164),
                "b165.jpg": ("117C3708", 165), "b189.jpg": ("117C3708", 189)}
    for ident, (ac, count, record) in series.items():
        sru = ET.fromstring(data(record))
        check([f.text for f in sru.iter() if f.get("tag") == "009"] == [ac], "AC number")
        check("https://data.onb.ac.at/rep/" + ident in {
            t.text for f in sru.iter() if f.get("tag") == "856"
            for t in f if t.get("code") == "u"}, "catalogue link")
        mf = json.loads(data(ident + ".json"))
        check(len(mf["items"]) == count and any(
            ac in m["value"].get("none", []) for m in mf["metadata"]), "IIIF object")
        for name, (obj, canvas) in expected.items():
            if obj == ident:
                c = mf["items"][canvas - 1]
                service = c["items"][0]["items"][0]["body"]["service"][0]["id"]
                check(c["label"]["none"] == [str(canvas)] and
                      files[name]["url"].startswith(service.rstrip("/") + "/"),
                      "wrong Austrian canvas " + name)
    print("Vienna 2 catalogue records, 4 manifests, 10 views including detail checked")


def munich(data, files):
    for n, view, year, index in [("bsb.json", "bsb1.jpg", "1667", 0),
                                 ("beyerbsb.json", "bv8.jpg", "1549", 7)]:
        mf = json.loads(data(n))
        check(any(e["value"] == year for e in mf["metadata"]), "BSB imprint year")
        c = mf["sequences"][0]["canvases"][index]
        service = c["images"][0]["resource"]["service"]["@id"]
        check(files[view]["url"].startswith(service.rstrip("/") + "/"), "BSB canvas")
        if view == "bv8.jpg":
            check("VD16 B 2492" in str(mf["metadata"]), "VD16 key")
    print("Munich title-page references, publication years and VD16 key checked")


def copies(rows, files):
    works = Counter((row["old_entry"], row["old_year"], row["work"]) for row in rows)
    check(works == Counter({("M.III.44", "1654", "Labyrinthus"): 3,
                            ("M.III.48", "1648", "De proportione motus figurarum"): 2,
                            ("M.III.48", "1648", "Thaumantias"): 3}), "edition groups")
    photos = {"442645": "kp1-54", "444059": "kp1-55", "493575": "kp2-10",
              "442641": "kp1-50", "442643": "kp1-51", "442642": "kp1-56",
              "442646": "kp1-57", "493576": "kp2-14"}
    check({r["card_shelfmark"] for r in rows} == set(photos), "card shelfmarks")
    for r in rows:
        n = r["card_shelfmark"]
        check(r["status"] == "candidate" and r["limit"], "unverified provenance")
        check(r["photo"] == photos[n] + ".jpg" and r["query"] == "zz" + n + ".json",
              "wrong card " + n)
        for k in ("photo", "query"):
            check(files[r[k]]["url"] == r[k + "_url"], "source mismatch " + n)
        check(parse_qs(urlsplit(r["query_url"]).query)["txt"] == [n], "catalogue key")
    print("Wroclaw 8 candidate shelfmarks, no ownership assignment")


def provenance(data, files):
    dictionary = json.loads(data("pindict.json"))["data"]
    matches = [t for t in dictionary if t["id_wartosci"] == 88]
    tag = "Żagań (Sagan), kanonicy regularni św. Augustyna"
    check(len(matches) == 1 and matches[0]["wartosc"] == tag and
          int(matches[0]["liczba_wystapien"]) == 535, "provenance term")
    rows = []
    for i in range(1, 12):
        key = f"sag{i:02d}.json"
        q = parse_qs(urlsplit(files[key]["url"]).query)
        page = json.loads(data(key))
        check(q["filter[id_proweniencji]"] == ["88"] and
              q["filter[pageIndex]"] == [str(i)] and int(page["itemsCount"]) == 542 and
              len(page["data"]) == (50 if i < 11 else 42), "PINAX page " + str(i))
        rows.extend(page["data"])
    for key in ("id_rekordu", "sygnatura", "nr_inwentarza"):
        check(len({r[key] for r in rows if r[key]}) == 542, "PINAX uniqueness " + key)
    check(all(tag in r["id_proweniencji"].split("|") for r in rows), "wrong provenance")
    # The result ordinal depends on whether the record is returned alone or in a list.
    def without_rank(r):
        return {k: v for k, v in r.items() if k != "numer_rekordu"}

    direct = json.loads(data("repsag1617.json"))["data"]
    a = next(r for r in rows if r["id_rekordu"] == 1617)
    check(len(direct) == 1 and without_rank(direct[0]) == without_rank(a)
          and a["sygnatura"] == "IV F 279" and a["nr_inwentarza"] == 1618, "IV F 279")
    fields = ("tytul", "tresc", "uwagi", "id_proweniencji", "id_slowa_kluczowego")

    def normalized(r):
        s = " ".join(r.get(k) or "" for k in fields).casefold().replace("ł", "l")
        return "".join(c for c in unicodedata.normalize("NFKD", s)
                       if not unicodedata.combining(c))

    texts = {r["id_rekordu"]: normalized(r) for r in rows}
    for pattern, expected in [(r"\bsaganschen stiftsbibliothek\b", [1617]),
                              ("catalogus abbatum saganensium", [2737]),
                              ("alchemiczny", [3202]), (r"\bmarci\b", []),
                              (r"\b(?:[ck]ronland\w*|bare[sz]\w*|barsc?h\w*|"
                               r"barszch\w*|kircher\w*|voynich\w*|wojnicz\w*)\b", [])]:
        hits = [k for k, s in texts.items() if re.search(pattern, s)]
        check(hits == expected, "PINAX metadata " + pattern)
    print("PINAX 542 distinct records with tag 88, dictionary count 535, 3 controls, Marci 0")
    transfer_checks.archive_snapshots(data, files, rows)


def zagan_views(data, files):
    cat = json.loads(data("sagancat.json"))
    views = cat["sequences"][0]["canvases"]
    check(len(views) == 293 and {"IV F 279", "1798"} <=
          {x["value"] for x in cat["metadata"]}, "Sagan IIIF record")
    names = {"sg135": 135, "sg159": 159, "sg161": 161, "sgMarci": 161,
             "sgSign": 161, "sgKir": 135, "sgAr2": 159, "sgHos": 121,
             "sgEnd7": 78, "sgVul2": 257}
    for n, i in names.items():
        v = views[i - 1]
        service = v["images"][0]["resource"]["service"]["@id"]
        check(v["label"] == f"Strona {i}" and files[n + ".jpg"]["url"].startswith(
              service.rstrip("/") + "/"), "wrong opening " + n)
    pm = json.loads(data("pm.json"))
    c = pm["sequences"][0]["canvases"][305]
    service = c["images"][0]["resource"]["service"]["@id"]
    check(c["label"] == "280 (0306)" and files["pm306.jpg"]["url"].startswith(
          service.rstrip("/") + "/") and any(m["value"] == "1662" for m in pm["metadata"]),
          "Regensburg 999/Philos.429")
    print("Regensburg p. 280 and 10 views or details from 6 Sagan openings checked")


def digitizations(data):
    def lookup(t):
        return json.loads(data("zz" + t + ".json"))

    cat = lookup("pos")["data"]
    check(len(cat) == 1 and cat[0]["iip_link"] == "RKP_IV_F_279_73288", "digitized catalogue")
    group = lookup("Marci")["data"]
    shelfmarks = {x["sygnatura"] for x in group}
    check(len(group) == 14, "digitized Marci search")
    for n in ["444098", "440603"]:
        found = lookup(n)["data"]
        check(n in shelfmarks and len(found) == 1 and found[0] in group, "OSD control " + n)
    for row in read("copies.csv"):
        n = row["card_shelfmark"]
        result = lookup(n)
        check(n not in shelfmarks and result.get("success") is False and
              result["errors"]["reason"] == "Brak danych spełniających zadane kryteria",
              "unexpected OSD response " + n)
    k = lookup("Kircher")["data"]
    check(len(k) == 6 and any(r["sygnatura"] == "402146" and
          r["rok_powstania"] == "1631" and r["miejsce_wydania"] == "Herbipoli" and
          r["tytul"].startswith("Ars magnesia") for r in k), "Kircher edition check")
    print("Digitizations 1 manuscript and 2 print controls, 8 empty lookups, 1631 edition checked")


def source_notes(data):
    def plain(name):
        raw = data(name).decode("utf-8")
        return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", raw)).split())

    check("Baresch to Kircher Prague, 27 April 1639 PUG 557 f. 353r f. 353v" in
          plain("neal_prague.html"), "Neal Baresch reference")
    report = plain("burlpaper.html")
    check("approximately 125 incunabula" in report, "scope of the placement")
    for shelfmark, identifier in (("DO V 24", "02177647"), ("DP IV 3", "02176145")):
        check(f"Strahov, {shelfmark}; MEI {identifier}" in report, "CERL pair " + shelfmark)
    family = plain("familie.html")
    check("Ludwig učinil roku 1674" in family and "mlýn pod vsí Michle" in family,
          "family notice")
    check(data("rybart.pdf").startswith(b"%PDF-"), "journal response")
    print("Strahov report, 2 published MEI reference pairs and family notice checked")


def baresch_references(pages, ledger):
    """Keep a repeated citation conflict visible rather than recording another object."""
    for n, note in ((112, 429), (146, 574)):
        page = " ".join(pages[n - 1].split())
        check(f"{note} Jiří Bareš Athanasiu Kircherovi z Prahy 27. dubna 1637, "
              "APUG 557/535r./535v./534r./534v." in page, f"Baresch thesis note {note}")
    timeline = " ".join(pages[210].split())
    check(re.search(r"\b3\. Georg Barschius to Kircher, Prague, 27 April 1639 4\.", timeline),
          "Baresch thesis chronology")
    rows = [(r["recipient"], r["emlo_date"], r["location_in_literature"], r["image_ids"],
             r["emlo_work"]) for r in ledger if r["sender"] == "Baresch"]
    check(rows == [("Kircher", "27 April 1639", "Rome APUG 557 353r-v", "B1 B2",
                    WORK + "5cd1b05b-b6c9-459f-9a74-91c92b3b993d")], "Baresch ledger")
    print("Baresch notes 429 and 574 cite 1637. Table 10.3 row 3 and previous ledger give 1639")


def prague_citation(raw, letters):
    """Compare the thesis notes and chronological table with the two directions in EMLO."""
    pages = raw.split("\f")
    check(len(pages) >= 211, "incomplete thesis text")
    p71, p125, p126, p211 = (" ".join(pages[n-1].split()) for n in (71, 125, 126, 211))
    baresch_references(pages, read("../lettres.csv"))
    check("Truhlář 1045 a 1046" in p125, "catalogue references")
    check(re.search(r"\b477 Rukopis:.+?VI B 12b, Propositio 410, De magnete, Responsum ad "
                    r".{1,90}Kircheri Romam Anno 1639, 19\. Februari\. 478\b", p126)
          and re.search(r"\b478 Rukopis: .{1,225}VI B 12b\./f\. 70\. 479\b", p126),
          "thesis notes 477 and 478")
    months = {"January": 1, "February": 2, "May": 5, "July": 7, "October": 10, "December": 12}
    lines = re.findall(r"(\d+)\. Théodore Moret to Kircher, [^,]+, (\d+) ([A-Za-z]+) (\d{4})", p211)
    check([int(item[0]) for item in lines] == [1, 2, 18, 21, 22, 23]
          and all(m in months for _, _, m, _ in lines),
          "thesis table 10.3")
    dates = [dt.date(int(y), months[m], int(d)).isoformat() for _, d, m, y in lines]
    check(len(letters) == 9 and dates == sorted(r["date"] for r in letters if r["from"] == "Moret")
          and not any(r["date"] == "1639-02-19" for r in letters), "outgoing dates")
    ref = [("12. března 1639", "1639-03-12", "73"), ("1. února 1642", "1642-02-01", "144"),
           ("19. února 1642", "1642-02-19", "219")]
    for label, _, fol in ref:
        check(re.search(r"\b" + re.escape(label) + r": [^:]{1,240}VI B 12b f\. " + fol + r"rv\.", p71),
              "thesis note 242 " + fol)
    incoming = {(r["date"], r["locator"]) for r in letters if r["from"] == "Kircher"}
    check(incoming == {(date, "NK CR VI B 12 b " + fol + "r-v") for _, date, fol in ref},
          "incoming dates and folios")
    print("Lelkova pp. 71, 125, 126, 211, 6 outgoing dates and 3 incoming references checked")
    print("Proposition 410 referenced separately, no Roman letter added")


def magnes(data):
    scan = ET.fromstring(data("kirmagScan.xml"))
    check(scan.findtext("./bookData/bookId") == "bub_gb_nK1DAAAAcAAJ", "Magnes scan ID")
    refs = [(int(v.attrib["leafNum"]) + 1, v.findtext("pageNumber"))
            for v in scan.findall("./pageData/page")
            if v.findtext("pageNumber") in {"453", "454", "455", "753", "754"}]
    check(refs == [(552, "453"), (553, "454"), (554, "455"), (854, "753"), (855, "754")],
          "Magnes printed page vs PDF")
    print("Magnes 1641 printed pages 453–455 and 753–754 located in scan metadata")


def replay(folder, records, files):
    # Local files only. Never follow URLs or run material from an archive.
    def data(name):
        return (folder / name).read_bytes()

    for name, source in files.items():
        b = data(name)
        check(len(b) == int(source["bytes"]) and
              hashlib.sha256(b).hexdigest() == source["sha256"], "snapshot differs: " + name)
    print(f"Snapshot hashes checked {len(files)}")
    for name in Q:
        raw = json.loads(data(name))["data"]
        expected = [(r["computed_date"], r["sender"], r["recipient"], r["shelfmark"],
                     r["record"]) for r in records if r["query"] == name]
        observed = [(x["dates"]["computed"], " / ".join(x["authors"]),
                     " / ".join(x["recipients"]), x["signatures"][0], NK + x["uuid"])
                    for x in raw]
        check(expected == observed, "index differs: " + name)
    incoming = {x["uuid"] for x in json.loads(data("km.json"))["data"]}
    check(incoming == {r["record"].removeprefix(NK) for r in records if
                       r["sender"] == "Kircher, Athanasius"}, "Kircher query")
    check(json.loads(data("mo_k.json"))["data"] == [], "reverse query")
    views = json.loads(data("paris_manifest.json"))["sequences"][0]["canvases"]
    check([v["label"] for v in views] == list("1234"), "Paris view count")
    for v in views:
        service = v["images"][0]["resource"]["service"]["@id"]
        check(files["par" + v["label"] + ".jpg"]["url"] ==
              service + "/full/full/0/default.jpg", "Paris service")
    print("HIKO rows, pair queries and Paris IIIF service IDs checked")
    neal(data("kinner_neal.html"))
    vienna(data, files)
    munich(data, files)
    provenance(data, files)
    zagan_views(data, files)
    digitizations(data)
    source_notes(data)
    magnes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshots", type=Path, help="folder of the exact source bytes")
    parser.add_argument("--inventory-layout", type=Path, help="local pdftotext -layout of akta13.pdf")
    parser.add_argument("--thesis-layout", type=Path, help="local pdftotext -layout of lelkova.pdf")
    args = parser.parse_args()
    h, e, src = read("hiko.csv"), read("emlo.csv"), read("sources.csv")
    check_ids(h, "record", NK)
    check_ids(e, "work", WORK)
    check(Counter(r["query"] for r in h) == Q, "query coverage")
    check(Counter(r["scope"] for r in h) == {"index": 43, "notice": 4,
          "notice+edition": 8, "notice+4views": 1}, "review scope")
    for row in h:
        year = dt.date.fromisoformat(row["computed_date"]).year
        check((1637 <= year <= 1643) if row["query"].startswith("moret")
              else year in (1664, 1665), "date outside window")
    pairs = {(r["date"], r["from"], r["to"]) for r in e}
    names = {"Kircher, Athanasius": "Kircher", "Moretus, Theodor": "Moret"}
    ha = {(r["computed_date"], names[r["sender"]],
           names[r["recipient"]])
          for r in h if "Kircher, Athanasius" in (r["sender"], r["recipient"])}
    check(len(pairs) == len(e) == 9 and len(ha) == 3 and ha == {
          t for t in pairs if t[1:] == ("Kircher", "Moret")}, "index overlap")
    check(all(t[1:] == ("Moret", "Kircher") for t in pairs - ha), "reverse coverage")
    old = read("../lettres.csv")
    prior = {r["emlo_work"] for r in old if r["recipient"] == "Moretus"}
    check(prior == {r["work"] for r in e if r["to"] == "Moret"}, "previous ledger")
    files = {r["file"]: r for r in src}
    check(len(src) == len(files) and len({r["url"] for r in src}) == len(src), "duplicates")
    check({"lelkova.pdf", "catpra.pdf", "kirmag.pdf", "kirmagScan.xml", "smolka2020.pdf",
           "mssCZinfo.html"} <= files.keys(), "missing notebook sources")
    for name, row in files.items():
        check(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]+", name) and
              re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) and int(row["bytes"]) > 0
              and urlsplit(row["url"]).scheme == "https", "manifest entry")
    check({r["record"] for r in h if r["scope"] != "index"} ==
          {r["url"] for r in src if r["url"].startswith(NK)}, "individual notices")
    print(f"HIKO {len(h)} distinct records, 13 individual notices, 8 edited extracts, 1 Paris original")
    print(f"GATE/EMLO {len(e)} records, {len(ha)} matched, {len(pairs - ha)} additional in reverse")
    letter_dates()
    copies(read("copies.csv"), files)
    rows = read("transfers.csv")
    transfer_checks.ledger(rows, files)
    if args.inventory_layout:
        transfer_checks.layout_check(args.inventory_layout.read_text(encoding="utf-8"), rows)
    if args.thesis_layout:
        prague_citation(args.thesis_layout.read_text(encoding="utf-8"), e)
    if args.snapshots:
        replay(args.snapshots, h, files)
    else:
        print("Offline ledger only. External bytes and historical readings not checked.")


if __name__ == "__main__":
    main()

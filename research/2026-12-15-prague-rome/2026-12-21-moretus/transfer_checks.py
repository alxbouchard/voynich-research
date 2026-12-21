"""Offline checks of the 1811 finding aid and its references. No network access."""
from collections import Counter
import datetime as dt
import json
import re
from urllib.parse import parse_qs, urlsplit

PIN = "https://pinax.bu.uwr.edu.pl/prod/?id="
CASES = {
    "named": {(1, 107), (2, 116), (3, 129), (3, 167), (3, 169), (3, 171),
              (3, 183), (3, 189), (3, 190), (3, 231), (3, 232), (3, 235),
              (4, 2), (4, 118), (4, 151)},
    "place_only": {(3, n) for n in (180, 181, 182, 186, 187, 188)},
    "related": {(3, 195), (3, 196), (3, 228), (4, 25), (4, 28), (4, 102)},
    "edition": {(4, 77)},
}
GROUPS = {
    "first": {(3, 190), (4, 2)},
    "books": {(3, 231), (3, 232)},
    "instruments": {(3, 183), (3, 235)},
    "shared": {(3, 189)},
    "published": {(4, 77)},
    "exclude": CASES["place_only"]
}
EXPECTED = {
    "first": {(3, 301), (3, 302), (4, 3), (4, 4)},
    "books": {(3, x) for x in range(387, 390)},
    "instruments": {(3, x) for x in (293, 294, 395, 396, 397)}
}
# These are local working matches to references in Staender, not original folio readings.
# (volume, old leaf, modern inventory item, target instead of comparison)
MATCHES = [(3, 142, 181, False), (3, 147, 191, False), (3, 167, 211, False),
           (3, 176, 219, False), (4, 22, 24, False), (4, 46, 55, False),
           (4, 58, 71, False), (4, 64, 77, False),
           (3, 146, 189, True), (3, 146, 190, True), (4, 1, 1, True), (4, 1, 2, True)]
ROMAN = "I II III IV V VI VII VIII IX X XI XII".split()


def require(test, reason):
    if not test:
        raise ValueError(reason)


def numbers(position):
    require(re.fullmatch(r"[1-9][0-9]{0,2}(-[1-9][0-9]{0,2})?", position), "position")
    bounds = list(map(int, position.split("-")))
    require(bounds[-1] >= bounds[0], "inverted range")
    return range(bounds[0], bounds[-1] + 1)


def ledger(rows, files):
    expected = {k: scope for scope, keys in CASES.items() for k in keys}
    priorities = {k: g for g, keys in GROUPS.items() for k in keys}
    used = {g: set() for g in GROUPS}
    entries = {(int(r["volume"]), int(r["item"])): r for r in rows}
    require(len(entries) == len(rows) and set(entries) == set(expected), "inventory cases")
    for key, r in entries.items():
        vol, _ = key
        d = dt.date.fromisoformat(r["date"])
        pg = int(r["pdf_page"])
        require(d.year == 1811 and r["description_fr"] and r["scope"] == expected[key],
                f"date or scope {key}")
        require(r["priority"] == priorities.get(key, "context"), f"priority {key}")
        require(r["status"] == ("edition_only" if key == (4, 77) else "notice_only"),
                f"unsupported original {key}")
        require(r["pinax"] == PIN + str(1588 + vol) and
                int(r["microfilm"]) == 10807 + vol, f"microfilm {key}")
        require(r["unit"] == ("folio" if vol < 3 else "page") and
                int(r["article_page"]) == 239 + pg and 9 <= pg <= 57 and
                r["reference"] == files["akta13.pdf"]["url"] + "#page=" + str(pg),
                f"pagination {key}")
        places = numbers(r["position"])
        require(places[-1] <= (200, 185, 400, 324)[vol - 1], "out of volume")
        if key in priorities:
            used[priorities[key]].update((vol, i) for i in places)
    require(all(used[g] == nums for g, nums in EXPECTED.items()), "wrong request pages")
    require(used["shared"] == {(3, 301)} and used["shared"] <= used["first"], "shared page")
    require(used["published"] == {(4, i) for i in range(129, 142)}, "memorandum")
    print("Transfer ledger 15 named, 6 place only, 6 related and 1 located in print")
    print("Request sets 4, 3 and 5 pages, 12 distinct. No manuscript originals claimed")


def crosswalk(index):
    for vol in (3, 4):
        # Local offset within a volume. The III and IV offsets must not be interchanged.
        offsets = {index[v, item][1] - 2 * old for v, old, item, target in MATCHES
                   if v == vol and not target}
        require(offsets == {9 if vol == 3 else 1}, f"old numbering {vol}")
        old_target = 146 if vol == 3 else 1
        page = 2 * old_target + offsets.pop()
        observed = {item for (v, item), (_, a, b, _) in index.items()
                    if v == vol and a <= page <= b}
        expected = {n for v, _, n, target in MATCHES if v == vol and target}
        require(observed == expected, f"shared start {vol}")
    require(index[4, 77][2] == 141 and index[4, 78][1] == 141, "end of report")
    print("8 local pagination comparisons, III 146 to p. 301 and IV 1 to p. 3, both shared")


def layout_check(text, rows):
    """Use only the separately supplied, locally extracted pdftotext -layout output."""
    pages = text.split("\f")
    if pages[-1].strip() == "":
        pages.pop()
    require(len(pages) == 60, "expected 60 PDF pages with form feeds")
    index = {}
    vol = 0
    for num, page in enumerate(pages[8:], 9):
        lines = page.splitlines()
        for i, line in enumerate(lines):
            match = re.match(r"^ *([0-9]{1,3}) +([0-9]{1,3})(?:–([0-9]+))?(?= |$)", line)
            if not match:
                continue
            n, first, last = match.groups()
            if n == "1":
                vol += 1
            key = (vol, int(n))
            require(key not in index, "duplicate row key")
            # A window checks the local date, not attribution of every word to a row.
            window = " ".join(lines[max(0, i - 2):i + 3])
            index[key] = num, int(first), int(last or first), window
    sizes = [193, 222, 236, 199, 230]
    require(list(index) == [(v, n) for v, count in enumerate(sizes, 1)
                            for n in range(1, count + 1)], "inventory numbering drift")
    for r in rows:
        key = int(r["volume"]), int(r["item"])
        num, a, b, window = index[key]
        span = numbers(r["position"])
        require((num, a, b) == (int(r["pdf_page"]), span[0], span[-1]), f"location {key}")
        d = dt.date.fromisoformat(r["date"])
        require(re.search(rf"\b{d.day} +{ROMAN[d.month - 1]} +1811\b", window), f"date {key}")
    hits = Counter({i: p.count("Żaga") for i, p in enumerate(pages, 1)
                    if i >= 9 and "Żaga" in p})
    require(hits == {14: 1, 23: 1, 34: 1, 35: 4, 36: 12, 38: 3, 39: 1, 44: 1, 45: 1},
            "Żaga references")
    require("Żaga" not in index[4, 77][3] and "bibliotekami klasztornymi" in index[4, 77][3],
            "general memorandum summary")
    print("PDF layout 1080 row numbers across 5 volumes, 28 locations and local dates checked")
    crosswalk(index)


# Entries in the PINAX manuscript descriptions and in the digitization index are different.
VIEWS = {
    "sagancat": (1617, "IV F 279", 293,
                 {7: ["zna7f"], 8: ["zna8f"], 44: ["zna44row", "zna44sig"]}),
    "bu": (2397, "IV Q 38 a", 112,
           {2: ["bur2marks"], 4: ["bur4tit"], 5: ["bur5rud"], 7: ["bur7ded"]}),
    "sgxu": (1008, "II F 77", 315, {2: ["sgxu2cue"]}),
    "sgxf": (2613, "IV Q 141", 310, {2: ["sgxf2"]}),
    "zaChron": (2614, "IV Q 142", 341, {5: ["znc5f"], 278: ["znc278f"], 303: ["znc303"]}),
    "zaHist": (1387, "IV F 136", 224, {4: ["znh4"]}),
    "gobmanifest": (None, "Akc. 1967/2", 207, {167: ["sgxgte167en"]}),
    "sgxb": (None, "GSL 628 I", 283, {3: ["sgxb3"], 64: ["sgxb64s"], 66: ["sgxb66s"],
                                     67: ["sgxb67s"], 68: ["sgxb68s"], 69: ["sgxb69s"]}),
}


def archive_snapshots(data, files, records):
    def obj(name):
        return json.loads(data(name + ".json"))

    def field(value):
        return re.sub(r"<[^>]*>", "", value or "").strip()

    def query(name):
        return parse_qs(urlsplit(files[name + ".json"]["url"]).query)

    def by_id(name):
        d = obj(name)
        records = {r["id_rekordu"]: r for r in d["data"]}
        require(len(records) == int(d["itemsCount"]) == len(d["data"]), "PINAX " + name)
        return records

    pin = {r["id_rekordu"]: r for r in records}
    m = [k for k, r in pin.items() if re.match(r"^M(?:\s|\.|$)",
                                               field(r["sygnatura_dawna"]), re.I)]
    require(m == [2397] and pin[2397]["sygnatura_dawna"] == "M IV 7 (U III 8?)" and
            pin[1008]["sygnatura_dawna"] == "U III 8", "recorded spine or cover marks")
    acts = by_id("pin267")
    series = set(range(1589, 1594))
    require(set(acts) == series | {1594} and
            field(acts[1594]["sygnatura"]) == "IV F 267 b wol. 2" and
            acts[1594]["mikrofilmy"] == "40917", "colliding shelfmark")
    for name, filter_name, value in [("pin267", "sygnatura", "IV F 267"),
                                     ("pinActa", "tresc", "Acta manualia"),
                                     ("pinBuesch", "dowolne_pole", "Büsching")]:
        require(query(name)[f"filter[{filter_name}]"] == [value], "wrong PINAX filter")
        got = by_id(name)
        if name != "pin267":
            require(set(got) == series, "outside the five volumes")
        for v, (legacy, cards) in enumerate(zip([857, 858, 859, 860, 865],
                                               [200, 185, 200, 162, 162]), 1):
            r = got[1588 + v]
            require(field(r["sygnatura"]) == f"IV F 267 wol. {v}" and
                    r["sygnatura_dawna"] == f"Akc. 1948/{legacy}" and
                    r["mikrofilmy"] == str(10807 + v) and r["liczba_kart"] == cards and
                    "Acta manualia" in field(r["tresc"]) and
                    not r["iip_link"] and not r["bcuwr_link"] and
                    r["odnosniki"].split("|")[0] == files["akBBAW.pdf"]["url"],
                    f"IV F 267 volume {v}")
    require(not ((series | {13001}) & set(pin)), "administrative source in tag 88")
    for search in ("pBU867", "pBU11", "pBUAk"):
        r = by_id(search)[13001]
        require(field(r["sygnatura"]) == "Akc. 1948/867" and
                "1811 und 1812" in field(r["tresc"]) and r["mikrofilmy"] == "40932" and
                r["liczba_kart"] == 163 and not r["iip_link"] and not r["bcuwr_link"],
                "library series")
    require(by_id("pinFilt279")[1617]["iip_link"], "PINAX positive")
    negative = {"zzis267": "IV F 267", "zzisActa": "Acta manualia",
                "zzActa859": "1948/859", "zzActa860": "1948/860",
                "zzActa10810": "10810", "zzActa10811": "10811",
                "zBU867": "1948/867", "zBU40932": "40932", "zBU1811": "1811 und 1812"}
    for name, needle in {**negative, "zzis279": "IV F 279", "zzpos": "IV F 279"}.items():
        q = query(name)
        dept = "0" if name.startswith("zzis") else "RKP"
        require(q["txt"] == [needle] and q["filter[pochodzenie]"] == [dept],
                "wrong digitization query " + name)
        d = obj(name)
        if name in negative:
            require(d.get("success") is False and
                    d["errors"]["reason"] == "Brak danych spełniających zadane kryteria",
                    "different response " + name)
        else:
            require(d["success"] and d["total"] == 1 and
                    d["data"][0]["id_rekordu"] == 73288, "digitization control")
    print("PINAX 5 Acta volumes plus 1 administrative file, 9 empty digitization lookups and 2 controls")
    count = 0
    for name, (ident, shelfmark, length, samples) in VIEWS.items():
        m = obj(name)
        canvases = m["sequences"][0]["canvases"]
        require(m["@id"] == files[name + ".json"]["url"] and len(canvases) == length and
                shelfmark in [v["value"] for v in m["metadata"]], "manifest " + name)
        if ident is not None:
            r = pin[ident]
            identifier = parse_qs(urlsplit(r["iip_link"]).query)["s"][0]
            require(r["sygnatura"] == shelfmark and m["@id"].endswith("/" + identifier + "/manifest"),
                    "PINAX to IIIF " + name)
        for n, views in samples.items():
            c = canvases[n - 1]
            prefix = c["images"][0]["resource"]["service"]["@id"].rstrip("/") + "/"
            for filename in views:
                require(c["label"] == f"Strona {n}" and
                        files[filename + ".jpg"]["url"].startswith(prefix), "canvas " + filename)
                count += 1
    print(f"Transfer and comparison materials, {len(VIEWS)} IIIF manifests, {count} views or details")

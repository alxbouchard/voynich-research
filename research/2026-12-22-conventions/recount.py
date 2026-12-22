"""Recount margin annotations. No network or third-party executable code.

Coordinates derived from Ryan Allen's glyph map (CC BY 4.0).
See METHODS.md for sources and the limits of this internal consistency check.
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import statistics
import zipfile
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
R = ROOT / "research"
ZL = ROOT / "voynich_20261028/data/ZL3b-n.txt"
IT = ZL.with_name("IT2a-n.txt")
STARS = R / "2026-12-14-deux-voix/resultats/02-liens/stars.csv"
CENTRES = R / "2026-12-14-rouge-et-lune/resultats/03-centres/centres.csv"
IMAGES = R / "2026-12-14-rouge-et-lune/resultats/01-sources/images.csv"
LINES = R / "2026-12-15-blanc-au-dessus/resultats/lines.csv"
REGISTER = R / "2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz"
REGISTER_SHA = "9db9364fcbf166c7720b25fcb2d1f9fde1e8709529d7fe3dbb989f1a3d61e5ab"
MAP = "d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e"
DIGEST = {
    ZL: "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    IT: "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    STARS: "034440e633d3ddc66942a5b247deda4891b727c08f5c65e1cc993a4b77ae4837",
    CENTRES: "5ea9e59c6e74146d2a1f694bbbfd229c4a9661ea747d95601a886054cf5e08a1",
    IMAGES: "276e937f3ce12c06908b34b5b4ae5bfb1b8b42a2f390517fec918000ed73300f",
    LINES: "f11162d0071bae35bc9c4fa394d5a06c898e43d420e81a5c6166bd5be1747aca",
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def pinned(path):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == DIGEST[path], path.name)
    return raw.decode("utf8")


def rows(path):
    return list(csv.DictReader(io.StringIO(pinned(path))))


def edition(path, pages):
    lines = {}
    sheets = {}
    for num, row in enumerate(pinned(path).splitlines(), 1):
        head = re.match(r"^<(f\w+)> .*\$Q=T .*\$B=(\d+)", row)
        if head and head[1] in pages:
            sheets[head[1]] = int(head[2])
        m = re.fullmatch(r"<(f\w+)\.(\d+),.([P]\w)>\s*(.*)", row)
        if not m or m[1] not in pages:
            continue
        locus = m[1] + "." + m[2]
        require(locus not in lines, locus)
        lines[locus] = (m[3], m[4], num)
    require(set(sheets) == set(pages), "Page headers")
    return lines, sheets


def opening(row):
    return row[1].startswith("<%>")


def record(pages, zl, it, sheets):
    """Do not conflate ZL star notes, drawings, line assignments and paragraphs."""
    centres = rows(CENTRES)
    require(len(centres) == 324, "Centre count")
    primary = {}
    for r in centres:
        if r["visual"] == "?":
            require((r["page"], r["rank"]) == ("f106r", "3"), "Small companion")
            continue
        key = r["zl_next"] or "f107v.45"
        require(key not in primary and key.startswith(r["page"] + "."), key)
        primary[key] = r
    subset = rows(STARS)
    stars = {s["locus"]: s for s in subset}
    require(len(stars) == len(subset) == 323 and stars.keys() == primary.keys(), "Link set")
    for key, r in stars.items():
        require(int(r["block"]) == sheets[r["page"]], key)
        require(all(r[k] == primary[key][k] for k in ("page", "x", "y")), key)
        for name, lines in (("ZL", zl), ("IT", it)):
            require(int(r[name + "_source"]) == lines[key][2], key)
            require(int(r[name + "_starts"]) == opening(lines[key]), key)
    out = []
    for page in pages:
        sub = [k for k in stars if stars[k]["page"] == page]
        codes = Counter((opening(zl[k]), opening(it[k])) for k in sub)
        nearest = [k for k in sub if stars[k]["matches"] == "1"]
        starts = [k for k in zl.keys() & it.keys()
                  if k.startswith(page + ".") and opening(zl[k]) and opening(it[k])]
        out.append(dict(
            page=page, sheet=sheets[page], primary=len(sub),
            both=codes[True, True], neither=codes[False, False],
            zl_only=codes[True, False], it_only=codes[False, True],
            both_without_star=len(set(starts) - stars.keys()),
            nearest=len(nearest), nearest_both=len(set(starts) & set(nearest)),
            nearest_neither=sum(not opening(zl[k]) and not opening(it[k]) for k in nearest),
        ))
    return stars, out


def bundled(pages):
    """Existing compressed Allen extract. Reuse S112 for vertical alignment."""
    raw = REGISTER.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == REGISTER_SHA, "Register digest")
    images, records = json.loads(gzip.decompress(raw))
    words = defaultdict(dict)
    for p, meta in pages.items():
        require(all(meta[k] == str(images[p][k]) for k in ("width", "height", "sha256")), p)
    for tag, r in records.items():
        key, num = tag.rsplit(".w", 1)
        page = key.split(".")[0]
        if page not in pages:
            continue
        i = int(num)
        require(i not in words[key] and page == r["image"], tag)
        words[key][i] = dict(ink_x1=str(r["ink"][2]), reading=r["eva"])
    return words


def boxes(path, pages):
    require(path.stat().st_size == 87500918, "Archive size")
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == MAP, "Archive digest")
    words = defaultdict(dict)
    with zipfile.ZipFile(io.BytesIO(data)) as arc:
        def table(t):
            with arc.open("glyph-map/" + t + ".tsv") as f:
                yield from csv.DictReader(io.TextIOWrapper(f), delimiter="\t")
        source = {r["image"]: r for r in table("pages")}
        for p, meta in pages.items():
            require(all(meta[k] == source[p][k] for k in ("width", "height", "sha256")), p)
        for r in table("words"):
            if r["page"] not in pages:
                continue
            key, i = r["locus"], int(r["word"])
            require(i not in words[key] and r["image"] == r["page"], key)
            words[key][i] = r
    return words


def verify_alignment(stars, words):
    y = defaultdict(dict)
    for key, group in words.items():
        if all(i in group and group[i]["box_y0"] and group[i]["box_y1"] for i in [1, 2, 3]):
            y[key.split(".")[0]][key] = statistics.median(
                (int(group[i]["box_y0"]) + int(group[i]["box_y1"])) / 2 for i in [1, 2, 3])
    for key, r in stars.items():
        estimates = y[r["page"]]
        d = sorted((abs(h - int(r["y"])), k) for k, h in estimates.items())
        exact = d[0][1] == key and d[0][0] < d[1][0]
        require(exact == bool(int(r["matches"])), key + " nearest line")


def edge(row, group):
    """Strict field count and final-group match as in S146, no inferred boxes."""
    raw = re.sub(r"<![^>]*>|<@H=.>", "", row[1]).strip()
    raw = raw.removeprefix("<%>").removesuffix("<$>")
    fields = re.sub(r"\[[^\]]*\]|\{[^}]*\}", "?", raw).split(".")
    if len(group) < 3 or 1 not in group or max(group) != len(fields):
        return None, "missing_or_numbering"
    if not all(q["ink_x1"] for q in group.values()):
        return None, "missing_edge"
    last = group[len(fields)]
    x = int(last["ink_x1"])
    if x != max(int(q["ink_x1"]) for q in group.values()):
        return None, "position"
    if not re.fullmatch("[a-z]+", fields[-1]) or fields[-1] != last["reading"].replace(" ", "").replace("+", ""):
        return None, "uncertain_end"
    return x, "ok"


def cohort(zl, it, sheets, stars, words):
    decisions = []
    for key in zl:
        page, line = key.split(".")
        prev = page + "." + str(int(line) - 1)
        entry = dict(page=page, sheet=sheets[page], locus=key, above=prev, star=int(key in stars),
                     nearest=stars[key]["matches"] if key in stars else "", group="", end_x="", status="")
        decisions.append(entry)
        if int(line) == 1:
            entry["status"] = "first"
            continue
        if any(k not in ed or ed[k][0] != "P0" for ed in (zl, it) for k in (prev, key)):
            entry["status"] = "missing_or_not_P0"
            continue
        if any(re.search(r"<[-~]>", ed[k][1]) for ed in (zl, it) for k in (prev, key)):
            entry["status"] = "drawing"
            continue
        flags = [flag for ed in (zl, it) for flag in (opening(ed[key]), "<$>" in ed[prev][1])]
        if len(set(flags)) != 1:
            entry["status"] = "disagreement"
            continue
        entry["group"] = ("A" if flags[0] else "C") if key in stars else ("D" if flags[0] else "B")
        x, status = edge(zl[prev], words.get(prev, {}))
        entry.update(status=status, end_x=x or "")
    return decisions


def rank_score(a, b):
    return F(sum(2 * (x < y) + (x == y) for x in a for y in b), 2 * len(a) * len(b))


def rates(data, groups, pair):
    result = {}
    i, j = pair
    for label in ("all", "T6", "rest"):
        sheets = defaultdict(list)
        for (sheet, _), d in data.items():
            if (label == "T6" and sheet != 6) or (label == "rest" and sheet == 6):
                continue
            if all(d.get(group) for group in groups):
                sheets[sheet].append((rank_score(d[i], d[j]), len(d.get("C", []))))
        if not sheets:
            continue
        values = {s: statistics.mean(x for x, _ in v) for s, v in sheets.items()}
        result[label] = dict(
            score=statistics.mean(values.values()), sheets=values,
            pages=sum(map(len, sheets.values())),
            cases=sum(n for v in sheets.values() for _, n in v))
    return result


def gate(ab):
    if not {"T6", "rest"} <= ab.keys():
        return False
    return (ab["T6"]["score"] >= F(3, 4) and ab["rest"]["score"] >= F(3, 4)
            and sum(x > F(1, 2) for x in ab["rest"]["sheets"].values()) >= 4)


def verdict(x, y):
    if x >= F(3, 4) and F(35, 100) <= y <= F(65, 100):
        return "running"
    if y >= F(3, 4) and F(35, 100) <= x <= F(65, 100):
        return "opening"
    return "abstain"


def display(d):
    return {k: dict(score=round(float(r["score"]), 6), pages=r["pages"],
                    C=r["cases"], by_sheet={s: round(float(v), 6) for s, v in r["sheets"].items()})
            for k, r in d.items()}


def compare(decisions, strict=False, controls_only=False):
    data = defaultdict(lambda: defaultdict(list))
    for r in decisions:
        if r["status"] != "ok" or (strict and r["star"] and r["nearest"] != "1"):
            continue
        data[r["sheet"], r["page"]][r["group"]].append(r["end_x"])
    ab = rates(data, "AB", "AB")
    output = dict(AB=display(ab), control=gate(ab))
    if controls_only or not gate(ab):
        return output
    valid = [d for d in data.values() if set("ABC") <= d.keys()]
    output["eligible"] = len(valid) >= 3 and sum(len(d["C"]) for d in valid) >= 15
    if not output["eligible"]:
        return output
    ac, cb = rates(data, "ABC", "AC"), rates(data, "ABC", "CB")
    output.update(AC=display(ac), CB=display(cb))
    output["local"] = {k: verdict(r["score"], cb[k]["score"]) for k, r in ac.items()}
    ready = (all(k in ac and ac[k]["pages"] >= 2 for k in ("T6", "rest"))
             and len(set(output["local"].values())) == 1)
    output["description"] = output["local"]["all"] if ready else "abstain"
    pages = []
    for (sheet, page), d in data.items():
        line = dict(page=page, sheet=sheet)
        line.update({k: len(d.get(k, [])) for k in "ABCD"})
        for pair in ["AB", "AC", "CB"]:
            i, j = pair
            required = "AB" if pair == "AB" else "ABC"
            line[pair] = (round(float(rank_score(d[i], d[j])), 6)
                          if set(required) <= d.keys() else "")
        pages.append(line)
    output["pages"] = pages
    return output


def output(path, data):
    with path.open("x", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(data)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--map", type=Path, help="Local copy of the pinned Ryan Allen archive")
    cli.add_argument("--out", type=Path, help="New output directory")
    cli.add_argument("--controls-only", action="store_true")
    args = cli.parse_args()
    require(rank_score([1, 2], [5]) == 1 and rank_score([1], [1]) == F(1, 2)
            and rank_score([2], [1]) == 0, "Rank orientation")
    pages = {r["page"]: r for r in rows(IMAGES)}
    zl, sheets = edition(ZL, pages)
    it, other = edition(IT, pages)
    require(len(pages) == 23 and sheets == other, "Sheet metadata")
    require(zl.keys() - it.keys() == {"f106r.29"} and not (it.keys() - zl.keys()), "Line inventory")
    stars, inventory = record(pages, zl, it, sheets)
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        output(args.out / "inventory.csv", inventory)
    totals = {k: sum(r[k] for r in inventory) for k in list(inventory[0])[2:]}
    print("Manuscript", totals)
    print("T6", {k: sum(r[k] for r in inventory if r["sheet"] == 6) for k in totals})
    words = bundled(pages)
    print("Verified 323 associations against the two editions and the star inventory.")
    if args.map:
        original = boxes(args.map, pages)
        verify_alignment(stars, original)
        require(original.keys() == words.keys(), "Locus coverage")
        for key, group in original.items():
            require(group.keys() == words[key].keys(), key)
            for i, r in group.items():
                require((r["ink_x1"], "".join(r["reading"].split())) ==
                        (words[key][i]["ink_x1"], words[key][i]["reading"]), key)
        words = original
        print("Recomputed 323 alignment flags and compared all word endpoints with the register.")
    anchors = rows(LINES)
    require(len(anchors) == 186 and all(
        edge(zl[r["above"]], words[r["above"]]) == (int(r["end"]), "ok") for r in anchors
    ), "Study 146 right edges")
    print("Verified 186 archived right edges from Study 146.")
    decisions = cohort(zl, it, sheets, stars, words)
    stats = {}
    for name, strict in [("main", False), ("nearest", True)]:
        result = compare(decisions, strict, args.controls_only)
        table = result.pop("pages", None)
        stats[name] = result
        if table and args.out:
            output(args.out / (name + ".csv"), table)
    if args.out and not args.controls_only:
        output(args.out / "lines.csv", decisions)
        with (args.out / "summary.json").open("x", encoding="utf8") as f:
            json.dump(stats, f, indent=2, sort_keys=True)
            f.write("\n")
    print(json.dumps(stats, sort_keys=True))


if __name__ == "__main__":
    main()

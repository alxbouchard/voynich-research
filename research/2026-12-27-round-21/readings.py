"""Assemble manuscript comparison units from the frozen readings. Offline, no API."""
from collections import Counter, defaultdict
from csv import DictReader
from hashlib import sha256
from pathlib import Path
import re
from typing import NamedTuple, Optional

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def read(stem):
    with (DATA / (stem + ".csv")).open(encoding="utf-8", newline="") as src:
        return list(DictReader(src))


class Item(NamedTuple):
    ref: str       # table row identifier
    raw: str       # mark as transcribed, not necessarily usable
    key: str       # chapter or title identifier, never given to the predictor
    target: Optional[str]  # physical destination of the opening, not its numeral
    note: str = ""


def simple(raw):
    """One unambiguous location only. Do not silently choose the first of a list."""
    return raw if re.fullmatch(r"[0-9]+[rv]?", raw) else None


def english(book, *, window="leaves", how="both"):
    pages = {}
    for row in read(book + "_body"):
        titles = [x for x in row["titles"].split("|") if x.strip()]
        assert row["first"] == (f"B{len(pages)+1:03d}" if titles else "")
        for _ in titles:
            pages[f"B{len(pages)+1:03d}"] = row["view"] + row["side"]
    table = read(book + "_table")
    readers = [read(book + "_match" + i) for i in ("", "2")]
    assert all(len(r) == len(table) for r in readers)
    items = []
    for i, (row, a, b) in enumerate(zip(table, *readers), 1):
        assert a["id"] == b["id"] == f"T{i:03d}"
        side = row["view"] + row["column"][0]
        if book == "w213":
            assert side in {"168L", "168R", "169L", "169R", "170L"}
            if side == {"leaves": "168L", "spreads": "170L"}[window]:
                continue
        assert how in ("both", "first", "exact")
        key = a["body"]
        note = a["mode"] + "/" + b["mode"]
        if how != "first" and key != b["body"]:
            key = ""
            note = "disagree"
        if how == "exact" and note != "exact/exact":
            key = ""
        items.append(Item(a["id"], row["mark"], key, pages[key] if key else None, note))
    return items


def veterinary(book, *, use_chapters=False):
    """For W702 look at headings crossing the recto boundary, not at catchwords."""
    table = read(book + "_table")
    body = read(book + "_body")
    per_leaf = book == "w702"
    turns = {}
    if per_leaf:
        scanned = {int(r["view"]): r for r in body}
        omitted = [v for v, r in scanned.items() if r["leaf"] == "-"]
        assert omitted == [89, 90, 97, 98]
        for v in omitted:
            assert scanned[v]["chapters"] == scanned[v-2]["chapters"]
        body = [r for r in body if r["leaf"] != "-"]
        for r in read("w702_turns"):
            assert r["status"] in ("yes", "no", "?")
            turns[r["next"]] = r["first"], r["status"]
        expected = {(a["view"], b["view"]) for a, b in zip(body, body[1:])
                    if b["leaf"].endswith("r") and b["chapters"]}
        assert expected == {(v, u) for u, (v, s) in turns.items()}
    destinations = defaultdict(list)
    for i, row in enumerate(body):
        view = row["view"]
        for pos, num in enumerate(row["chapters"].split()):
            if not num.isdecimal():
                continue
            page = row["leaf"][:-1] if per_leaf else view
            if not pos and view in turns:
                prev, status = turns[view]
                assert prev == body[i-1]["view"]
                if status == "yes":
                    page = body[i-1]["leaf"][:-1]
                elif status == "?":
                    page = None
            destinations[num].append(page)
    counts = Counter(r["chapter"] for r in table)
    items = []
    for i, r in enumerate(table, 1):
        key = r["chapter"]
        mark = key if use_chapters else r["mark"]
        note = ""
        target = None
        if not key.isdecimal() or counts[key] != 1:
            note = "table key uncertain or repeated"
        elif len(destinations[key]) != 1 or not destinations[key][0]:
            note = "no unique certain body key"
        else:
            target = destinations[key][0]
        items.append(Item(f"T{i:03d}", mark, key, target, note))
    return items


def old_readings():
    """Check that the reduced join table agrees with study 90, when present."""
    folder = HERE.parent / "2026-12-14-manuscrits-apparentes" / "lectures"
    rows = read("florence_join")
    if folder.is_dir():
        for spec in read("florence_inputs"):
            name = spec["list"]
            path = folder / (name + ".csv")
            assert sha256(path.read_bytes()).hexdigest() == spec["sha256"]
            with path.open(encoding="utf-8-sig", newline="") as src:
                original = [(r["index"], r["numero"]) for r in DictReader(src)]
            assert original == [(r["index"], r["number"]) for r in rows if r["list"] == name]
    return rows


def florence(*, blind=False):
    rows = old_readings()
    unique = {}
    for name in ("fi-a", "fi-b", "text-a", "text-b"):
        part = [r for r in rows if r["list"] == name and r["number"].isdecimal()]
        counts = Counter(r["number"] for r in part)
        unique[name] = {r["number"]: r["index"] for r in part if counts[r["number"]] == 1}
    linked = {}
    for number, index in unique["fi-a"].items():
        if unique["fi-b"].get(number) == index:
            page = unique["text-a"].get(number)
            if page and unique["text-b"].get(number) == page:
                assert index not in linked
                linked[index] = number, page
    other = {r["id"]: r["mark"] for r in read("florence_blind")}
    items = []
    for r in read("florence_table"):
        index = r["index"]
        key, page = linked.get(index, ("", None))
        mark = other[r["label"]] if blind and r["label"] else r["mark"]
        items.append(Item("I" + index.zfill(3), mark, key, page, "" if page else "no consensus"))
    return items


def cambridge():
    idx = read("trinity_o19_index")
    old, new = [r for r in idx if int(r["view"]) <= 416], [r for r in idx if int(r["view"]) >= 423]
    assert len(old) + len(new) == len(idx)
    addresses = {}
    for i, row in enumerate(new, 1):
        if simple(row["field"]):
            addresses.setdefault(row["field"], i)
    planned = list(addresses.items())[:5]
    real = sorted([r for r in read("trinity_o19_places") if r["rank_tested"]],
                  key=lambda r: int(r["rank_tested"]))
    assert planned == [(r["old"], int(r["rank_tested"])) for r in real]
    before, after = [sum(bool(r["field"]) for r in portion) for portion in (old, new)]
    presence = (len(old) >= 20 and len(new) >= 20 and 10*before <= len(old)
                and 5*after >= 4*len(new))
    hits, strict = (sum(int(r[k]) for r in real) for k in ("hits", "strict"))
    o25 = read("trinity_o25")
    repeats = [(a["mark"], a["target_checked"], b["target_checked"])
               for a, b in zip(o25, o25[1:]) if simple(a["mark"]) and a["mark"] == b["mark"]]
    return {"O.1.9": {"earlier": [before, len(old)], "later": [after, len(new)],
                      "multiple": sum("+" in r["field"] for r in new),
                      "field_pass": presence, "distinct_checked": [n for n, i in planned],
                      "thematic": hits, "lexical": strict,
                      "field_with_thematic": presence and hits >= 4,
                      "field_with_lexical": presence and strict >= 4},
            "O.2.5": {"entries": len(o25), "simple": sum(bool(simple(r["mark"])) for r in o25),
                      "adjacent_repeats": repeats}}

"""Read only pinned IVTFF plain text. No pixel, coordinate or external data."""
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import csv
import json
import re

FILES = {
    "ZL": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "IT": ("IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
}
PILOT = frozenset("ACH")
PLAIN = re.compile("[a-z]+").fullmatch
INI = "ktpf"
PAGE = re.compile(r"^<(f\w+)>")
RECORD = re.compile(r"^<(f\w+)\.(\d+),(.)(\w\w)>[ \t]*(.*)$")


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def dump(out, name, thing):
    (out / name).write_text(json.dumps(thing, sort_keys=True, indent=2, ensure_ascii=True,
                                       allow_nan=False) + "\n", encoding="ascii")


def table(out, name, rows, keys=None):
    rows = list(rows)
    with (out / name).open("w", encoding="ascii", newline="") as f:
        w = csv.DictWriter(f, keys or list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


@dataclass(frozen=True)
class Line:
    edition: str
    row: int
    loc: str
    sheet: str
    currier: str
    hand: str
    section: str
    locator: str
    opening: bool
    words: tuple
    edges: tuple  # 'D' = <->, 'U' = <~>, '.' or ','

    @property
    def q(self):
        return self.sheet[0]

    @property
    def page(self):
        return self.loc.split(".")[0]

    @property
    def pilot(self):
        return self.q in PILOT

    @property
    def regular(self):
        return self.locator in "+*@" and not self.opening

    def role(self, j):
        if j == 0:
            return "L"
        return {".": "M", ",": "C", "D": "D", "U": "U"}[self.edges[j-1]]

    def readable(self, j):
        # A doubtful right space blocks a target. Do not join far neighbours.
        if j < len(self.edges) and self.edges[j] in (",", "U"):
            return False
        if not PLAIN(self.words[j]):
            return False
        if j == 0:
            return True
        return self.edges[j-1] in (".", "D") and bool(PLAIN(self.words[j-1]))


def parts(body):
    text = re.sub(r"<[!@$][^>]*>", "", body)
    opening = "<%>" in text
    check(not opening or text.startswith("<%>"), "Paragraph tag")
    text = text.removeprefix("<%>")
    fields = re.split(r"(<->|<~>|[.,])", text)
    words = tuple(fields[::2])
    check(all(w and w.isascii() and not re.search(r"[<>\s]", w) for w in words),
          "Unexpected text field")
    edges = tuple({"<->": "D", "<~>": "U"}.get(s, s) for s in fields[1::2])
    return opening, words, edges


def source(folder, name):
    path, digest = FILES[name]
    raw = (folder / path).read_bytes()
    check(sha256(raw).hexdigest() == digest, "Different IVTFF version " + name)
    return raw.decode("utf-8")


def records(folder, name):
    out = []
    seen = set()
    meta = {}
    for number, text in enumerate(source(folder, name).splitlines(), 1):
        if not text.strip() or text.startswith("#"):
            continue
        m = PAGE.match(text)
        if m:
            page = m[1]
            meta = dict(re.findall(r"\$([A-Z])=([^\s>])", text))
            continue
        m = RECORD.fullmatch(text)
        check(m is not None and m[1] == page, f"Unparsed record {name} {number}")
        panel, n, locator, kind, body = m.groups()
        for k, v in re.findall(r"<@([A-Z])=(.)>", body):
            check(k == "H" and page == "f115r", "Check local tag scope")
            meta[k] = v
        if kind != "P0":
            continue
        loc = panel + "." + n
        check(loc not in seen, "Duplicate " + loc)
        seen.add(loc)
        out.append(Line(name, number, loc, meta["Q"]+meta["B"], meta.get("L", "?"),
                        meta["H"], meta["I"], locator, *parts(body)))
    check(len(out) == {"ZL": 3885, "IT": 3884}[name], "P0 line count")
    return out


@dataclass(frozen=True)
class Site:
    line: Line
    j: int
    role: str
    base: str
    prefix: str
    previous: str
    final: int

    @property
    def ident(self):
        return f"{self.line.loc}.w{self.j+1}"

    def key(self, test, by="quire"):
        a = self.line
        place = {"quire": a.q, "sheet": a.sheet, "page": a.page,
                 "none": "*"}[by]
        return (place, self.base, a.currier, a.hand, a.section,
                str(self.final), self.previous if test == "Y" else "*")


FAMILY = re.compile(r"(qo|o|y)([kt][a-z]+)")


def sites(lines, test, pilot=False, variant="primary", masked=False):
    """Yield one admissible pair member. Keep the whole tail incl. k/t."""
    for a in lines:
        if a.pilot != pilot or not a.regular or a.currier not in ("A", "B"):
            continue
        if a.hand not in "12345" or a.section not in "ABCHPSTZ":
            continue
        if variant == "no_comma" and "," in a.edges:
            continue
        for j, word in enumerate(a.words):
            role = a.role(j)
            if role not in (("D", "M") if test == "Y" else ("D", "L")):
                continue
            if not a.readable(j):
                continue
            m = FAMILY.fullmatch(word)
            if not m or (test == "Y" and m[1] == "qo"):
                continue
            if variant == "o_qo" and m[1] == "y":
                continue
            if variant == "first_gap" and role == "D" and "D" in a.edges[:j-1]:
                continue
            if variant == "distant" and role == "M":
                if j < 2 or any(e != "." for e in a.edges[j-2:j+1]):
                    continue
            prev = "*" if j == 0 else ("Y" if a.words[j-1].endswith("y") else "N")
            yield Site(a, j, role, m[2], "?" if masked else m[1], prev,
                       int(j == len(a.words)-1))


def strata(source_sites, test, by="quire"):
    """First arm has higher predicted probability (D for Y and L for Q)."""
    cells = defaultdict(lambda: [[], []])
    for s in source_sites:
        first = s.role == ("D" if test == "Y" else "L")
        cells[s.key(test, by)][0 if first else 1].append(s)
    return {k: (a, b) for k, (a, b) in sorted(cells.items()) if a and b}


def shape(cells, test):
    d = 0 if test == "Y" else 1
    return dict(strata=len(cells), restarts=sum(len(v[d]) for v in cells.values()),
                comparison=sum(len(v[1-d]) for v in cells.values()),
                tails=len({k[1] for k in cells}),
                quires=len({s.line.q for v in cells.values() for s in v[d]}),
                restart_sheets=len({s.line.sheet for v in cells.values() for s in v[d]}))

#!/usr/bin/env python3
"""Reconstruct numbered prose lines from three pinned thesis PDF windows.

Public entry points: iter_lines(directory), normalize_word(token) and
audit(directory). No command emits the transcription. See README130.md.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from typing import Iterator
import unicodedata


@dataclass(frozen=True)
class Line:
    author: str
    witness: str
    pdf_page: int
    pdf_end: int
    face: str
    line: int
    words: tuple[str, ...]
    face_has_image: bool


@dataclass(frozen=True)
class _Source:
    author: str
    witness: str
    url: str
    sha256: str
    layout_sha256: str
    first: int
    last: int
    offset: int
    beginning: str
    end: str
    first_note: int
    last_note: int
    images: tuple[int, ...]


_ROOT = "https://katalog.marmara.edu.tr/veriler/yordambt/cokluortam/"
_SOURCES = (
    _Source("okun", "medical", _ROOT + "4D/D0398CDD-3CE4-9646-90DA-D0878BAA9E06.pdf",
            "b644ddddcf58360e433bda2449a7336eef925a18a8b4b0de8319abdfe3414241",
            "bfdc5b6b66b5e4b42317e87e8d1e0b9db4498e1a7604a34c32b9ce5b3048808c",
            91, 296, 14, "1b", "203b", 45, 86,
            (92, 94, 97, 99, 103, 106, 107, 108, 110, 111, 112, 114, 124, 127,
             131, 140, 145, 148, 157, 159, 161, 167, 168, 170, 173, 179, 184,
             185, 190, 197, 198, 199, 207, 209, 215, 222, 227, 233, 235, 236,
             242, 244, 255, 257, 258, 266, 267, 274, 279, 283, 293, 295)),
    _Source("tosun", "history", _ROOT + "2C/EC320199-96AD-854C-A707-05EB6EF23F9D.pdf",
            "54b99d4c4105ca743df61ab969da3497f197fca0d96d14db3b23011bc2b5d954",
            "89b9beafe375d633f5f31594c466c58bc4ec6cddeeeabe3c800b0525c3640e3a",
            87, 112, 12, "121b", "151a", 94, 129,
            (87, 93, 94, 96, 97, 100, 101, 104, 109, 110, 111)),
    _Source("simsek", "history", _ROOT + "1A/F75731F7-4432-DC41-90BD-F38305BF0EC0.pdf",
            "78a91f6db857fae028a98067c15c22aee7ea0f06d1e757c91ab52a517c210305",
            "3f87b83fdc4e95b6ad48fbcc9601ed23ec6cd990ba63ccf94b1979f6f4585b49",
            96, 123, 12, "241b", "271a", 119, 136, (113, 114, 117)),
)

# Whole numbered lines intersecting editorial quotation, direct speech or an
# attributed passage. Deliberately extend ambiguous, nested or unclosed spans.
# The keys refer to manuscript coordinates, independent of PDF line wrapping.
_QUOTED = {
    "okun": """
        7a:1-2 7a:12-13 10b:11-12 11b:6-8 13b:2-3 14b:6-11
        34a:8-15 34b 35a:1-4 37a:14-15 37b:1-5 39a:1-2 48a:12-14 53b:7-8
        89b:12-15 90a 90b 91a 91b:1-13 92a:6-9 96a:8-14
        111b:7-12 126a:8-9 127b:9-15 128a:1-7 131a:7-12 133b:14-15
        134a:1 154a:13-14 155a:4-6 159a:9-14 167a:8-15 167b 168a
        168b 169a:1-10 169b:8-15 170a 170b 174b:8-15 175a:1-4
        176b:14-15 177a:1-6 191a:5-15 191b:1 192b:10-13 194a:9-14
        """,
    "tosun": """
        122a:1-3 122a:6 122a:15 122b 123a:1-5 124a:14-15 124b:1-5
        124b:14-15 125a:1-2 125a:5-15 125b 126a 126b 127a:1-7
        129a:3-4 130b:13-15 131a:6-8 131b:10-14 132a:12-14
        134b:4-5 135a:15 135b:1-3 135b:7 135b:14-15 136a:1
        136a:9-15 136b:1-5 136b:10-12 136b:15 137a:1 138a:7-15
        138b:1 138b:15 139b:5-8 143a:5-6 143b:9-10 144b:15
        145a:1-2 146a:13-14 146b:1-4 146b:13-14 148b:8-10 150a:10-12
        """,
    "simsek": """
        241b:2-13 243a:12-14 243b:2-3 243b:5-8 243b:11-13
        243b:15 244a:1-10 244b:5-7 246a:2-15
        246b:1-4 247a:14-15 248b:10-13 249a:3-6 249a:8-15
        249b:10-15 250a:1-2 250a:6-7 251b:14-15 252a:1-2 252a:8
        252a:11-15 252b:4-6 253b:8-9 253b:12-13 254a:7-10 255a:3
        255a:9-15 256a:11-13 258b:10-15 259a:3 259b:1-2 260a:13-14
        260b:3 261a:9-10 261b:5-7 262a:15 262b:1-6 262b:8-15
        263a:8-15 263b:1-4 263b:7-15 264a:5-11 264a:12-15
        264b:1-14 265a:9-10 265b:5 265b:9-15 266a 266b:1-5
        266b:15 267a:1-8 267a:11-15 267b:1-7 268b:1-4 268b:8-9
        268b:11-15 269a:1-2 270a:14 270b:11-12
        """,
}
_VERSE = {"okun": "11b:6-8", "tosun": "122a:4 150b:6-7 151a:7-15", "simsek": ""}
_UNSURE = {"okun": "105b:15 106a:1", "tosun": "121b:1 135b:10", "simsek": "271a:15"}
# Continuous chapter inventories and an opening list of names. Ordinary
# running descriptions and prescriptions stay eligible.
_LISTS = {
    "okun": """
        2a:1-9 26b:3-15 27a:1-11 53a:7-14 82b:1-15 83a 83b:1-11
        115b 116a:1-3 146b:15 147a:1-14 160a:8-15 160b:1 181b:12-15
        182a:1-13
        """,
    "tosun": "",
    "simsek": "",
}
_REGULAR = tuple(range(1, 16))
_IRREGULAR = {
    "okun": {"1b": tuple(range(1, 14)), "73a": (*range(1, 11), 13, 11, 12, 14, 15),
             "93b": (*range(1, 11), 12, 13, 14, 15),
             "203a": tuple(range(1, 18)), "203b": tuple(range(1, 11))},
    "tosun": {"130b": tuple(x for x in _REGULAR if x != 12),
              "143a": tuple(x for x in _REGULAR if x != 7)},
    "simsek": {"261a": tuple(x for x in _REGULAR if x != 8)},
}
_NOTE = re.compile(r"^(\d{2,3})[ \t]*$", re.M)
# Two carried notes and one note whose first line precedes its extracted
# number (Şimşek p.113) start above the first standalone footnote number.
_SPILL = {("okun", 103): r"^Sebe \(34\)",
          ("simsek", 113): r"""^[ \t]*"Allah'a ve ahiret""",
          ("simsek", 115): r"^merhametlidirler\."}
_MARKER = re.compile(r"\[(\d+[ab])\]|\((\d{1,3})\)")
_QUOTES = re.compile(r"""[“”"‘]|['’]{2,}""")
_CUT = r"[-–—'’\u00ad]"
_END_CUT = re.compile(_CUT + r"[.,:;!?]*$")
_START_CUT = re.compile(r"^[.,:;!?]*[-–—\u00ad]")
_SPACED_DASH = re.compile(r"\s[-–—]|[-–—]\s")
_UNCERTAIN = re.compile(r"[\d<>\[\]()…?]|\.\.")
_PUNCT = ".,:;!?"
_TRANSLATE = str.maketrans({"I": "ı", "İ": "i", "’": "'"})


def _require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def normalize_word(token: str) -> str:
    """Return NFC Turkish lowercase, keeping all diacritics and internal joins.

    Strip peripheral sentence punctuation, map U+2019 to ASCII apostrophe,
    leave transcription letters (including ʾ, ʿ and ǿ) intact. An invalid or
    uncertain whitespace token raises ValueError. No suffix is inferred.
    """
    word = unicodedata.normalize("NFC", token.strip(_PUNCT))
    word = unicodedata.normalize("NFC", word.translate(_TRANSLATE).lower())
    _require(bool(word) and (word[0].isalpha() or word[0] == "'") and word[-1] not in "'-",
             "Empty token or uncertain join")
    for pos, c in enumerate(word):
        if c.isalpha() or unicodedata.category(c) in ("Mn", "Mc"):
            continue
        _require(c in "'-" and word[pos + 1].isalpha(), "Uncertain token")
    return word


def _words(text: str) -> tuple[str, ...]:
    """Use editorial whitespace. A damaged token vetoes the whole line."""
    tokens = tuple(normalize_word(t) for t in text.split() if t.strip(_PUNCT))
    _require(bool(tokens), "Empty line")
    return tokens


def _coordinates(spec: str) -> set[tuple[str, int]]:
    out = set()
    for chunk in spec.split():
        face, _, span = chunk.partition(":")
        first, _, last = (span or "1-15").partition("-")
        out.update((face, i) for i in range(int(first), int(last or first) + 1))
    return out


def _faces(start: str, stop: str) -> list[str]:
    def index(s: str) -> int:
        return 2 * int(s[:-1]) + (s[-1] == "b")
    return [str(i // 2) + "ab"[i % 2] for i in range(index(start), index(stop) + 1)]


def _body(src: _Source, page: int, full: str) -> tuple[str, list[int]]:
    """Remove the printed folio, preface and verified footnote blocks."""
    context = f"{src.author} p.{page}"
    body, _, footer = full.rstrip().rpartition("\n")
    _require(footer.strip() == str(page - src.offset), "Bad printed page in " + context)
    if page == src.first:
        body = body[body.index("[" + src.beginning + "]"):]
    key = src.author, page
    if key in _SPILL:
        match = re.search(_SPILL[key], body, re.M)
    elif key == ("tosun", 94):
        # An isolated superscript 98 also occurs in the body above note 97.
        match = re.search(r"^97[ \t]*$", body, re.M)
    else:
        match = _NOTE.search(body)
        if not match:
            return body, []
    _require(match is not None, "Missing footnote landmark at " + context)
    return body[:match.start()], [int(m) for m in _NOTE.findall(body[match.start():])]


@dataclass
class _Raw:
    face: str
    line: int
    first: int
    last: int
    close: int
    text: str = ""

    @property
    def key(self) -> tuple[str, int]:
        return self.face, self.line


def _parse(src: _Source, extracted: bytes) -> tuple[list[_Raw], dict[str, int]]:
    pages = extracted.decode("utf-8").split("\f")
    _require(pages.pop() == "" and len(pages) == src.last - src.first + 1,
             "Unexpected PDF page count in " + src.author)
    starts, raw, notes = {}, [], []
    face = ""
    current = None

    def append_part(chunk: str, page: int) -> None:
        part = " ".join(chunk.split())
        if not part:
            return
        if current is None:
            _require((src.author, face, part) == ("tosun", "121b", "[…]"),
                     f"Unassigned material at {src.author} p.{page}")
            return
        current.last = current.close = page
        current.text = (current.text + " " + part).strip()

    for page, full in enumerate(pages, src.first):
        body, footnotes = _body(src, page, full)
        notes.extend(footnotes)
        pos = 0
        for marker in _MARKER.finditer(body):
            append_part(body[pos:marker.start()], page)
            if current is not None:
                current.close = page
            if marker.group(1):
                face = marker.group(1)
                _require(face not in starts, "Duplicate face " + face)
                starts[face] = page
                current = None
            else:
                _require(bool(face), "Missing face in " + src.author)
                current = _Raw(face, int(marker.group(2)), page, page, page)
                raw.append(current)
            pos = marker.end()
        append_part(body[pos:], page)
    # Check the body and the footnote area independently. Tosun has one
    # extra numeral in 138a/11 on a page already masked for rasters.
    inline = [int(v) for r in raw for v in re.findall(r"\d+", r.text)
              if (src.author, r.face, r.line, r.first, v) != ("tosun", "138a", 11, 100, "129")]
    _require(inline == notes, "Unexpected inline reference sequence in " + src.author)
    _require(notes == list(range(src.first_note, src.last_note + 1)),
             "Unexpected footnote sequence in " + src.author)
    _require(all(r.text for r in raw), "Empty numbered line in " + src.author)
    _require(list(starts) == _faces(src.beginning, src.end),
             "Unexpected face sequence in " + src.author)
    by_face = defaultdict(list)
    for r in raw:
        by_face[r.face].append(r.line)
    bad = {f: tuple(by_face[f]) for f in starts if tuple(by_face[f]) != _REGULAR}
    _require(bad == _IRREGULAR[src.author], "Unexpected line sequence in " + src.author)
    return raw, starts


def _run(program: str, *args: str) -> bytes:
    return subprocess.run([program, *args], check=True, env={**os.environ, "LC_ALL": "C"},
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def _digest(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def _extract(src: _Source, directory: Path) -> bytes:
    path = (directory / (src.author + ".pdf")).resolve()
    _require(_digest(path) == src.sha256, "Unexpected PDF digest for " + path.name)
    pages = ("-f", str(src.first), "-l", str(src.last), str(path))
    listing = _run("pdfimages", "-list", *pages).decode("utf-8").splitlines()
    images = {int(row.split()[0]) for row in listing[2:] if row.strip()}
    _require(images == set(src.images), "Unexpected raster inventory in " + path.name)
    extracted = _run("pdftotext", "-layout", *pages, "-")
    _require(hashlib.sha256(extracted).hexdigest() == src.layout_sha256,
             "Layout bytes changed. Review this Poppler version before use with " + path.name)
    return extracted


def _cut_rows(raw: list[_Raw]) -> set[int]:
    """An indicated break invalidates the two adjacent manuscript lines."""
    bad = set()
    for k, row in enumerate(raw):
        if _END_CUT.search(row.text):
            bad.update((k, k + 1))
        if _START_CUT.search(row.text):
            bad.update((k - 1, k))
    return bad.intersection(range(len(raw)))


def _filter(src: _Source, raw: list[_Raw], starts: dict[str, int]) -> tuple[list[Line], dict]:
    author = src.author
    image_pages = set(src.images)
    bad = _IRREGULAR[author]
    verse = _coordinates(_VERSE[author])
    quotes = _coordinates(_QUOTED[author])
    uncertain = _coordinates(_UNSURE[author])
    lists = _coordinates(_LISTS[author])
    reviewed = verse | quotes | uncertain
    _require((reviewed | lists) <= {r.key for r in raw},
             "Missing reviewed coordinates in " + author)
    cuts = _cut_rows(raw)
    end_pages = {r.face: r.last for r in raw}
    image_faces = {f for f, start in starts.items()
                   if not image_pages.isdisjoint(range(start, end_pages[f] + 1))}
    retained = []
    counts = Counter()
    overlap = Counter()
    kept = defaultdict(list)
    for k, r in enumerate(raw):
        _require(not re.search(r"(?i)\b(?:beyt|na[žẓ]m|şi[ʿǿ]?r)\s*:", r.text) or r.key in verse,
                 f"Unreviewed verse at {author} {r.face}/{r.line}")
        _require(not _QUOTES.search(r.text) or r.key in reviewed,
                 f"Unreviewed quotation at {author} {r.face}/{r.line}")
        # Retain *all* structural reasons, reporting a separate exclusive tally
        # in this order. A page with a raster may start with a silent image
        # before its first printed marker. Treat that boundary as uncertain.
        reasons = []
        if r.face in bad:
            reasons.append("irregular_face")
        if not image_pages.isdisjoint(range(r.first, r.last + 1)):
            reasons.append("image_page")
        elif r.close in image_pages:
            reasons.append("next_marker_on_image_page")
        if r.key in verse:
            reasons.append("marked_verse")
        if r.key in quotes:
            reasons.append("quotation")
        if r.key in uncertain:
            reasons.append("reviewed_uncertainty")
        if r.key in lists or re.search(r"\bḤarfü\b", r.text):
            reasons.append("inventory_or_alphabetical_heading")
        if k in cuts:
            reasons.append("cut_or_adjacent")
        if _SPACED_DASH.search(r.text):
            reasons.append("spaced_dash")
        if _UNCERTAIN.search(r.text) or _QUOTES.search(r.text):
            reasons.append("editorial_or_unclear")
        if reasons:
            overlap.update(reasons)
            counts[reasons[0]] += 1
            continue
        try:
            words = _words(r.text)
        except ValueError:
            counts["unresolved_token"] += 1
            overlap["unresolved_token"] += 1
            continue
        row = Line(author, src.witness, r.first, r.last, r.face, r.line,
                   words, r.face in image_faces)
        retained.append(row)
        kept[r.face].append(r.line)
    _require(len(retained) + sum(counts.values()) == len(raw), "Bad line accounting")
    summary = {
        "author": author, "witness": src.witness, "url": src.url,
        "pdf_sha256": src.sha256, "layout_sha256": src.layout_sha256,
        "pdf_pages_inclusive": [src.first, src.last],
        "printed_pages_inclusive": [src.first - src.offset, src.last - src.offset],
        "note_ids_verified_inclusive": [src.first_note, src.last_note],
        "pdf_pages_with_rasters": list(src.images),
        "faces_seen": len(starts), "regular_faces": len(starts) - len(bad),
        "irregular_faces_observed": {f: list(seq) for f, seq in bad.items()},
        "numbered_lines_seen": len(raw),
        "exclusions_first_reason": dict(counts),
        "flags_including_overlaps": dict(overlap),
        "retained_lines": len(retained),
        "retained_lines_crossing_pdf_pages": sum(r.pdf_page != r.pdf_end for r in retained),
        "retained_lines_other_page_of_face_has_raster": sum(r.face_has_image for r in retained),
        "faces_with_retained_lines": len(kept),
        "retained_line_numbers_by_face": dict(kept),
    }
    return retained, summary


def _read(directory: Path, src: _Source) -> tuple[list[Line], dict]:
    data = _extract(src, directory)
    raw, starts = _parse(src, data)
    return _filter(src, raw, starts)


def iter_lines(pdf_dir: str | os.PathLike[str]) -> Iterator[Line]:
    """Yield accepted lines in source order. The directory holds the three PDFs."""
    # Validate all inputs before emitting any part of the two-witness panel.
    parts = [_read(Path(pdf_dir), src)[0] for src in _SOURCES]
    for part in parts:
        yield from part


def audit(pdf_dir: str | os.PathLike[str]) -> dict:
    """Return only provenance, structural counts and manuscript coordinates."""
    versions = {}
    for tool in ("pdftotext", "pdfimages"):
        out = subprocess.run([tool, "-v"], env={**os.environ, "LC_ALL": "C"},
                             check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        versions[tool] = out.stdout.decode("utf-8").splitlines()[0]
    sources = {}
    for src in _SOURCES:
        _, result = _read(Path(pdf_dir), src)
        sources[src.author] = result
    return {"schema": 1, "tools": versions, "sources": sources}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-dir", required=True, type=Path)
    parser.add_argument("--audit", type=Path, help="structural JSON only (stdout by default)")
    opts = parser.parse_args()
    data = json.dumps(audit(opts.pdf_dir), ensure_ascii=False, indent=2) + "\n"
    # Keep numerical lists compact so a face occupies one line in a diff.
    data = re.sub(r"\[\s*(\d+(?:,\s*\d+)*)\s*\]",
                  lambda m: "[" + re.sub(r",\s*", ", ", m.group(1)) + "]",
                  data)
    if opts.audit:
        _require(opts.audit.suffix.lower() == ".json", "Audit output must use .json")
        opts.audit.write_text(data, encoding="utf-8")
    else:
        print(data, end="")


if __name__ == "__main__":
    main()

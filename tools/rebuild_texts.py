#!/usr/bin/env python3
"""Recover the two normalized P28/P29 controls from the pinned books. No analysis.

Compare every input and output with both historical freezes. With no flags,
compare the checked-in normalized files too. --out exports a new directory.
See NOTICE.md and voynich_phase28/NOTICE.md for credits and reuse conditions.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
PHASE = ROOT / "voynich_phase28"
EXPECTED = {"latin": 53336, "italian": 222060}


def text_without_notes(element):
    """Retain mixed content including the tail after an excluded TEI element."""
    yield element.text or ""
    for child in element:
        if child.tag.split("}")[-1] not in {"note", "head"}:
            yield from text_without_notes(child)
        yield child.tail or ""


def latin(raw):
    # The only accepted XML input is byte-verified before parsing.
    body = ElementTree.fromstring(raw).find(".//{*}body")
    if body is None:
        raise ValueError("Missing TEI body")
    return "".join(text_without_notes(body))


def italian(raw):
    full = raw.decode("utf-8-sig").replace("\r\n", "\n")
    opening = "Quel ramo del lago di Como"
    if full.count(opening) != 1:
        raise ValueError("Ambiguous opening")
    start = full.index(opening)
    body, ending = re.split(r"(?m)^\s*FINE\.", full[start:], maxsplit=1)
    if not body or not ending:
        raise ValueError("Missing end of narrative")
    excluded = re.compile(r"^(?:CAPITOLO\s+|\[Illustrazione|\[\d+\])")
    return " ".join(p for p in re.split(r"\n\s*\n", body) if not excluded.match(p.strip()))


def normalize(s):
    plain = "".join(c for c in unicodedata.normalize("NFKD", s.lower())
                    if not unicodedata.combining(c))
    words = re.findall("[a-z]+", plain)
    return (" ".join(words) + "\n").encode("ascii"), len(words)


def reconstruct():
    previous = json.loads((PHASE / "FREEZE.json").read_bytes())["files"]
    later = json.loads((ROOT / "voynich_phase29/FREEZE.json").read_bytes())["files"]

    def check(content, a, b):
        if not previous[a] == later[b] == hashlib.sha256(content).hexdigest():
            raise ValueError("Conflicting or unexpected SHA-256 for " + a)

    result = {}
    for language, book, transform in (("latin", "apuleius.xml", latin), ("italian", "manzoni.txt", italian)):
        key = "sources/" + book
        source = (PHASE / key).read_bytes()
        check(source, key, key)
        prepared, count = normalize(transform(source))
        if count != EXPECTED[language]:
            raise ValueError("Unexpected word count for " + language)
        filename = language + ".txt"
        check(prepared, "data/source_texts/" + filename, "sources/prepared/" + filename)
        result[filename] = prepared
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="new directory for the two text files")
    args = parser.parse_args()
    texts = reconstruct()
    if args.out:
        args.out.mkdir()
    for name, content in texts.items():
        if args.out:
            with (args.out / name).open("xb") as stream:
                stream.write(content)
        elif (PHASE / "data/source_texts" / name).read_bytes() != content:
            raise ValueError("Archived copy differs for " + name)
        print(name, EXPECTED[Path(name).stem], "words", len(content), "bytes",
              hashlib.sha256(content).hexdigest())


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, OSError, ElementTree.ParseError) as exc:
        sys.exit(f"Reconstruction stopped: {exc}")
